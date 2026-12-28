import 'package:flutter/foundation.dart';

class AppConfig {
  static const String supabaseUrl = String.fromEnvironment(
    'SUPABASE_URL',
    defaultValue: 'https://yqwfcbsybmcrqorqxwvd.supabase.co',
  );

  static const String supabasePublishableKey = String.fromEnvironment(
    'SUPABASE_PUBLISHABLE_KEY',
    defaultValue: 'sb_publishable_CInL4NZ6fppk5wcbinkmWQ_txBpKhek',
  );

  static String get apiBaseUrl {
    const env = String.fromEnvironment('PROFIBUIS_API_URL', defaultValue: '');
    if (env.isNotEmpty) return env;
    if (kIsWeb) {
      final origin = Uri.base.origin;
      if (origin.startsWith('http')) return origin;
    }
    return 'http://127.0.0.1:8000';
  }
}
