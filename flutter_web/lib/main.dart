import 'package:flutter/material.dart';
import 'package:flutter_web_plugins/url_strategy.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'app_router.dart';
import 'core/config/app_config.dart';
import 'core/theme/profibuis_theme.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  usePathUrlStrategy();

  ErrorWidget.builder = (FlutterErrorDetails details) {
    return Material(
      color: ProfibuisColors.obsidian,
      child: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(
            'Something went wrong rendering this view. Please refresh or navigate home.',
            textAlign: TextAlign.center,
            style: const TextStyle(color: ProfibuisColors.textLight, fontSize: 15),
          ),
        ),
      ),
    );
  };

  try {
    await Supabase.initialize(
      url: AppConfig.supabaseUrl,
      anonKey: AppConfig.supabasePublishableKey,
    );
  } catch (_) {
    // Allow public site & offline preview to render even if Supabase is unreachable.
  }

  runApp(const ProfibuisApp());
}

class ProfibuisApp extends StatelessWidget {
  const ProfibuisApp({super.key});

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<ThemeMode>(
      valueListenable: ProfibuisTheme.themeMode,
      builder: (_, mode, __) {
        return MaterialApp.router(
          title: 'Profibuis — Autonomous AI Business Operating System',
          debugShowCheckedModeBanner: false,
          theme: ProfibuisTheme.lightTheme(),
          darkTheme: ProfibuisTheme.darkTheme(),
          themeMode: mode,
          routerConfig: appRouter,
        );
      },
    );
  }
}
