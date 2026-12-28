import 'package:flutter/material.dart';
import '../../core/models/profibuis_models.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';
import '../../shared/widgets/workspace_shell.dart';

class OnboardingPage extends StatefulWidget {
  const OnboardingPage({super.key});

  @override
  State<OnboardingPage> createState() => _OnboardingPageState();
}

class _OnboardingPageState extends State<OnboardingPage> {
  final _bizCtrl = TextEditingController(text: 'Dental & Healthcare Clinic');
  BlueprintResult? _result;
  bool _busy = false;

  Future<void> _morph() async {
    setState(() => _busy = true);
    try {
      final res = await ProfibuisService.instance.previewBlueprint(_bizCtrl.text);
      if (mounted) setState(() => _result = res);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return WorkspaceShell(
      title: '60s Guided Onboarding',
      currentPath: '/onboarding',
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Sector Morph™ Blueprint Wizard', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
              const SizedBox(height: 8),
              const Text('Describe your business and Profibuis configures stages, custom fields, and concierge scripts.'),
              const SizedBox(height: 16),
              Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _bizCtrl,
                      decoration: const InputDecoration(labelText: 'Business Industry / Niche'),
                    ),
                  ),
                  const SizedBox(width: 12),
                  FilledButton(
                    onPressed: _busy ? null : _morph,
                    child: Text(_busy ? 'Morphing...' : 'Generate Blueprint'),
                  ),
                ],
              ),
              if (_result != null) ...[
                const SizedBox(height: 20),
                Text('Blueprint: ${_result!.sectorLabel}', style: const TextStyle(fontWeight: FontWeight.w700, color: ProfibuisColors.cyan)),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: _result!.stages.map((s) => Chip(label: Text(s))).toList(),
                ),
                const SizedBox(height: 12),
                Text('Fields: ${_result!.fields.join(", ")}'),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
