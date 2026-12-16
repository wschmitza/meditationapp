import AVFoundation
import os

/// Lautstärkeverlauf: Stützstellen (absoluter Sample-Index, Verstärkung), linear interpoliert.
struct Envelope {
    var points: [(frame: Int64, gain: Float)]

    init(constant gain: Float) { points = [(0, gain)] }
    init(_ points: [(frame: Int64, gain: Float)]) { self.points = points }

    func value(at frame: Int64) -> Float {
        guard let first = points.first else { return 0 }
        if frame <= first.frame { return first.gain }
        for i in 1..<points.count where frame <= points[i].frame {
            let a = points[i - 1], b = points[i]
            let x = Float(frame - a.frame) / Float(max(1, b.frame - a.frame))
            return a.gain + (b.gain - a.gain) * x
        }
        return points[points.count - 1].gain
    }
}

private struct Voice {
    enum Group { case session, preview }
    let group: Group
    let pcm: PCM
    let start: Int64      // absoluter Startzeitpunkt (Samples)
    let offset: Int       // Startposition im Klang
    let loop: Bool
    var end: Int64        // absoluter Endzeitpunkt (exklusiv)
    var envelope: Envelope
}

/// Zeitpunkte einer Sitzung in Sekunden auf der Audio-Uhr.
struct SessionTimes: Equatable {
    let t0: Double
    let gong1: Double
    let swell: Double
    let end: Double
}

private final class UnfairLock {
    private let p: UnsafeMutablePointer<os_unfair_lock>
    init() {
        p = .allocate(capacity: 1)
        p.initialize(to: os_unfair_lock())
    }
    deinit { p.deallocate() }
    func lock() { os_unfair_lock_lock(p) }
    func unlock() { os_unfair_lock_unlock(p) }
}

/// Audio-Engine: Ein einziger Quellknoten mischt alle Klänge sampelgenau nach einer eigenen
/// Audio-Uhr. Gong und Meeresrauschen einer Sitzung werden beim Start vollständig vorgeplant –
/// wie die Web-Audio-Version, nur mit AVAudioEngine.
final class SoundEngine {
    static let shared = SoundEngine()

    private let engine = AVAudioEngine()
    private var source: AVAudioSourceNode!
    let sampleRate: Double

    private let lock = UnfairLock()
    private var voices: [Voice] = []
    private var frame: Int64 = 0

    private let cacheLock = NSLock()
    private var bowlCache: [String: PCM] = [:]
    private var oceanCache: PCM?
    private let synthQueue = DispatchQueue(label: "Stille.Synth", qos: .userInitiated)

    private init() {
        let hw = engine.outputNode.outputFormat(forBus: 0).sampleRate
        sampleRate = hw > 0 ? hw : 48_000
        let format = AVAudioFormat(standardFormatWithSampleRate: sampleRate, channels: 2)!
        source = AVAudioSourceNode(format: format) { [unowned self] _, _, frameCount, bufferList in
            self.render(Int(frameCount), bufferList)
            return noErr
        }
        engine.attach(source)
        engine.connect(source, to: engine.mainMixerNode, format: format)
        engine.prepare()

        // Ausgabegerät gewechselt (z. B. Kopfhörer) → Engine neu starten
        NotificationCenter.default.addObserver(
            forName: .AVAudioEngineConfigurationChange, object: engine, queue: .main
        ) { [weak self] _ in
            self?.ensureRunning()
        }
    }

    // MARK: Uhr

    func ensureRunning() {
        guard !engine.isRunning else { return }
        engine.prepare()
        do { try engine.start() } catch { NSLog("Stille: Audio-Engine startet nicht: \(error)") }
    }

    /// Aktuelle Zeit der Audio-Uhr in Sekunden.
    var currentTime: Double {
        lock.lock(); defer { lock.unlock() }
        return Double(frame) / sampleRate
    }

    private var nowFrame: Int64 {
        lock.lock(); defer { lock.unlock() }
        return frame
    }

    private func frames(_ seconds: Double) -> Int64 { Int64((seconds * sampleRate).rounded()) }

    // MARK: Klänge (zwischengespeichert)

    /// Rendert Schale und Meeresrauschen im Hintergrund vor, damit der Start sofort klingt.
    func prepare(bowl id: String) {
        synthQueue.async { [self] in
            _ = bowlBuffer(id)
            _ = oceanBuffer()
        }
    }

    private func bowlBuffer(_ id: String) -> PCM {
        cacheLock.lock(); defer { cacheLock.unlock() }
        if let b = bowlCache[id] { return b }
        let b = Synth.bowl(bowlSpec(id), sampleRate: sampleRate)
        bowlCache[id] = b
        return b
    }

    private func oceanBuffer() -> PCM {
        cacheLock.lock(); defer { cacheLock.unlock() }
        if let o = oceanCache { return o }
        let o = Synth.ocean(sampleRate: sampleRate)
        oceanCache = o
        return o
    }

    /// Wahrnehmungsnahe Lautstärkekurve (0–100 → 0–1).
    static func gain(_ volume: Double) -> Float { Float(pow(max(0, volume) / 100, 1.6)) }

    private func add(_ voice: Voice) {
        lock.lock(); voices.append(voice); lock.unlock()
    }

    // MARK: Probehören

    func previewBowl(_ id: String, volume: Double) {
        ensureRunning()
        stopPreview()
        let pcm = bowlBuffer(id)
        let start = nowFrame + frames(0.03)
        add(Voice(group: .preview, pcm: pcm, start: start, offset: 0, loop: false,
                  end: start + Int64(pcm.count), envelope: Envelope(constant: Self.gain(volume))))
    }

    func previewOcean(volume: Double) {
        ensureRunning()
        stopPreview()
        let pcm = oceanBuffer()
        let t = nowFrame + frames(0.03), v = Self.gain(volume)
        let env = Envelope([(t, 0), (t + frames(1.2), v), (t + frames(4), v), (t + frames(6), 0)])
        add(Voice(group: .preview, pcm: pcm, start: t, offset: Int.random(in: 0..<Int(sampleRate * 20)),
                  loop: true, end: t + frames(6.1), envelope: env))
    }

    func stopPreview() { fadeOut(.preview, seconds: 0.3) }

    // MARK: Sitzung

    /// Plant eine ganze Sitzung: Gong nach dem Ankommen, in der letzten Minute anschwellendes
    /// Meeresrauschen (kubische Kurve), Gong am Ende, danach ca. 20 s Ausklingen.
    func scheduleSession(arrive: Double, meditate: Double, bowl: String,
                         gongVolume: Double, oceanVolume: Double) -> SessionTimes {
        ensureRunning()
        stopPreview()
        let gong = bowlBuffer(bowl)
        let ocean = oceanVolume > 0 ? oceanBuffer() : nil

        let now = nowFrame
        let t0 = now + frames(0.15)
        let tGong1 = t0 + frames(arrive)
        let tEnd = tGong1 + frames(meditate)
        let tSwell = max(tGong1 + frames(5), tEnd - frames(60))

        let g = Self.gain(gongVolume)
        for t in [tGong1, tEnd] {
            add(Voice(group: .session, pcm: gong, start: t, offset: 0, loop: false,
                      end: t + Int64(gong.count), envelope: Envelope(constant: g)))
        }

        if let ocean {
            let v = Self.gain(oceanVolume)
            var pts: [(frame: Int64, gain: Float)] = []
            let len = tEnd - tSwell
            for i in 0..<64 {               // sehr langsames Anschwellen
                let x = Float(i) / 63
                pts.append((tSwell + Int64(Double(len) * Double(x)), v * x * x * x))
            }
            pts.append((tEnd + frames(6), v))
            pts.append((tEnd + frames(20), 0))
            add(Voice(group: .session, pcm: ocean, start: tSwell,
                      offset: Int.random(in: 0..<Int(sampleRate * 25)), loop: true,
                      end: tEnd + frames(21), envelope: Envelope(pts)))
        }

        let s = { (f: Int64) in Double(f) / self.sampleRate }
        return SessionTimes(t0: s(t0), gong1: s(tGong1), swell: s(tSwell), end: s(tEnd))
    }

    func cancelSession() { fadeOut(.session, seconds: 0.8) }

    private func fadeOut(_ group: Voice.Group, seconds: Double) {
        let len = frames(seconds)
        lock.lock()
        let now = frame
        for i in voices.indices where voices[i].group == group {
            if voices[i].start >= now {
                voices[i].end = now            // noch nicht begonnen → verwerfen
            } else {
                let g = voices[i].envelope.value(at: now)
                voices[i].envelope = Envelope([(now, g), (now + len, 0)])
                voices[i].end = min(voices[i].end, now + len)
            }
        }
        lock.unlock()
    }

    // MARK: Echtzeit-Rendering

    private func render(_ n: Int, _ abl: UnsafeMutablePointer<AudioBufferList>) {
        let buffers = UnsafeMutableAudioBufferListPointer(abl)
        guard buffers.count >= 2,
              let l = buffers[0].mData?.assumingMemoryBound(to: Float.self),
              let r = buffers[1].mData?.assumingMemoryBound(to: Float.self) else { return }
        l.update(repeating: 0, count: n)
        r.update(repeating: 0, count: n)

        lock.lock()
        let f0 = frame, f1 = frame + Int64(n)
        for v in voices { mix(v, from: f0, to: f1, l, r) }
        voices.removeAll { $0.end <= f1 }
        frame = f1
        lock.unlock()

        for i in 0..<n {                       // harte Begrenzung als Sicherheitsnetz
            l[i] = min(1, max(-1, l[i]))
            r[i] = min(1, max(-1, r[i]))
        }
    }

    private func mix(_ v: Voice, from f0: Int64, to f1: Int64,
                     _ l: UnsafeMutablePointer<Float>, _ r: UnsafeMutablePointer<Float>) {
        let a = max(f0, v.start), b = min(f1, v.end)
        guard a < b else { return }
        let len = Int(b - a)
        let g0 = v.envelope.value(at: a), g1 = v.envelope.value(at: b)
        let count = v.pcm.count
        let base = Int(a - f0)
        v.pcm.left.withUnsafeBufferPointer { pl in
            v.pcm.right.withUnsafeBufferPointer { pr in
                var pos = v.offset + Int(a - v.start)
                if v.loop { pos %= count }
                for k in 0..<len {
                    if pos >= count {
                        if v.loop { pos = 0 } else { break }
                    }
                    let g = g0 + (g1 - g0) * Float(k) / Float(len)
                    l[base + k] += pl[pos] * g
                    r[base + k] += pr[pos] * g
                    pos += 1
                }
            }
        }
    }
}
