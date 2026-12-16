import SwiftUI

struct ContentView: View {
    @EnvironmentObject private var model: SessionModel
    @AppStorage(Keys.minutes) private var minutes = 20
    @AppStorage(Keys.bowl) private var bowl = "tibet"
    @AppStorage(Keys.gongVolume) private var gongVolume = 80.0
    @AppStorage(Keys.oceanVolume) private var oceanVolume = 60.0

    var body: some View {
        GeometryReader { geo in
            let stage = min(geo.size.width * 0.76, geo.size.height * 0.5, 330)
            VStack(spacing: 0) {
                header
                    .opacity(model.isRunning ? 0 : 1)
                    .allowsHitTesting(!model.isRunning)
                    .animation(.easeInOut(duration: 0.6), value: model.isRunning)
                Spacer(minLength: 12)
                BowlStage(size: stage, minutes: validMinutes) {
                    model.toggle(minutes: validMinutes, bowl: bowl,
                                 gongVolume: gongVolume, oceanVolume: oceanVolume)
                }
                controls
                    .frame(minHeight: 104)
                    .padding(.top, 28)
                Text(model.hint)
                    .font(.footnote)
                    .foregroundStyle(Palette.label2)
                    .multilineTextAlignment(.center)
                    .frame(minHeight: 18)
                    .animation(.easeInOut(duration: 0.3), value: model.hint)
                    .accessibilityAddTraits(.updatesFrequently)
                Spacer(minLength: 24)
            }
            .padding(.horizontal, 24)
            .padding(.top, 28)
            .padding(.bottom, 20)
            .frame(maxWidth: 640)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .foregroundStyle(Palette.label)
        .background(AuroraBackground())
        .onAppear {
            if !durations.contains(minutes) { minutes = 20 }
            if !bowls.contains(where: { $0.id == bowl }) { bowl = "tibet" }
            SoundEngine.shared.prepare(bowl: bowl)
        }
        .onChange(of: bowl) { SoundEngine.shared.prepare(bowl: bowl) }
    }

    private var validMinutes: Int { durations.contains(minutes) ? minutes : 20 }

    // MARK: Kopfzeile

    private var header: some View {
        HStack {
            Text("Stille")
                .font(.system(size: 22, weight: .medium, design: .serif))
                .accessibilityAddTraits(.isHeader)
            Spacer()
            SettingsLink {
                Image(systemName: "slider.horizontal.3")
                    .font(.system(size: 15, weight: .medium))
            }
            .buttonStyle(GlassCircleButtonStyle())
            .help("Einstellungen (⌘,)")
            .accessibilityLabel("Einstellungen")
        }
        .frame(minHeight: 52)
    }

    // MARK: Dauer bzw. Ablauf

    @ViewBuilder
    private var controls: some View {
        if model.isRunning {
            TimelineSteps(current: model.phase?.rawValue ?? 0)
                .transition(.opacity)
        } else {
            HStack(spacing: 20) {
                StepButton(systemImage: "minus", label: "Kürzer meditieren", key: .leftArrow) { step(-1) }
                    .disabled(validMinutes == durations.first)
                VStack(spacing: 2) {
                    Text("\(validMinutes) Min.")
                        .font(.system(size: 22, design: .serif))
                        .monospacedDigit()
                        .contentTransition(.numericText())
                    Text("Meditation")
                        .font(.footnote)
                        .foregroundStyle(Palette.label2)
                }
                .frame(minWidth: 120)
                .accessibilityElement(children: .combine)
                StepButton(systemImage: "plus", label: "Länger meditieren", key: .rightArrow) { step(1) }
                    .disabled(validMinutes == durations.last)
            }
            .transition(.opacity)
        }
    }

    private func step(_ dir: Int) {
        let i = durations.firstIndex(of: validMinutes) ?? 4
        let j = min(durations.count - 1, max(0, i + dir))
        withAnimation(.snappy) { minutes = durations[j] }
        model.resetFinished()
    }
}

// MARK: - Die Schale (Start/Stopp)

struct BowlStage: View {
    @EnvironmentObject private var model: SessionModel
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.colorScheme) private var colorScheme
    let size: CGFloat
    let minutes: Int
    let action: () -> Void

    @State private var glow = false

    var body: some View {
        let ending = model.phase == .ending
        ZStack {
            // Leuchten beim Gong
            if reduceMotion {
                Circle().strokeBorder(Palette.accent, lineWidth: 3).opacity(glow ? 1 : 0)
            } else {
                Circle().fill(Palette.fill2)
                    .scaleEffect(glow ? 1.11 : 1)
                    .opacity(glow ? 1 : 0)
                ForEach(model.ripples) { RippleView(sage: $0.sage) }
            }

            // Fortschrittsring
            Circle()
                .stroke(Palette.track, lineWidth: 3)
                .padding(-14)
            Circle()
                .trim(from: 0, to: model.progress)
                .stroke(ending ? Palette.sage : Palette.accent,
                        style: StrokeStyle(lineWidth: 3, lineCap: .round))
                .rotationEffect(.degrees(-90))
                .padding(-14)
                .opacity(model.isRunning && model.progress > 0.002 ? 1 : 0)
                .animation(.easeInOut(duration: 1), value: ending)

            Button(action: action) { face(ending: ending) }
                .buttonStyle(BowlButtonStyle())
                .keyboardShortcut(.space, modifiers: [])
                .accessibilityLabel(model.isRunning ? "Meditation beenden" : "Meditation beginnen, \(minutes) Minuten")
                .accessibilityValue(model.isRunning ? "\(model.phaseName), \(formatTime(model.remaining))" : "")
        }
        .frame(width: size, height: size)
        .onChange(of: model.gongCount) {
            withAnimation(.easeOut(duration: 0.8)) { glow = true }
            Task { @MainActor in
                try? await Task.sleep(for: .milliseconds(800))
                withAnimation(.easeOut(duration: 3.2)) { glow = false }
            }
        }
    }

    private func face(ending: Bool) -> some View {
        let running = model.isRunning
        let main = running ? formatTime(model.remaining) : (model.finished ? "Namasté" : "Beginnen")
        let sub = running ? "Klicken zum Beenden"
            : (model.finished ? "Klicken für eine neue Sitzung" : "\(minutes) Min. + 1 Min. Ankommen")

        return ZStack {
            Circle()
                .fill(LinearGradient(colors: [Palette.bowlHigh, Palette.bowlLow],
                                     startPoint: .topLeading, endPoint: .bottomTrailing))
                .shadow(color: shadowColor, radius: colorScheme == .dark ? 30 : 18,
                        x: colorScheme == .dark ? 0 : 14, y: colorScheme == .dark ? 24 : 16)
                .shadow(color: colorScheme == .dark ? .clear : .white.opacity(0.95), radius: 15, x: -12, y: -12)
            Circle().strokeBorder(Palette.bowlEdge, lineWidth: 1)
            Circle().strokeBorder(Palette.bowlEdge, lineWidth: 1).padding(size * 0.09)   // innere Mulde

            VStack(spacing: 6) {
                Text(running ? model.phaseName : " ")
                    .font(.system(size: 15, weight: .semibold))
                    .tracking(0.3)
                    .foregroundStyle(ending ? Palette.sageText : Palette.accentText)
                Text(main)
                    .font(.system(size: running ? size * 0.17 : size * 0.12, design: .serif))
                    .monospacedDigit()
                    .lineLimit(1)
                    .minimumScaleFactor(0.5)
                    .contentTransition(.numericText(countsDown: true))
                Text(sub)
                    .font(.footnote)
                    .foregroundStyle(Palette.label2)
            }
            .padding(.horizontal, size * 0.12)
        }
        .contentShape(Circle())
    }

    private var shadowColor: Color {
        colorScheme == .dark ? .black.opacity(0.45) : Color(nsColor: NSColor(hex: 0x5B21B6, alpha: 0.16))
    }
}

struct BowlButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.975 : 1)
            .animation(.easeOut(duration: 0.18), value: configuration.isPressed)
    }
}

/// Klangwelle beim Gong – sichtbares Pendant zum Ton.
struct RippleView: View {
    let sage: Bool
    @State private var go = false

    var body: some View {
        Circle()
            .stroke(sage ? Palette.sage : Palette.accent, lineWidth: 1.5)
            .scaleEffect(go ? 1.55 : 1)
            .opacity(go ? 0 : 0.55)
            .allowsHitTesting(false)
            .onAppear {
                withAnimation(.timingCurve(0.32, 0.72, 0, 1, duration: 5.5)) { go = true }
            }
    }
}

// MARK: - Bedienelemente

struct StepButton: View {
    let systemImage: String
    let label: String
    let key: KeyEquivalent
    let action: () -> Void
    @Environment(\.isEnabled) private var isEnabled

    var body: some View {
        Button(action: action) {
            Image(systemName: systemImage)
                .font(.system(size: 17, weight: .medium))
                .foregroundStyle(Palette.accentText)
                .frame(width: 48, height: 48)
                .background(Circle().fill(Palette.fill2))
                .contentShape(Circle())
        }
        .buttonStyle(PressScaleStyle(scale: 0.92))
        .opacity(isEnabled ? 1 : 0.35)
        .keyboardShortcut(key, modifiers: [])
        .accessibilityLabel(label)
        .help(label)
    }
}

struct PressScaleStyle: ButtonStyle {
    var scale: CGFloat = 0.94
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? scale : 1)
            .opacity(configuration.isPressed ? 0.8 : 1)
            .animation(.easeOut(duration: 0.15), value: configuration.isPressed)
    }
}

struct GlassCircleButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .foregroundStyle(Palette.label)
            .frame(width: 40, height: 40)
            .background(.ultraThinMaterial, in: Circle())
            .overlay(Circle().strokeBorder(Palette.glassBorder, lineWidth: 0.5))
            .contentShape(Circle())
            .scaleEffect(configuration.isPressed ? 0.94 : 1)
            .opacity(configuration.isPressed ? 0.8 : 1)
            .animation(.easeOut(duration: 0.15), value: configuration.isPressed)
    }
}

/// Ablauf während der Sitzung: Ankommen · Meditation · Ausklang.
struct TimelineSteps: View {
    let current: Int
    private let steps = ["Ankommen", "Meditation", "Ausklang"]

    var body: some View {
        HStack(spacing: 8) {
            ForEach(steps.indices, id: \.self) { i in
                let isCurrent = i == current, done = i < current
                HStack(spacing: 6) {
                    Circle()
                        .strokeBorder(isCurrent ? Palette.accent : Palette.label2, lineWidth: 1.5)
                        .background(Circle().fill(isCurrent ? Palette.accent : (done ? Palette.label2 : .clear)))
                        .frame(width: 7, height: 7)
                    Text(steps[i])
                        .fontWeight(isCurrent ? .semibold : .regular)
                }
                .font(.footnote)
                .foregroundStyle(isCurrent ? Palette.label : Palette.label2)
                .padding(.vertical, 6)
                .padding(.horizontal, 10)
                .background(Capsule().fill(isCurrent ? Palette.fill2 : .clear))
                .accessibilityElement(children: .combine)
                .accessibilityAddTraits(isCurrent ? .isSelected : [])
            }
        }
        .animation(.easeInOut(duration: 0.4), value: current)
        .accessibilityLabel("Ablauf")
    }
}
