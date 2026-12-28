import 'package:flutter/material.dart';
import '../../core/models/profibuis_models.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';
import '../../shared/widgets/workspace_shell.dart';

class LeadsPage extends StatefulWidget {
  const LeadsPage({super.key});

  @override
  State<LeadsPage> createState() => _LeadsPageState();
}

class _LeadsPageState extends State<LeadsPage> {
  Map<String, String>? _ctx;
  List<LeadRecord> _leads = [];
  String _search = '';
  bool _loading = true;
  bool _kanbanView = true;
  LeadRecord? _selectedLead;
  String _followUpChannel = 'Email';
  final _followUpCtrl = TextEditingController();

  static const _stages = ['WhatsApp Inquiry', 'Qualified', 'Proposal Sent', 'Won'];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final ctx = await ProfibuisService.instance.getActiveContext();
      List<LeadRecord> leads = [];
      if (ctx != null) {
        leads = await ProfibuisService.instance.fetchLeads(ctx['organization_id']!);
      }
      if (mounted) {
        setState(() {
          _ctx = ctx;
          _leads = leads;
          _loading = false;
          if (_selectedLead != null) {
            _selectedLead = leads.where((l) => l.id == _selectedLead!.id).firstOrNull;
          }
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _advanceStage(LeadRecord lead) async {
    final idx = _stages.indexOf(lead.stage);
    final nextStage = idx >= 0 && idx < _stages.length - 1 ? _stages[idx + 1] : _stages.first;
    await ProfibuisService.instance.updateLeadStage(lead.id, nextStage);
    await _load();
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('${lead.name} moved to $nextStage')),
      );
    }
  }

  Future<void> _sendFollowUp() async {
    if (_selectedLead == null || _ctx == null || _followUpCtrl.text.trim().isEmpty) return;
    final msg = _followUpCtrl.text.trim();
    final updatedNotes = '${_selectedLead!.notes}\n[$_followUpChannel Follow-Up] $msg'.trim();
    await ProfibuisService.instance.updateLeadNotes(_selectedLead!.id, updatedNotes);
    await ProfibuisService.instance.triggerAgentExecution(
      organizationId: _ctx!['organization_id']!,
      workspaceId: _ctx!['workspace_id']!,
      agentId: 'LeadQualifierSwarm',
      summary: '$_followUpChannel follow-up logged for ${_selectedLead!.name}',
    );
    _followUpCtrl.clear();
    await _load();
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('$_followUpChannel follow-up saved to timeline.')),
      );
    }
  }

  Future<void> _showAddLeadDialog() async {
    if (_ctx == null) return;
    final nameCtrl = TextEditingController();
    final companyCtrl = TextEditingController();
    final phoneCtrl = TextEditingController();
    final emailCtrl = TextEditingController();
    final valCtrl = TextEditingController(text: '150000');

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Add New Lead (Smart Defaults)'),
        content: SizedBox(
          width: 400,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'Contact Name *')),
              const SizedBox(height: 10),
              TextField(controller: companyCtrl, decoration: const InputDecoration(labelText: 'Company')),
              const SizedBox(height: 10),
              TextField(controller: phoneCtrl, decoration: const InputDecoration(labelText: 'Phone')),
              const SizedBox(height: 10),
              TextField(controller: emailCtrl, decoration: const InputDecoration(labelText: 'Email')),
              const SizedBox(height: 10),
              TextField(controller: valCtrl, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Estimated Value')),
            ],
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Save Lead')),
        ],
      ),
    );

    if (ok == true && nameCtrl.text.trim().isNotEmpty) {
      await ProfibuisService.instance.createLead(
        organizationId: _ctx!['organization_id']!,
        workspaceId: _ctx!['workspace_id']!,
        name: nameCtrl.text,
        phone: phoneCtrl.text,
        email: emailCtrl.text,
        company: companyCtrl.text,
        estimatedValue: double.tryParse(valCtrl.text) ?? 0,
      );
      await _load();
    }
  }

  @override
  Widget build(BuildContext context) {
    final filtered = _leads.where((l) {
      final q = _search.toLowerCase();
      return l.name.toLowerCase().contains(q) || l.company.toLowerCase().contains(q);
    }).toList();

    return WorkspaceShell(
      title: 'Leads, Kanban & Follow-Ups',
      currentPath: '/leads',
      child: _loading
          ? const Center(child: CircularProgressIndicator())
          : Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Wrap(
                  spacing: 12,
                  runSpacing: 12,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  children: [
                    SizedBox(
                      width: 320,
                      child: TextField(
                        decoration: const InputDecoration(
                          prefixIcon: Icon(Icons.search_rounded),
                          hintText: 'Search leads or companies...',
                          isDense: true,
                        ),
                        onChanged: (v) => setState(() => _search = v),
                      ),
                    ),
                    SegmentedButton<bool>(
                      segments: const [
                        ButtonSegment(value: true, icon: Icon(Icons.view_kanban_rounded, size: 16), label: Text('Kanban')),
                        ButtonSegment(value: false, icon: Icon(Icons.view_list_rounded, size: 16), label: Text('List')),
                      ],
                      selected: {_kanbanView},
                      onSelectionChanged: (v) => setState(() => _kanbanView = v.first),
                    ),
                    FilledButton.icon(
                      onPressed: _ctx == null ? null : _showAddLeadDialog,
                      icon: const Icon(Icons.add_rounded, size: 18),
                      label: const Text('Add Lead'),
                    ),
                  ],
                ),
                const SizedBox(height: 18),
                if (filtered.isEmpty)
                  _buildSmartEmptyState()
                else if (_selectedLead != null)
                  _buildSplitScreenRecord(_selectedLead!)
                else if (_kanbanView)
                  _buildKanbanBoard(filtered)
                else
                  _buildListView(filtered),
              ],
            ),
    );
  }

  Widget _buildSmartEmptyState() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(28),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Icon(Icons.auto_awesome_rounded, color: ProfibuisColors.cyan, size: 32),
            const SizedBox(height: 10),
            const Text('Your Pipeline Is Ready', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
            const SizedBox(height: 6),
            const Text('Add your first lead to unlock the Kanban board, clean timeline cards, and split-screen Email/Call follow-ups.'),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: _ctx == null ? null : _showAddLeadDialog,
              icon: const Icon(Icons.add_rounded),
              label: const Text('Create First Lead'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildKanbanBoard(List<LeadRecord> leads) {
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: _stages.map((stage) {
          final items = leads.where((l) => l.stage == stage).toList();
          return Container(
            width: 280,
            margin: const EdgeInsets.only(right: 14),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.white.withValues(alpha: 0.03),
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: Colors.white.withValues(alpha: 0.09)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Text(stage, style: const TextStyle(fontWeight: FontWeight.w800, color: ProfibuisColors.cyan, fontSize: 13.5)),
                    Chip(label: Text('${items.length}'), visualDensity: VisualDensity.compact),
                  ],
                ),
                const SizedBox(height: 10),
                if (items.isEmpty)
                  const Padding(
                    padding: EdgeInsets.symmetric(vertical: 20),
                    child: Text('No deals in this stage', style: TextStyle(fontSize: 12)),
                  )
                else
                  ...items.map((l) => Card(
                        margin: const EdgeInsets.only(bottom: 10),
                        child: InkWell(
                          borderRadius: BorderRadius.circular(14),
                          onTap: () => setState(() => _selectedLead = l),
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(l.name, style: const TextStyle(fontWeight: FontWeight.w800)),
                                if (l.company.isNotEmpty)
                                  Text(l.company, style: const TextStyle(fontSize: 12)),
                                const SizedBox(height: 8),
                                Row(
                                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                  children: [
                                    Text('${l.currency} ${l.estimatedValue.toStringAsFixed(0)}', style: const TextStyle(color: ProfibuisColors.cyan, fontWeight: FontWeight.w700, fontSize: 12.5)),
                                    TextButton(
                                      onPressed: () => _advanceStage(l),
                                      style: TextButton.styleFrom(padding: EdgeInsets.zero, minimumSize: const Size(50, 28)),
                                      child: const Text('Advance →', style: TextStyle(fontSize: 11.5)),
                                    ),
                                  ],
                                ),
                              ],
                            ),
                          ),
                        ),
                      )),
              ],
            ),
          );
        }).toList(),
      ),
    );
  }

  Widget _buildListView(List<LeadRecord> leads) {
    return Column(
      children: leads.map((l) => Card(
            margin: const EdgeInsets.only(bottom: 10),
            child: ListTile(
              onTap: () => setState(() => _selectedLead = l),
              title: Text('${l.name} • ${l.company}', style: const TextStyle(fontWeight: FontWeight.w700)),
              subtitle: Text('${l.stage} • BANT ${l.bantScore}/100'),
              trailing: Text('${l.currency} ${l.estimatedValue.toStringAsFixed(0)}', style: const TextStyle(fontWeight: FontWeight.w700, color: ProfibuisColors.cyan)),
            ),
          )).toList(),
    );
  }

  Widget _buildSplitScreenRecord(LeadRecord lead) {
    final timelineLines = lead.notes.split('\n').where((s) => s.trim().isNotEmpty).toList();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        TextButton.icon(
          onPressed: () => setState(() => _selectedLead = null),
          icon: const Icon(Icons.arrow_back_rounded, size: 17),
          label: const Text('Back to Pipeline'),
        ),
        const SizedBox(height: 8),
        LayoutBuilder(
          builder: (context, c) {
            final wide = c.maxWidth >= 820;
            final left = Card(
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Expanded(child: Text(lead.name, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800))),
                        Chip(label: Text(lead.stage)),
                      ],
                    ),
                    const SizedBox(height: 4),
                    Text('${lead.company} • ${lead.email} • ${lead.phone}', style: const TextStyle(fontSize: 13)),
                    const SizedBox(height: 12),
                    LinearProgressIndicator(value: (lead.bantScore / 100).clamp(0.0, 1.0)),
                    const SizedBox(height: 6),
                    Text('BANT Score: ${lead.bantScore}/100 • Value: ${lead.currency} ${lead.estimatedValue.toStringAsFixed(0)}', style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600)),
                    const Divider(height: 28),
                    const Text('Activity Timeline', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
                    const SizedBox(height: 10),
                    if (timelineLines.isEmpty)
                      const Text('No follow-ups logged yet. Use the rapid composer on the right.', style: TextStyle(fontSize: 12.5))
                    else
                      ...timelineLines.map((line) => Card(
                            margin: const EdgeInsets.only(bottom: 8),
                            child: ListTile(
                              dense: true,
                              leading: const Icon(Icons.timeline_rounded, color: ProfibuisColors.cyan, size: 18),
                              title: Text(line, style: const TextStyle(fontSize: 13)),
                            ),
                          )),
                  ],
                ),
              ),
            );

            final right = Card(
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Rapid Follow-Up Composer', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
                    const SizedBox(height: 12),
                    SegmentedButton<String>(
                      segments: const [
                        ButtonSegment(value: 'Email', icon: Icon(Icons.email_rounded, size: 16), label: Text('Email')),
                        ButtonSegment(value: 'Call', icon: Icon(Icons.call_rounded, size: 16), label: Text('Call')),
                        ButtonSegment(value: 'WhatsApp', icon: Icon(Icons.chat_rounded, size: 16), label: Text('WhatsApp')),
                      ],
                      selected: {_followUpChannel},
                      onSelectionChanged: (v) => setState(() => _followUpChannel = v.first),
                    ),
                    const SizedBox(height: 14),
                    TextField(
                      controller: _followUpCtrl,
                      maxLines: 4,
                      decoration: InputDecoration(
                        labelText: 'Log $_followUpChannel note or message',
                        hintText: 'e.g. Sent proposal summary and scheduled follow-up call for Thursday 11 AM.',
                      ),
                    ),
                    const SizedBox(height: 12),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        ActionChip(
                          label: const Text('Template: Book Demo'),
                          onPressed: () => _followUpCtrl.text = 'Shared 15-min calendar slot for live Profibuis walkthrough.',
                        ),
                        ActionChip(
                          label: const Text('Template: Send Quote'),
                          onPressed: () => _followUpCtrl.text = 'Prepared GST/VAT quote (pending human approval before dispatch).',
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    Row(
                      children: [
                        FilledButton.icon(
                          onPressed: _sendFollowUp,
                          icon: const Icon(Icons.send_rounded, size: 17),
                          label: const Text('Log Follow-Up'),
                        ),
                        const SizedBox(width: 10),
                        OutlinedButton(
                          onPressed: () => _advanceStage(lead),
                          child: const Text('Advance Stage →'),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            );

            if (wide) {
              return Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(child: left),
                  const SizedBox(width: 16),
                  Expanded(child: right),
                ],
              );
            }
            return Column(children: [left, const SizedBox(height: 16), right]);
          },
        ),
      ],
    );
  }
}
