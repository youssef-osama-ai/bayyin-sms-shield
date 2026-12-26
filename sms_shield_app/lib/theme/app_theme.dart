import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// Bayyin (بَيِّن) — Optical Signal Clarity Design System
/// Directly implemented from Google Stitch Project `9175357238077320789`.
class BayyinPalette {
  // Surgical Semantic Signals (shared across modes)
  static const Color accent = Color(0xFFE11D48); // Precision Crimson
  static const Color safe = Color(0xFF059669); // Authenticated Emerald
  static const Color safeContainerLight = Color(0xFFD1FAE5);
  static const Color onSafeContainerLight = Color(0xFF065F46);
  static const Color safeContainerDark = Color(0xFF064E3B);
  static const Color onSafeContainerDark = Color(0xFFA7F3D0);

  static const Color caution = Color(0xFFB45309); // Warm Amber
  static const Color cautionContainer = Color(0xFFFEF3C7);
  static const Color onCautionContainer = Color(0xFF78350F);

  static const Color danger = Color(0xFFBE123C);
  static const Color dangerContainerLight = Color(0xFFFFE4E6);
  static const Color onDangerContainerLight = Color(0xFF881337);
  static const Color dangerContainerDark = Color(0xFF881337);
  static const Color onDangerContainerDark = Color(0xFFFFDCDC);

  // Light Mode — Warm Alabaster Architectural Paper
  static const Color lightPrimary = Color(0xFF18181B);
  static const Color lightOnPrimary = Color(0xFFFFFFFF);
  static const Color lightBackground = Color(0xFFF9F9F7);
  static const Color lightSurfaceLowest = Color(0xFFFFFFFF);
  static const Color lightSurfaceLow = Color(0xFFF4F4F2);
  static const Color lightSurfaceContainer = Color(0xFFEEEEEC);
  static const Color lightSurfaceHigh = Color(0xFFE8E8E6);
  static const Color lightOnSurface = Color(0xFF1A1C1B);
  static const Color lightOnSurfaceVariant = Color(0xFF47464B);
  static const Color lightOutlineVariant = Color(0xFFC8C5CB);

  // Dark Mode — Matte Obsidian Carbon & Security Emerald (ZERO Blue, ZERO Purple!)
  static const Color darkPrimary = Color(0xFF10B981); // Security Emerald
  static const Color darkOnPrimary = Color(0xFF04140E);
  static const Color darkBackground = Color(0xFF0B0D0C); // Matte Obsidian Carbon
  static const Color darkSurfaceLowest = Color(0xFF070908);
  static const Color darkSurfaceLow = Color(0xFF141816); // Elevated Charcoal
  static const Color darkSurfaceContainer = Color(0xFF1B211E); // Graphite Card
  static const Color darkSurfaceHigh = Color(0xFF242C28);
  static const Color darkOnSurface = Color(0xFFF4F4F0); // Warm Alabaster
  static const Color darkOnSurfaceVariant = Color(0xFF9CA39E); // Warm Stone
  static const Color darkOutlineVariant = Color(0xFF2C3631);
  static const Color darkTertiary = Color(0xFF34D399); // Luminous Mint Emerald
  static const Color darkSecondary = Color(0xFFFB7185); // Precision Crimson
}

/// Adaptive theme helpers so every screen looks native in BOTH Light & Dark modes.
class AppTheme {
  static bool isDark(BuildContext context) =>
      Theme.of(context).brightness == Brightness.dark;

  static Color bg(BuildContext context) =>
      isDark(context) ? BayyinPalette.darkBackground : BayyinPalette.lightBackground;

  static Color cardSurface(BuildContext context) => isDark(context)
      ? BayyinPalette.darkSurfaceLow
      : BayyinPalette.lightSurfaceLowest;

  static Color surfaceLow(BuildContext context) => isDark(context)
      ? BayyinPalette.darkSurfaceLow
      : BayyinPalette.lightSurfaceLow;

  static Color surfaceContainer(BuildContext context) => isDark(context)
      ? BayyinPalette.darkSurfaceContainer
      : BayyinPalette.lightSurfaceContainer;

  static Color surfaceHigh(BuildContext context) => isDark(context)
      ? BayyinPalette.darkSurfaceHigh
      : BayyinPalette.lightSurfaceHigh;

  static Color primary(BuildContext context) =>
      isDark(context) ? BayyinPalette.darkPrimary : BayyinPalette.lightPrimary;

  static Color onPrimary(BuildContext context) => isDark(context)
      ? BayyinPalette.darkOnPrimary
      : BayyinPalette.lightOnPrimary;

  static Color onSurface(BuildContext context) => isDark(context)
      ? BayyinPalette.darkOnSurface
      : BayyinPalette.lightOnSurface;

  static Color onSurfaceVariant(BuildContext context) => isDark(context)
      ? BayyinPalette.darkOnSurfaceVariant
      : BayyinPalette.lightOnSurfaceVariant;

  static Color outlineVariant(BuildContext context) => isDark(context)
      ? BayyinPalette.darkOutlineVariant
      : BayyinPalette.lightOutlineVariant;

  static Color safeContainer(BuildContext context) => isDark(context)
      ? BayyinPalette.safeContainerDark
      : BayyinPalette.safeContainerLight;

  static Color onSafeContainer(BuildContext context) => isDark(context)
      ? BayyinPalette.onSafeContainerDark
      : BayyinPalette.onSafeContainerLight;

  static Color dangerContainer(BuildContext context) => isDark(context)
      ? BayyinPalette.dangerContainerDark
      : BayyinPalette.dangerContainerLight;

  static Color onDangerContainer(BuildContext context) => isDark(context)
      ? BayyinPalette.onDangerContainerDark
      : BayyinPalette.onDangerContainerLight;

  static Color statusColor(BuildContext context, String status) {
    switch (status.toUpperCase()) {
      case 'SCAM':
        return isDark(context) ? BayyinPalette.darkSecondary : BayyinPalette.accent;
      case 'SUSPICIOUS':
        return BayyinPalette.caution;
      case 'OTP':
      case 'SAFE':
        return isDark(context) ? BayyinPalette.darkTertiary : BayyinPalette.safe;
      default:
        return onSurfaceVariant(context);
    }
  }

  static Color statusContainerColor(BuildContext context, String status) {
    switch (status.toUpperCase()) {
      case 'SCAM':
        return dangerContainer(context);
      case 'SUSPICIOUS':
        return BayyinPalette.cautionContainer;
      case 'OTP':
        return safeContainer(context);
      default:
        return surfaceContainer(context);
    }
  }

  static Color statusOnContainerColor(BuildContext context, String status) {
    switch (status.toUpperCase()) {
      case 'SCAM':
        return onDangerContainer(context);
      case 'SUSPICIOUS':
        return BayyinPalette.onCautionContainer;
      case 'OTP':
        return onSafeContainer(context);
      default:
        return onSurfaceVariant(context);
    }
  }

  static IconData iconForStatus(String status) {
    switch (status.toUpperCase()) {
      case 'SCAM':
        return Icons.gpp_bad_outlined;
      case 'SUSPICIOUS':
        return Icons.warning_amber_rounded;
      case 'OTP':
        return Icons.verified_outlined;
      default:
        return Icons.check_circle_outline_rounded;
    }
  }

  static String labelForStatus(String status) {
    switch (status.toUpperCase()) {
      case 'SCAM':
        return 'احتيال مؤكد';
      case 'SUSPICIOUS':
        return 'مشبوه';
      case 'OTP':
        return 'موثوق • OTP';
      default:
        return 'آمن';
    }
  }

  static TextStyle headlineStyle(
    BuildContext context, {
    double fontSize = 20,
    FontWeight fontWeight = FontWeight.w700,
    Color? color,
  }) {
    return GoogleFonts.notoKufiArabic(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color ?? onSurface(context),
      height: 1.35,
    );
  }

  static TextStyle monoStyle(
    BuildContext context, {
    double fontSize = 13,
    FontWeight fontWeight = FontWeight.w600,
    Color? color,
    double letterSpacing = 0.2,
  }) {
    return GoogleFonts.jetBrainsMono(
      fontSize: fontSize,
      fontWeight: fontWeight,
      color: color ?? onSurface(context),
      letterSpacing: letterSpacing,
      fontFeatures: const [FontFeature.tabularFigures()],
    );
  }

  static ThemeData lightTheme() {
    final base = ThemeData.light(useMaterial3: true);
    final bodyText = GoogleFonts.notoSansArabicTextTheme(base.textTheme).apply(
      bodyColor: BayyinPalette.lightOnSurface,
      displayColor: BayyinPalette.lightOnSurface,
    );
    return base.copyWith(
      brightness: Brightness.light,
      scaffoldBackgroundColor: BayyinPalette.lightBackground,
      colorScheme: const ColorScheme.light(
        primary: BayyinPalette.lightPrimary,
        onPrimary: BayyinPalette.lightOnPrimary,
        secondary: BayyinPalette.accent,
        onSecondary: Colors.white,
        tertiary: BayyinPalette.safe,
        surface: BayyinPalette.lightBackground,
        onSurface: BayyinPalette.lightOnSurface,
        error: BayyinPalette.danger,
      ),
      textTheme: bodyText.copyWith(
        displayLarge: GoogleFonts.notoKufiArabic(
          fontSize: 28,
          fontWeight: FontWeight.w700,
          color: BayyinPalette.lightOnSurface,
        ),
        headlineMedium: GoogleFonts.notoKufiArabic(
          fontSize: 20,
          fontWeight: FontWeight.w700,
          color: BayyinPalette.lightOnSurface,
        ),
        titleLarge: GoogleFonts.notoKufiArabic(
          fontSize: 18,
          fontWeight: FontWeight.w600,
          color: BayyinPalette.lightOnSurface,
        ),
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: BayyinPalette.lightBackground,
        foregroundColor: BayyinPalette.lightOnSurface,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: false,
        titleTextStyle: GoogleFonts.notoKufiArabic(
          fontSize: 19,
          fontWeight: FontWeight.w700,
          color: BayyinPalette.lightOnSurface,
        ),
      ),
      cardTheme: CardThemeData(
        color: BayyinPalette.lightSurfaceLowest,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
          side: BorderSide(
            color: BayyinPalette.lightOutlineVariant.withValues(alpha: 0.45),
          ),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: BayyinPalette.lightSurfaceLow,
        hintStyle: const TextStyle(color: BayyinPalette.lightOnSurfaceVariant),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(18),
          borderSide: BorderSide.none,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(18),
          borderSide: BorderSide(
            color: BayyinPalette.lightOutlineVariant.withValues(alpha: 0.5),
          ),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(18),
          borderSide: const BorderSide(
            color: BayyinPalette.lightPrimary,
            width: 1.5,
          ),
        ),
      ),
    );
  }

  static ThemeData darkTheme() {
    final base = ThemeData.dark(useMaterial3: true);
    final bodyText = GoogleFonts.notoSansArabicTextTheme(base.textTheme).apply(
      bodyColor: BayyinPalette.darkOnSurface,
      displayColor: BayyinPalette.darkOnSurface,
    );
    return base.copyWith(
      brightness: Brightness.dark,
      scaffoldBackgroundColor: BayyinPalette.darkBackground,
      colorScheme: const ColorScheme.dark(
        primary: BayyinPalette.darkPrimary,
        onPrimary: BayyinPalette.darkOnPrimary,
        secondary: BayyinPalette.accent,
        onSecondary: Colors.white,
        tertiary: BayyinPalette.darkTertiary,
        surface: BayyinPalette.darkBackground,
        onSurface: BayyinPalette.darkOnSurface,
        error: BayyinPalette.danger,
      ),
      textTheme: bodyText.copyWith(
        displayLarge: GoogleFonts.notoKufiArabic(
          fontSize: 28,
          fontWeight: FontWeight.w700,
          color: BayyinPalette.darkOnSurface,
        ),
        headlineMedium: GoogleFonts.notoKufiArabic(
          fontSize: 20,
          fontWeight: FontWeight.w700,
          color: BayyinPalette.darkOnSurface,
        ),
        titleLarge: GoogleFonts.notoKufiArabic(
          fontSize: 18,
          fontWeight: FontWeight.w600,
          color: BayyinPalette.darkOnSurface,
        ),
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: BayyinPalette.darkBackground,
        foregroundColor: BayyinPalette.darkOnSurface,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: false,
        titleTextStyle: GoogleFonts.notoKufiArabic(
          fontSize: 19,
          fontWeight: FontWeight.w700,
          color: BayyinPalette.darkOnSurface,
        ),
      ),
      cardTheme: CardThemeData(
        color: BayyinPalette.darkSurfaceLow,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
          side: BorderSide(
            color: BayyinPalette.darkOutlineVariant.withValues(alpha: 0.45),
          ),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: BayyinPalette.darkSurfaceContainer,
        hintStyle: const TextStyle(color: BayyinPalette.darkOnSurfaceVariant),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(18),
          borderSide: BorderSide.none,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(18),
          borderSide: BorderSide(
            color: BayyinPalette.darkOutlineVariant.withValues(alpha: 0.55),
          ),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(18),
          borderSide: const BorderSide(
            color: BayyinPalette.darkPrimary,
            width: 1.5,
          ),
        ),
      ),
    );
  }
}
