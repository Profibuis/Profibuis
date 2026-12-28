import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';
import '../../shared/widgets/workspace_shell.dart';

class DashboardPage extends StatefulWidget {
  const DashboardPage({super.key});

  @override
  State<DashboardPage> createState() => _DashboardPageState();
}

class _DashboardPageState extends State<DashboardPage> {
  Map<String, String>? _ctx;
  bool _loading = true;
  String _roleView = 'Founder / Admin';
  final Set<String> _enabledWidgets = {'KPIs', 'Quick Actions', 'Kanban Snapshot', 'Agent Feed'};

  @override
  void initState() {
    super.initState();
    _loadContext();
  }

  Future<void> _loadContext() async {
    try {
      final ctx = await ProfibuisService.instance.getActiveContext();
      if (mounted) {
        setState(() {
          _ctx = ctx;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return WorkspaceShell(
      title: 'Command Centre',
      currentPath: '/dashboard',
      child: _loading
          ? const Center(child: Padding(padding: EdgeInsets.all(40), child: CircularProgressIndicator()))
          : _ctx == null
              ? _buildNoSession()
              : _buildLiveDashboard(_ctx!),
    );
  }

  Widget _buildNoSession() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Sign in to your Command Centre', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
            const SizedBox(height: 8),
            const Text('Sign in with your Supabase account to access your isolated organization workspace, Kanban pipeline, and live AI agents.'),
            const SizedBox(height: 16),
            Wrap(
              spacing: 12,
              children: [
                FilledButton(onPressed: () => context.go('/login'), child: const Text('Sign in')),
                OutlinedButton(onPressed: () => context.go('/signup'), child: const Text('Create Account')),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildLiveDashboard(Map<String, String> ctx) {
    final orgId = ctx['organization_id']!;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // HEADER + ROLE-FOCUSED VIEW + WIDGET CUSTOMIZER
        Wrap(
          alignment: WrapAlignment.spaceBetween,
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: 12,
          runSpacing: 12,
          children: [
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${ctx['workspace_name']} • $_roleView',
                  style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800),
                ),
                const SizedBox(height: 4),
                Text(
                  'Live Supabase Realtime • Sector: ${ctx['sector_key']}',
                  style: const TextStyle(color: ProfibuisColors.cyan, fontSize: 13, fontWeight: FontWeight.w600),
                ),
              ],
            ),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: ['Founder / Admin', 'Sales Rep', 'Operations'].map((r) {
                return ChoiceChip(
                  label: Text(r),
                  selected: _roleView == r,
                  onSelected: (_) => setState(() => _roleView = r),
                );
              }).toList(),
            ),
          ],
        ),
        const SizedBox(height: 14),

        // CUSTOMIZABLE WIDGETS BAR
        Wrap(
          spacing: 8,
          runSpacing: 8,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            const Text('Widgets:', style: TextStyle(fontSize: 12.5, fontWeight: FontWeight.w700)),
            ...['KPIs', 'Quick Actions', 'Kanban Snapshot', 'Agent Feed'].map((w) {
              final active = _enabledWidgets.contains(w);
              return FilterChip(
                label: Text(w, style: const TextStyle(fontSize: 12)),
                selected: active,
                visualDensity: VisualDensity.compact,
                onSelected: (v) {
                  setState(() {
                    if (v) {
                      _enabledWidgets.add(w);
                    } else {
                      _enabledWidgets.remove(w);
                    }
                  });
                },
              );
            }),
          ],
        ),
        const SizedBox(height: 18),

        // MOBILE-FIRST QUICK ACTIONS BAR
        if (_enabledWidgets.contains('Quick Actions')) ...[
          Wrap(
            spacing: 10,
            runSpacing: 10,
            children: [
              FilledButton.icon(
                onPressed: () => context.go('/leads'),
                icon: const Icon(Icons.person_add_rounded, size: 17),
                label: const Text('Add / View Leads'),
              ),
              OutlinedButton.icon(
                onPressed: () => context.go('/onboarding'),
                icon: const Icon(Icons.bolt_rounded, size: 17),
                label: const Text('60s Blueprint'),
              ),
              OutlinedButton.icon(
                onPressed: () => context.go('/agents'),
                icon: const Icon(Icons.auto_awesome_rounded, size: 17),
                label: const Text('Run AI Agent'),
              ),
              OutlinedButton.icon(
                onPressed: () => context.go('/analytics'),
                icon: const Icon(Icons.verified_user_rounded, size: 17),
                label: const Text('HITL Approvals'),
              ),
            ],
          ),
          const SizedBox(height: 20),
        ],

        // REALTIME KPI ROW
        if (_enabledWidgets.contains('KPIs')) ...[
          Wrap(
            spacing: 14,
            runSpacing: 14,
            children: [
              StreamBuilder<List<Map<String, dynamic>>>(
                stream: ProfibuisService.instance.streamLeads(orgId),
                builder: (context, snap) {
                  final count = snap.data?.length ?? 0;
                  return _KpiTile(title: 'Active Leads (Realtime)', value: '$count', icon: Icons.people_alt_rounded, color: ProfibuisColors.cyan);
                },
              ),
              StreamBuilder<List<Map<String, dynamic>>>(
                stream: ProfibuisService.instance.streamAgentExecutions(orgId),
                builder: (context, snap) {
                  final count = snap.data?.length ?? 0;
                  return _KpiTile(title: 'Agent Executions', value: '$count', icon: Icons.auto_awesome_rounded, color: ProfibuisColors.violet);
                },
              ),
              const _KpiTile(title: 'Canonical AI Agents', value: '12', icon: Icons.hub_rounded, color: ProfibuisColors.emerald),
              const _KpiTile(title: 'HITL Billing Gate', value: 'Active', icon: Icons.verified_user_rounded, color: ProfibuisColors.amber),
            ],
          ),
          const SizedBox(height: 22),
        ],

        // KANBAN PIPELINE SNAPSHOT
        if (_enabledWidgets.contains('Kanban Snapshot')) ...[
          Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text('Pipeline Kanban Snapshot', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w700)),
                      TextButton(onPressed: () => context.go('/leads'), child: const Text('Open Full Kanban →')),
                    ],
                  ),
                  const SizedBox(height: 10),
                  StreamBuilder<List<Map<String, dynamic>>>(
                    stream: ProfibuisService.instance.streamLeads(orgId),
                    builder: (context, snap) {
                      final rows = snap.data ?? [];
                      if (rows.isEmpty) {
                        return const Text('No deals in pipeline yet. Add a lead to populate your Kanban board.');
                      }
                      final stages = ['WhatsApp Inquiry', 'Qualified', 'Proposal Sent', 'Won'];
                      return Wrap(
                        spacing: 12,
                        runSpacing: 12,
                        children: stages.map((st) {
                          final count = rows.where((r) => r['stage'] == st).length;
                          return Container(
                            width: 190,
                            padding: const EdgeInsets.all(12),
                            decoration: BoxDecoration(
                              borderRadius: BorderRadius.circular(12),
                              color: Colors.white.withValues(alpha: 0.04),
                              border: Border.all(color: Colors.white.withValues(alpha: 0.08)),
                            ),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(st, style: const TextStyle(fontSize: 12, color: ProfibuisColors.cyan, fontWeight: FontWeight.w700)),
                                const SizedBox(height: 4),
                                Text('$count deals', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
                              ],
                            ),
                          );
                        }).toList(),
                      );
                    },
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 22),
        ],

        // REALTIME AGENT EXECUTION FEED
        if (_enabledWidgets.contains('Agent Feed'))
          Card(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text('Live Agent Execution & Activity Timeline', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w700)),
                      TextButton(onPressed: () => context.go('/agents'), child: const Text('Run Agent →')),
                    ],
                  ),
                  const SizedBox(height: 12),
                  StreamBuilder<List<Map<String, dynamic>>>(
                    stream: ProfibuisService.instance.streamAgentExecutions(orgId),
                    builder: (context, snap) {
                      if (snap.connectionState == ConnectionState.waiting && !snap.hasData) {
                        return const LinearProgressIndicator();
                      }
                      final rows = snap.data ?? [];
                      if (rows.isEmpty) {
                        return const Text('No agent executions yet. Visit 12 AI Agents to run your first verified action.');
                      }
                      return Column(
                        children: rows.take(6).map((r) {
                          return ListTile(
                            dense: true,
                            leading: const Icon(Icons.check_circle_rounded, color: ProfibuisColors.emerald, size: 18),
                            title: Text('${r['agent_id']} — ${r['summary']}'),
                            subtitle: Text('Status: ${r['status']}'),
                          );
                        }).toList(),
                      );
                    },
                  ),
                ],
              ),
            ),
          ),
      ],
    );
  }
}

class _KpiTile extends StatelessWidget {
  final String title;
  final String value;
  final IconData icon;
  final Color color;

  const _KpiTile({
    required this.title,
    required this.value,
    required this.icon,
    required this.color,
  });

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 230,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, color: color, size: 22),
              const SizedBox(height: 10),
              Text(value, style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w800)),
              const SizedBox(height: 2),
              Text(title, style: const TextStyle(fontSize: 12.5)),
            ],
          ),
        ),
      ),
    );
  }
}
