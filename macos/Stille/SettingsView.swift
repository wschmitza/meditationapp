import SwiftUI

/// Einstellungen (⌘,): Darstellung, Klangschale, Lautstärke, Ablauf.
struct SettingsView: View {
    @AppStorage(Keys.theme) private var theme = AppTheme.system.rawValue
    @AppStorage(Keys.bowl) private var bowl = "tibet"
    @AppStorage(Keys.gongVolume) private var gongVolume = 80.0
    @AppStorage(Keys.oceanVolume) private var oceanVolume = 60.0

    private let sound = SoundEngine.shared

    var body: some View {
        Form {
            Section {
                Picker("Darstellung", selection: $theme) {
                    ForEach(AppTheme.allCases) { Text($0.title).tag($0.rawValue) }
                }
                .pickerStyle(.segmented)
                .labelsHidden()
            } header: {
                Text("Darstellung")
            } footer: {
                Text("„System“ folgt der Einstellung deines Macs.").sectionFooter()
            }

            Section {
                ForEach(bowls) { b in
                    BowlRow(bowl: b, selected: b.id == bowl) {
                        bowl = b.id
                        sound.previewBowl(b.id, volume: gongVolume)
                    }
                }
            } header: {
                Text("Klangschale")
            } footer: {
                Text("Klicke auf eine Schale, um sie auszuwählen und anzuhören.").sectionFooter()
            }

            Section {
                VolumeRow(title: "Gong", value: $gongVolume,
                          lowIcon: "speaker.fill", highIcon: "speaker.wave.3.fill") {
                    sound.previewBowl(bowl, volume: gongVolume)
                }
                VolumeRow(title: "Meeresrauschen", value: $oceanVolume,
                          lowIcon: "speaker.fill", highIcon: "water.waves") {
                    sound.previewOcean(volume: oceanVolume)
                }
            } header: {
                Text("Lautstärke")
            } footer: {
                Text("Beim Loslassen hörst du eine Probe. Die Gesamtlautstärke regelst du am Mac.").sectionFooter()
            }

            Section {
                FlowRow(time: "0:00", text: "Ankommen – eine Minute Stille")
                FlowRow(time: "1:00", text: "Gong – die Meditation beginnt")
                FlowRow(time: "Letzte Min.", text: "Meeresrauschen schwillt langsam an")
                FlowRow(time: "Ende", text: "Gong – Rauschen klingt aus")
            } header: {
                Text("Ablauf")
            } footer: {
                Text("Während der Sitzung bleibt der Bildschirm an. Leertaste startet und beendet, ← → ändern die Dauer.")
                    .sectionFooter()
            }
        }
        .formStyle(.grouped)
        .scrollContentBackground(.hidden)
        .background(Palette.background)
        .tint(Palette.accent)
        .frame(width: 460)
        .frame(minHeight: 520, idealHeight: 680)
        .onChange(of: theme) { (AppTheme(rawValue: theme) ?? .system).apply() }
        .onDisappear { sound.stopPreview() }
    }
}

private extension Text {
    func sectionFooter() -> some View {
        self.font(.footnote).foregroundStyle(Palette.label2)
    }
}

private struct BowlRow: View {
    let bowl: BowlSpec
    let selected: Bool
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(spacing: 12) {
                Image(systemName: "checkmark")
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(Palette.accentText)
                    .opacity(selected ? 1 : 0)
                    .frame(width: 16)
                VStack(alignment: .leading, spacing: 2) {
                    Text(bowl.name).fontWeight(selected ? .semibold : .regular)
                    Text(bowl.subtitle).font(.footnote).foregroundStyle(Palette.label2)
                }
                Spacer()
                Image(systemName: "play.circle")
                    .font(.system(size: 17))
                    .foregroundStyle(Palette.label2)
            }
            .padding(.vertical, 2)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityElement(children: .combine)
        .accessibilityAddTraits(selected ? [.isButton, .isSelected] : .isButton)
        .accessibilityHint("Auswählen und anhören")
    }
}

private struct VolumeRow: View {
    let title: String
    @Binding var value: Double
    let lowIcon: String
    let highIcon: String
    let onRelease: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack(alignment: .firstTextBaseline) {
                Text(title)
                Spacer()
                Text("\(Int(value)) %")
                    .font(.subheadline)
                    .monospacedDigit()
                    .foregroundStyle(Palette.label2)
            }
            Slider(value: $value, in: 0...100, step: 1) {
                Text(title)
            } minimumValueLabel: {
                Image(systemName: lowIcon).foregroundStyle(Palette.label2)
            } maximumValueLabel: {
                Image(systemName: highIcon).foregroundStyle(Palette.label2)
            } onEditingChanged: { editing in
                if !editing { onRelease() }
            }
            .labelsHidden()
        }
        .padding(.vertical, 4)
    }
}

private struct FlowRow: View {
    let time: String
    let text: String

    var body: some View {
        HStack(alignment: .firstTextBaseline, spacing: 12) {
            Text(time)
                .monospacedDigit()
                .foregroundStyle(Palette.label2)
                .frame(width: 90, alignment: .leading)
            Text(text)
        }
        .font(.subheadline)
        .accessibilityElement(children: .combine)
    }
}
