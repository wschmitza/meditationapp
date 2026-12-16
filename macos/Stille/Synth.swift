import Foundation

/// Ein gerenderter Stereo-Klang (nicht-interleaved, Float32).
final class PCM {
    let left: [Float]
    let right: [Float]
    var count: Int { left.count }

    init(left: [Float], right: [Float]) {
        self.left = left
        self.right = right
    }
}

/// Schneller, reproduzierbarer Zufallsgenerator für Rauschen (xorshift64*).
struct NoiseGenerator {
    private var state: UInt64

    init(seed: UInt64 = UInt64.random(in: 1...UInt64.max)) {
        state = seed == 0 ? 0x9E37_79B9_7F4A_7C15 : seed
    }

    /// Gleichverteilt in [0, 1).
    mutating func unit() -> Double {
        state ^= state >> 12
        state ^= state << 25
        state ^= state >> 27
        let x = state &* 0x2545_F491_4F6C_DD1D
        return Double(x >> 11) * (1.0 / 9_007_199_254_740_992.0)
    }

    /// Gleichverteilt in [-1, 1).
    mutating func signed() -> Double { unit() * 2 - 1 }
}

/// Klangerzeugung – Port von `renderBowl()` und `renderOcean()` aus der PWA (index.html).
enum Synth {

    // MARK: Klangschale – additive Synthese

    /// Reale Schalen klingen inharmonisch: Obertöne liegen grob bei 2,7×, 5,1×, 8,4× der
    /// Grundfrequenz. Jeder Teilton besteht aus zwei leicht verstimmten Schwingungen → Schweben.
    static func bowl(_ p: BowlSpec, sampleRate sr: Double) -> PCM {
        let n = Int(sr * p.duration)
        let attack = max(1, Int(p.attack * sr))
        var rng = NoiseGenerator()
        var channels: [[Float]] = [[Float](repeating: 0, count: n), [Float](repeating: 0, count: n)]

        for ch in 0..<2 {
            channels[ch].withUnsafeMutableBufferPointer { out in
                for partial in p.partials {
                    let f = p.f0 * partial.ratio
                    if f > sr * 0.45 { continue }
                    let pair: [(freq: Double, phase: Double)] = [
                        (f, 0),
                        (f + partial.beat * (ch == 1 ? 1.07 : 1), ch == 1 ? 0.9 : 0.3),
                    ]
                    for (freq, phase) in pair {
                        // Sinus per Rekursion (Goertzel-Oszillator), exponentiell abklingend
                        let w = 2 * Double.pi * freq / sr
                        let c = 2 * cos(w)
                        var s1 = sin(phase - w)
                        var s2 = sin(phase - 2 * w)
                        let k = exp(-1 / (partial.tau * sr))
                        var env = partial.amp * 0.5
                        for i in 0..<n {
                            let s0 = c * s1 - s2
                            s2 = s1
                            s1 = s0
                            let a = i < attack ? Double(i) / Double(attack) : 1
                            out[i] += Float(s0 * env * a)
                            env *= k
                        }
                    }
                }
                // Anschlag des Klöppels: kurzes, weiches Rauschen
                var y = 0.0
                let lp = 1 - exp(-2 * Double.pi * 1800 / sr)
                let strikeN = min(n, Int(sr * 0.06))
                for i in 0..<strikeN {
                    y += lp * (rng.signed() - y)
                    out[i] += Float(y * p.strike * exp(-Double(i) / (sr * 0.008)))
                }
            }
        }

        normalize(&channels, to: 0.85)
        // 1,5 s Ausblenden am Ende
        let fade = min(n, Int(sr * 1.5))
        for ch in 0..<2 {
            channels[ch].withUnsafeMutableBufferPointer { out in
                for i in 0..<fade { out[n - 1 - i] *= Float(i) / Float(fade) }
            }
        }
        return PCM(left: channels[0], right: channels[1])
    }

    // MARK: Meeresrauschen

    /// Gefiltertes Rauschen mit Wellenhüllkurven, nahtlos schleifbar (30 s, 3 s Überblendung).
    static func ocean(sampleRate sr: Double) -> PCM {
        let loopS = 30.0, xfS = 3.0
        let loopN = Int(sr * loopS), xfN = Int(sr * xfS), n = loopN + xfN
        let total = loopS + xfS
        var rng = NoiseGenerator()

        struct Wave { let t0, rise, fall, amp: Double }
        var waves: [Wave] = []
        var t = -3.0
        while t < total {
            let period = 6.5 + rng.unit() * 4
            waves.append(Wave(t0: t, rise: period * 0.45, fall: period * 0.75, amp: 0.55 + rng.unit() * 0.45))
            t += period * (0.7 + rng.unit() * 0.25)
        }

        // Hüllkurve als Stützstellen alle 64 Samples
        let step = 64
        let ctlN = (n + step - 1) / step + 2
        var envCtl = [Double](repeating: 0, count: ctlN)
        for i in 0..<ctlN {
            let ts = Double(i * step) / sr
            var e = 0.0
            for w in waves {
                let d = ts - w.t0
                if d < 0 { continue }
                if d < w.rise {
                    let x = d / w.rise
                    e += w.amp * x * x * (3 - 2 * x)
                } else {
                    e += w.amp * exp(-(d - w.rise) / (w.fall * 0.45))
                }
            }
            envCtl[i] = min(1.2, e)
        }

        var channels: [[Float]] = []
        for ch in 0..<2 {
            var raw = [Float](repeating: 0, count: n)
            var b0 = 0.0, b1 = 0.0, b2 = 0.0, b3 = 0.0, b4 = 0.0, b5 = 0.0, b6 = 0.0
            var lp = 0.0, brown = 0.0, rumble = 0.0
            let offset = ch == 1 ? Int(sr * 0.045) : 0
            envCtl.withUnsafeBufferPointer { env in
                raw.withUnsafeMutableBufferPointer { out in
                    for i in 0..<n {
                        let white = rng.signed()
                        // Pink Noise (Paul Kellet)
                        b0 = 0.99886 * b0 + white * 0.0555179
                        b1 = 0.99332 * b1 + white * 0.0750759
                        b2 = 0.96900 * b2 + white * 0.1538520
                        b3 = 0.86650 * b3 + white * 0.3104856
                        b4 = 0.55000 * b4 + white * 0.5329522
                        b5 = -0.7616 * b5 - white * 0.0168980
                        let pink = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.11
                        b6 = white * 0.115926

                        let idx = Double(max(0, i - offset)) / Double(step)
                        let i0 = Int(idx)
                        let fr = idx - Double(i0)
                        let e = env[i0] * (1 - fr) + env[i0 + 1] * fr
                        // Tiefpass öffnet sich mit jeder Welle
                        let fc = 250 + 3200 * e * e
                        let a = 1 - exp(-2 * Double.pi * fc / sr)
                        lp += a * (pink - lp)
                        brown = (brown + white * 0.02) * 0.998
                        rumble += 0.01 * (brown - rumble)
                        out[i] = Float(lp * (0.25 + e) + rumble * 2.2)
                    }
                }
            }
            var looped = Array(raw[0..<loopN])
            for i in 0..<xfN {
                let x = Double(i) / Double(xfN)
                looped[i] = Float(Double(raw[i]) * sqrt(x) + Double(raw[loopN + i]) * sqrt(1 - x))
            }
            channels.append(looped)
        }

        normalize(&channels, to: 0.8)
        return PCM(left: channels[0], right: channels[1])
    }

    // MARK: Hilfen

    private static func normalize(_ channels: inout [[Float]], to target: Float) {
        var peak: Float = 0
        for ch in channels { for v in ch { peak = max(peak, abs(v)) } }
        let g = target / (peak > 0 ? peak : 1)
        for c in channels.indices {
            channels[c].withUnsafeMutableBufferPointer { out in
                for i in out.indices { out[i] *= g }
            }
        }
    }
}
