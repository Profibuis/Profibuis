import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';
import '../../shared/widgets/workspace_shell.dart';

class SettingsPage extends StatelessWidget {
  const SettingsPage({super.key});

  @override
  Widget build(BuildContext context) {
    final user = ProfibuisService.instance.currentUser;
    return WorkspaceShell(
      title: 'Settings & Security',
      currentPath: '/settings',
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Account & Workspace', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
              const SizedBox(height: 12),
              ListTile(
                contentPadding: EdgeInsets.zero,
                leading: const Icon(Icons.person_rounded),
                title: Text(user?.email ?? 'Not signed in'),
                subtitle: Text(user != null ? 'User ID: ${user.id}' : 'Sign in to manage workspace'),
              ),
              const Divider(),
              SwitchListTile(
                contentPadding: EdgeInsets.zero,
                title: const Text('Dark Mode (Deep Obsidian)'),
                value: ProfibuisTheme.themeMode.value == ThemeMode.dark,
                onChanged: (_) => ProfibuisTheme.toggleTheme(),
              ),
              const SizedBox(height: 16),
              if (user != null)
                OutlinedButton.icon(
                  onPressed: () async {
                    await ProfibuisService.instance.signOut();
                    if (context.mounted) context.go('/');
                  },
                  icon: const Icon(Icons.logout_rounded),
                  label: const Text('Sign out'),
                )
              else
                FilledButton(
                  onPressed: () => context.go('/login'),
                  child: const Text('Sign in'),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
