import 'package:flutter/material.dart';
import '../../core/models/profibuis_models.dart';
import '../../core/services/profibuis_service.dart';
import '../../shared/widgets/agent_character_avatar.dart';
import '../../shared/widgets/workspace_shell.dart';

class AgentsPage extends StatefulWidget {
  const AgentsPage({super.key});

  @override
  State<AgentsPage> createState() => _AgentsPageState();
}

class _AgentsPageState extends State<AgentsPage> {
  List<AgentProfile> _agents = [];
  Map<String, String>? _ctx;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final agents = await ProfibuisService.instance.fetchAgents();
      final ctx = await ProfibuisService.instance.getActiveContext();
      if (mounted) {
        setState(() {
          _agents = agents;
          _ctx = ctx;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _runAgent(AgentProfile agent) async {
    if (_ctx == null) return;
    try {
      await ProfibuisService.instance.triggerAgentExecution(
        organizationId: _ctx!['organization_id']!,
        workspaceId: _ctx!['workspace_id']!,
        agentId: agent.id,
        summary: 'Verified workspace check executed by ${agent.displayName}',
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('${agent.displayName} execution logged to Supabase.')),
      );
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Could not execute ${agent.displayName}: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return WorkspaceShell(
      title: '12 AI Agent Characters',
      currentPath: '/agents',
      child: _loading
          ? const Center(child: CircularProgressIndicator())
          : Wrap(
              spacing: 14,
              runSpacing: 14,
              children: _agents.map((a) {
                return SizedBox(
                  width: 340,
                  child: Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              AgentCharacterAvatar(agent: a, size: 52),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(a.displayName, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
                                    Text(a.roleTitle, style: TextStyle(fontSize: 12, color: a.accentColor, fontWeight: FontWeight.w600)),
                                  ],
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 12),
                          Text(a.description, style: const TextStyle(fontSize: 13)),
                          const SizedBox(height: 12),
                          Align(
                            alignment: Alignment.centerRight,
                            child: FilledButton.tonal(
                              onPressed: _ctx == null ? null : () => _runAgent(a),
                              child: const Text('Execute Verified Run'),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                );
              }).toList(),
            ),
    );
  }
}
