import 'package:flutter/material.dart';

class ProfibuisColors {
  static const Color obsidian = Color(0xFF07081F);
  static const Color graphite = Color(0xFF11143A);
  static const Color elevated = Color(0xFF171B4A);
  static const Color borderDark = Color(0x1AFFFFFF);

  static const Color violet = Color(0xFF6D28D9);
  static const Color magenta = Color(0xFFD946EF);
  static const Color electricBlue = Color(0xFF3B82F6);
  static const Color cyan = Color(0xFF22D3EE);
  static const Color emerald = Color(0xFF10B981);
  static const Color amber = Color(0xFFF59E0B);
  static const Color rose = Color(0xFFE11D48);

  static const Color textLight = Color(0xFFF8FAFC);
  static const Color mutedLight = Color(0xFFA5ADCB);

  static const Color canvasLight = Color(0xFFF4F6FB);
  static const Color surfaceLight = Color(0xFFFFFFFF);
  static const Color borderLight = Color(0xFFE2E8F0);
  static const Color inkDark = Color(0xFF0F172A);
  static const Color mutedDark = Color(0xFF475569);

  static const LinearGradient brandGradient = LinearGradient(
    colors: [violet, electricBlue, cyan],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const LinearGradient heroHeadlineGradient = LinearGradient(
    colors: [Color(0xFFA78BFA), magenta, electricBlue, cyan],
    begin: Alignment.centerLeft,
    end: Alignment.centerRight,
  );
}

class ProfibuisTheme {
  static final ValueNotifier<ThemeMode> themeMode = ValueNotifier(ThemeMode.dark);

  static void toggleTheme() {
    themeMode.value =
        themeMode.value == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
  }

  static ThemeData darkTheme() {
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      fontFamily: 'Plus Jakarta Sans',
      scaffoldBackgroundColor: ProfibuisColors.obsidian,
      colorScheme: const ColorScheme.dark(
        primary: ProfibuisColors.violet,
        onPrimary: Colors.white,
        secondary: ProfibuisColors.cyan,
        onSecondary: ProfibuisColors.obsidian,
        surface: ProfibuisColors.graphite,
        onSurface: ProfibuisColors.textLight,
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: ProfibuisColors.violet,
          foregroundColor: Colors.white,
          textStyle: const TextStyle(fontWeight: FontWeight.w700),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          foregroundColor: ProfibuisColors.textLight,
          side: const BorderSide(color: Color(0x33FFFFFF)),
          textStyle: const TextStyle(fontWeight: FontWeight.w600),
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(
          foregroundColor: ProfibuisColors.cyan,
          textStyle: const TextStyle(fontWeight: FontWeight.w600),
        ),
      ),
      cardTheme: CardThemeData(
        color: ProfibuisColors.graphite.withValues(alpha: 0.78),
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: const BorderSide(color: ProfibuisColors.borderDark),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: const Color(0xFF0D1030),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: ProfibuisColors.borderDark),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: ProfibuisColors.borderDark),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: ProfibuisColors.cyan, width: 1.5),
        ),
      ),
    );
  }

  static ThemeData lightTheme() {
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.light,
      fontFamily: 'Plus Jakarta Sans',
      scaffoldBackgroundColor: ProfibuisColors.canvasLight,
      colorScheme: const ColorScheme.light(
        primary: ProfibuisColors.violet,
        secondary: ProfibuisColors.electricBlue,
        surface: ProfibuisColors.surfaceLight,
        onSurface: ProfibuisColors.inkDark,
      ),
      cardTheme: CardThemeData(
        color: ProfibuisColors.surfaceLight,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: const BorderSide(color: ProfibuisColors.borderLight),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: const Color(0xFFEDF1F8),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(12),
          borderSide: const BorderSide(color: ProfibuisColors.borderLight),
        ),
      ),
    );
  }
}
