import 'package:flutter/material.dart';
import '../../core/services/profibuis_service.dart';
import '../../shared/widgets/workspace_shell.dart';

class AnalyticsPage extends StatefulWidget {
  const AnalyticsPage({super.key});

  @override
  State<AnalyticsPage> createState() => _AnalyticsPageState();
}

class _AnalyticsPageState extends State<AnalyticsPage> {
  Map<String, String>? _ctx;
  List<Map<String, dynamic>> _opps = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final ctx = await ProfibuisService.instance.getActiveContext();
      List<Map<String, dynamic>> opps = [];
      if (ctx != null) {
        opps = await ProfibuisService.instance.fetchOpportunities(ctx['organization_id']!);
      }
      if (mounted) {
        setState(() {
          _ctx = ctx;
          _opps = opps;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _createSampleOpp() async {
    if (_ctx == null) return;
    await ProfibuisService.instance.createOpportunity(
      organizationId: _ctx!['organization_id']!,
      workspaceId: _ctx!['workspace_id']!,
      title: 'Enterprise Annual License Proposal',
      valueAmount: 19500,
    );
    await _load();
  }

  Future<void> _approve(String id) async {
    await ProfibuisService.instance.approveOpportunity(id);
    await _load();
  }

  @override
  Widget build(BuildContext context) {
    return WorkspaceShell(
      title: 'Analytics & HITL Approvals',
      currentPath: '/analytics',
      child: _loading
          ? const Center(child: CircularProgressIndicator())
          : Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text('Human-in-the-Loop Opportunity & Invoice Gate', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
                    FilledButton.icon(
                      onPressed: _ctx == null ? null : _createSampleOpp,
                      icon: const Icon(Icons.add_rounded),
                      label: const Text('New Proposal'),
                    ),
                  ],
                ),
                const SizedBox(height: 14),
                if (_opps.isEmpty)
                  const Card(
                    child: Padding(
                      padding: EdgeInsets.all(24),
                      child: Text('No opportunities yet. Create a proposal to test PENDING_APPROVAL → APPROVED.'),
                    ),
                  )
                else
                  ..._opps.map((o) {
                    final status = o['approval_status'].toString();
                    final pending = status == 'PENDING_APPROVAL';
                    return Card(
                      child: ListTile(
                        title: Text(o['title'].toString(), style: const TextStyle(fontWeight: FontWeight.w700)),
                        subtitle: Text('${o['currency']} ${o['value_amount']} • Status: $status'),
                        trailing: pending
                            ? FilledButton(
                                onPressed: () => _approve(o['id'].toString()),
                                child: const Text('Approve'),
                              )
                            : const Chip(
                                label: Text('Approved'),
                                backgroundColor: Color(0x3310B981),
                              ),
                      ),
                    );
                  }),
              ],
            ),
    );
  }
}
