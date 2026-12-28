import 'package:flutter/material.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';
import '../../shared/widgets/workspace_shell.dart';

class WorkflowsPage extends StatefulWidget {
  const WorkflowsPage({super.key});

  @override
  State<WorkflowsPage> createState() => _WorkflowsPageState();
}

class _WorkflowsPageState extends State<WorkflowsPage> {
  Map<String, String>? _ctx;
  List<Map<String, dynamic>> _workflows = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final ctx = await ProfibuisService.instance.getActiveContext();
      List<Map<String, dynamic>> wf = [];
      if (ctx != null) {
        wf = await ProfibuisService.instance.fetchWorkflows(ctx['organization_id']!);
      }
      if (mounted) {
        setState(() {
          _ctx = ctx;
          _workflows = wf;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _createDefaultWorkflow() async {
    if (_ctx == null) return;
    await ProfibuisService.instance.createWorkflow(
      organizationId: _ctx!['organization_id']!,
      workspaceId: _ctx!['workspace_id']!,
      name: '360° Lead Qualification → HITL Approval',
      description: 'Captures inquiry, runs Aegis security check, qualifies BANT, and queues human invoice approval.',
    );
    await _load();
  }

  @override
  Widget build(BuildContext context) {
    const pipelineSteps = [
      ('1. Inbound Trigger', 'WhatsApp / Web / QR', ProfibuisColors.violet),
      ('2. Aegis Firewall', 'PII Mask & Opt-Out Check', ProfibuisColors.rose),
      ('3. Concierge BANT', 'Sub-2s Qualification', ProfibuisColors.cyan),
      ('4. Human Approval', 'Invoice & Broadcast Gate', ProfibuisColors.amber),
    ];

    return WorkspaceShell(
      title: 'Workflow Studio',
      currentPath: '/workflows',
      child: _loading
          ? const Center(child: CircularProgressIndicator())
          : Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(20),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            const Text('360° Autonomous Workflow Canvas', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
                            FilledButton.icon(
                              onPressed: _ctx == null ? null : _createDefaultWorkflow,
                              icon: const Icon(Icons.add_rounded, size: 18),
                              label: const Text('Save Workflow'),
                            ),
                          ],
                        ),
                        const SizedBox(height: 16),
                        Wrap(
                          spacing: 12,
                          runSpacing: 12,
                          children: pipelineSteps.map((s) {
                            return Container(
                              width: 210,
                              padding: const EdgeInsets.all(14),
                              decoration: BoxDecoration(
                                borderRadius: BorderRadius.circular(14),
                                border: Border.all(color: s.$3.withValues(alpha: 0.6)),
                                color: s.$3.withValues(alpha: 0.12),
                              ),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(s.$1, style: TextStyle(fontWeight: FontWeight.w800, color: s.$3)),
                                  const SizedBox(height: 4),
                                  Text(s.$2, style: const TextStyle(fontSize: 12.5)),
                                ],
                              ),
                            );
                          }).toList(),
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                ..._workflows.map((w) => Card(
                      child: ListTile(
                        leading: const Icon(Icons.account_tree_rounded, color: ProfibuisColors.cyan),
                        title: Text(w['name'].toString(), style: const TextStyle(fontWeight: FontWeight.w700)),
                        subtitle: Text(w['description'].toString()),
                        trailing: Chip(label: Text(w['is_enabled'] == true ? 'Enabled' : 'Paused')),
                      ),
                    )),
              ],
            ),
    );
  }
}
