import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';
import 'teri_copilot_widget.dart';

class WorkspaceShell extends StatefulWidget {
  final String title;
  final String currentPath;
  final Widget child;

  const WorkspaceShell({
    super.key,
    required this.title,
    required this.currentPath,
    required this.child,
  });

  @override
  State<WorkspaceShell> createState() => _WorkspaceShellState();
}

class _WorkspaceShellState extends State<WorkspaceShell> {
  static const _navItems = [
    (label: 'Command Centre', path: '/dashboard', icon: Icons.dashboard_rounded),
    (label: '12 AI Agents', path: '/agents', icon: Icons.auto_awesome_rounded),
    (label: 'Leads & Clients', path: '/leads', icon: Icons.people_alt_rounded),
    (label: 'Workflow Studio', path: '/workflows', icon: Icons.account_tree_rounded),
    (label: 'Analytics & HITL', path: '/analytics', icon: Icons.bar_chart_rounded),
    (label: '60s Onboarding', path: '/onboarding', icon: Icons.bolt_rounded),
    (label: 'Learning Centre', path: '/learning', icon: Icons.school_rounded),
    (label: 'Settings', path: '/settings', icon: Icons.settings_rounded),
  ];

  void _openCommandPalette() {
    showDialog(
      context: context,
      builder: (ctx) {
        String query = '';
        return StatefulBuilder(
          builder: (ctx, setLocal) {
            final matches = _navItems
                .where((n) => n.label.toLowerCase().contains(query.toLowerCase()))
                .toList();
            return AlertDialog(
              title: const Text('Quick Command (Ctrl+K)'),
              content: SizedBox(
                width: 420,
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    TextField(
                      autofocus: true,
                      decoration: const InputDecoration(
                        prefixIcon: Icon(Icons.search_rounded),
                        hintText: 'Jump to module or page...',
                      ),
                      onChanged: (v) => setLocal(() => query = v),
                    ),
                    const SizedBox(height: 12),
                    ...matches.map((m) => ListTile(
                          dense: true,
                          leading: Icon(m.icon, size: 18, color: ProfibuisColors.cyan),
                          title: Text(m.label),
                          onTap: () {
                            Navigator.of(ctx).pop();
                            context.go(m.path);
                          },
                        )),
                  ],
                ),
              ),
            );
          },
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final isWide = MediaQuery.of(context).size.width >= 960;
    final user = ProfibuisService.instance.currentUser;

    return CallbackShortcuts(
      bindings: {
        const SingleActivator(LogicalKeyboardKey.keyK, control: true): _openCommandPalette,
      },
      child: Focus(
        autofocus: true,
        child: Scaffold(
          appBar: AppBar(
            title: Row(
              children: [
                Container(
                  width: 30,
                  height: 30,
                  decoration: BoxDecoration(
                    gradient: ProfibuisColors.brandGradient,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  alignment: Alignment.center,
                  child: const Text('P.', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w800)),
                ),
                const SizedBox(width: 10),
                Text(widget.title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 17)),
              ],
            ),
            actions: [
              OutlinedButton.icon(
                onPressed: _openCommandPalette,
                icon: const Icon(Icons.search_rounded, size: 16),
                label: const Text('Ctrl+K'),
              ),
              const SizedBox(width: 8),
              if (user != null)
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 6),
                  child: Chip(
                    label: Text(user.email ?? 'Signed in', style: const TextStyle(fontSize: 12)),
                  ),
                ),
              IconButton(
                tooltip: 'Toggle Theme',
                onPressed: ProfibuisTheme.toggleTheme,
                icon: ValueListenableBuilder<ThemeMode>(
                  valueListenable: ProfibuisTheme.themeMode,
                  builder: (_, mode, __) => Icon(
                    mode == ThemeMode.dark ? Icons.light_mode_rounded : Icons.dark_mode_rounded,
                  ),
                ),
              ),
              TextButton.icon(
                onPressed: () => context.go('/'),
                icon: const Icon(Icons.public_rounded, size: 18),
                label: const Text('Website'),
              ),
              const SizedBox(width: 8),
            ],
          ),
          drawer: isWide
              ? null
              : Drawer(
                  child: ListView(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    children: _navItems.map((item) {
                      final selected = widget.currentPath == item.path;
                      return ListTile(
                        leading: Icon(item.icon, color: selected ? ProfibuisColors.cyan : null),
                        title: Text(item.label),
                        selected: selected,
                        onTap: () {
                          Navigator.of(context).pop();
                          context.go(item.path);
                        },
                      );
                    }).toList(),
                  ),
                ),
          body: Stack(
            children: [
              Row(
                children: [
                  if (isWide)
                    Container(
                      width: 236,
                      decoration: BoxDecoration(
                        border: Border(
                          right: BorderSide(
                            color: Theme.of(context).brightness == Brightness.dark
                                ? ProfibuisColors.borderDark
                                : ProfibuisColors.borderLight,
                          ),
                        ),
                      ),
                      child: ListView(
                        padding: const EdgeInsets.all(12),
                        children: _navItems.map((item) {
                          final selected = widget.currentPath == item.path;
                          return Padding(
                            padding: const EdgeInsets.only(bottom: 4),
                            child: ListTile(
                              dense: true,
                              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                              selected: selected,
                              selectedTileColor: ProfibuisColors.violet.withValues(alpha: 0.25),
                              leading: Icon(
                                item.icon,
                                size: 19,
                                color: selected ? ProfibuisColors.cyan : null,
                              ),
                              title: Text(
                                item.label,
                                style: TextStyle(
                                  fontWeight: selected ? FontWeight.w700 : FontWeight.w500,
                                  fontSize: 13.5,
                                ),
                              ),
                              onTap: () => context.go(item.path),
                            ),
                          );
                        }).toList(),
                      ),
                    ),
                  Expanded(
                    child: SingleChildScrollView(
                      padding: const EdgeInsets.fromLTRB(20, 20, 20, 90),
                      child: widget.child,
                    ),
                  ),
                ],
              ),
              const TeriCopilotWidget(),
            ],
          ),
        ),
      ),
    );
  }
}
