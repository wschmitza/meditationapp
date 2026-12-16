import AppKit
import SwiftUI

extension NSColor {
    convenience init(hex: UInt32, alpha: CGFloat = 1) {
        self.init(srgbRed: CGFloat((hex >> 16) & 0xFF) / 255,
                  green: CGFloat((hex >> 8) & 0xFF) / 255,
                  blue: CGFloat(hex & 0xFF) / 255,
                  alpha: alpha)
    }
}

extension Color {
    /// Farbe, die sich nach hellem bzw. dunklem Erscheinungsbild richtet.
    static func adaptive(_ light: UInt32, _ lightAlpha: CGFloat = 1,
                         dark: UInt32, _ darkAlpha: CGFloat = 1) -> Color {
        Color(nsColor: NSColor(name: nil) { appearance in
            appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua
                ? NSColor(hex: dark, alpha: darkAlpha)
                : NSColor(hex: light, alpha: lightAlpha)
        })
    }
}

/// Farben nach „UI/UX Pro Max“ – „Meditation & Mindfulness“ (hell) und „Sleep Tracker“ (dunkel),
/// identisch mit den CSS-Variablen der PWA.
enum Palette {
    static let background = Color.adaptive(0xFAF5FF, dark: 0x0F172A)
    static let cell = Color.adaptive(0xFFFFFF, dark: 0x192134)
    static let label = Color.adaptive(0x0F172A, dark: 0xF1F5F9)
    static let label2 = Color.adaptive(0x475569, dark: 0x94A3B8)
    static let separator = Color.adaptive(0x0F172A, 0.12, dark: 0xFFFFFF, 0.10)
    static let fill2 = Color.adaptive(0x7C3AED, 0.10, dark: 0xA78BFA, 0.16)
    static let accent = Color.adaptive(0x7C3AED, dark: 0xA78BFA)
    static let accentText = Color.adaptive(0x6D28D9, dark: 0xC4B5FD)
    static let sage = Color.adaptive(0x059669, dark: 0x34D399)
    static let sageText = Color.adaptive(0x047857, dark: 0x6EE7B7)
    static let track = Color.adaptive(0x7C3AED, 0.14, dark: 0xA78BFA, 0.16)

    static let aurora1 = Color.adaptive(0x7C3AED, 0.16, dark: 0x7C3AED, 0.22)
    static let aurora2 = Color.adaptive(0x059669, 0.12, dark: 0x059669, 0.12)
    static let aurora3 = Color.adaptive(0x8B5CF6, 0.10, dark: 0x4338CA, 0.20)

    static let bowlHigh = Color.adaptive(0xFFFFFF, dark: 0x1F2942)
    static let bowlLow = Color.adaptive(0xF1E9FC, dark: 0x141B2E)
    static let bowlEdge = Color.adaptive(0x7C3AED, 0.18, dark: 0xA78BFA, 0.22)
    static let glassBorder = Color.adaptive(0xFFFFFF, 0.7, dark: 0xFFFFFF, 0.10)
}

/// Darstellung: System, Hell oder Dunkel – gilt für alle Fenster der App.
enum AppTheme: String, CaseIterable, Identifiable {
    case system, light, dark
    var id: String { rawValue }

    var title: String {
        switch self {
        case .system: return "System"
        case .light: return "Hell"
        case .dark: return "Dunkel"
        }
    }

    @MainActor
    func apply() {
        switch self {
        case .system: NSApp.appearance = nil
        case .light: NSApp.appearance = NSAppearance(named: .aqua)
        case .dark: NSApp.appearance = NSAppearance(named: .darkAqua)
        }
    }
}

/// Weicher Hintergrund mit drei Farbschleiern („Aurora“) wie in der PWA.
struct AuroraBackground: View {
    var body: some View {
        GeometryReader { geo in
            let r = max(geo.size.width, geo.size.height)
            ZStack {
                Palette.background
                RadialGradient(colors: [Palette.aurora1, .clear], center: UnitPoint(x: 0.15, y: 0.10),
                               startRadius: 0, endRadius: r * 0.6)
                RadialGradient(colors: [Palette.aurora2, .clear], center: UnitPoint(x: 0.90, y: 0.95),
                               startRadius: 0, endRadius: r * 0.55)
                RadialGradient(colors: [Palette.aurora3, .clear], center: UnitPoint(x: 0.85, y: 0.25),
                               startRadius: 0, endRadius: r * 0.5)
            }
        }
        .ignoresSafeArea()
    }
}
