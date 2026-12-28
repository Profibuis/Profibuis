import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';

class TeriCopilotWidget extends StatefulWidget {
  const TeriCopilotWidget({super.key});

  @override
  State<TeriCopilotWidget> createState() => _TeriCopilotWidgetState();
}

class _TeriCopilotWidgetState extends State<TeriCopilotWidget> {
  bool _open = false;
  final _inputCtrl = TextEditingController();
  final List<({bool isUser, String text})> _messages = [
    (
      isUser: false,
      text:
          'Hi! I am Teri™, your Profibuis AI guide. Ask me about our 12 AI characters, 60s Blueprint Creator, flat pricing, or security.',
    ),
  ];

  static const _quickPrompts = [
    'How does flat pricing work?',
    'What is 60s Sector Morph?',
    'How does Human Approval protect invoices?',
  ];

  Future<void> _send(String text) async {
    final q = text.trim();
    if (q.isEmpty) return;
    _inputCtrl.clear();
    setState(() {
      _messages.add((isUser: true, text: q));
    });

    final lower = q.toLowerCase();
    String reply;
    if (lower.contains('pric') || lower.contains('cost') || lower.contains('tier')) {
      reply =
          'Profibuis uses flat workspace pricing (no per-seat tax): Pilot Trial ₹999 (100% credited on upgrade), Starter ₹2,500, Growth ₹3,500, Scale Pro ₹6,500, and Ultra Pro ₹19,500 for Unlimited Users.';
    } else if (lower.contains('morph') || lower.contains('domain') || lower.contains('blueprint')) {
      reply =
          'Sector Morph™ adapts your pipeline stages, custom CRM fields, BANT rules, and AI concierge to any industry in under 60 seconds. Try it right on the Homepage Blueprint Creator!';
    } else if (lower.contains('approv') || lower.contains('invoice') || lower.contains('hitl')) {
      reply =
          'Every invoice and broadcast follows a strict Human-in-the-Loop gate: PENDING_APPROVAL → APPROVED → SENT. Nothing is dispatched without human sign-off.';
    } else if (lower.contains('secur') || lower.contains('rls') || lower.contains('data')) {
      reply =
          'Profibuis enforces PostgreSQL Row Level Security (RLS) by organization_id, deny-by-default APIs, and anti-poaching PII masking.';
    } else {
      try {
        final bp = await ProfibuisService.instance.previewBlueprint(q);
        reply =
            'I morphed a live blueprint for "${bp.sectorLabel}" with ${bp.stages.length} stages (${bp.stages.take(3).join(" → ")}...). Open 60s Onboarding to apply it!';
      } catch (_) {
        reply =
            'Profibuis unifies 16 modules and 12 specialized AI agents on Flutter Web + Supabase. You can test the Blueprint Creator, Watch the 30s Intro, or Sign up to open your live workspace.';
      }
    }

    if (mounted) {
      setState(() {
        _messages.add((isUser: false, text: reply));
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Positioned(
      right: 20,
      bottom: 20,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.end,
        mainAxisSize: MainAxisSize.min,
        children: [
          if (_open)
            Container(
              width: 340,
              height: 430,
              margin: const EdgeInsets.only(bottom: 12),
              decoration: BoxDecoration(
                color: ProfibuisColors.graphite,
                borderRadius: BorderRadius.circular(20),
                border: Border.all(color: ProfibuisColors.cyan.withValues(alpha: 0.4)),
                boxShadow: const [
                  BoxShadow(color: Color(0x88000000), blurRadius: 28, offset: Offset(0, 14)),
                ],
              ),
              child: Column(
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    decoration: const BoxDecoration(
                      gradient: ProfibuisColors.brandGradient,
                      borderRadius: BorderRadius.vertical(top: Radius.circular(19)),
                    ),
                    child: Row(
                      children: [
                        const CircleAvatar(
                          radius: 15,
                          backgroundColor: Colors.white24,
                          child: Icon(Icons.auto_awesome, color: Colors.white, size: 17),
                        ),
                        const SizedBox(width: 10),
                        const Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text('Teri™ AI Assistant', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w800, fontSize: 14)),
                              Text('Online • Zero-Hallucination Guide', style: TextStyle(color: Colors.white70, fontSize: 11)),
                            ],
                          ),
                        ),
                        IconButton(
                          onPressed: () => setState(() => _open = false),
                          icon: const Icon(Icons.close_rounded, color: Colors.white, size: 18),
                          padding: EdgeInsets.zero,
                          constraints: const BoxConstraints(),
                        ),
                      ],
                    ),
                  ),
                  Expanded(
                    child: ListView.builder(
                      padding: const EdgeInsets.all(12),
                      itemCount: _messages.length,
                      itemBuilder: (context, i) {
                        final m = _messages[i];
                        return Align(
                          alignment: m.isUser ? Alignment.centerRight : Alignment.centerLeft,
                          child: Container(
                            margin: const EdgeInsets.only(bottom: 8),
                            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
                            constraints: const BoxConstraints(maxWidth: 265),
                            decoration: BoxDecoration(
                              color: m.isUser
                                  ? ProfibuisColors.violet
                                  : Colors.white.withValues(alpha: 0.08),
                              borderRadius: BorderRadius.circular(14),
                            ),
                            child: Text(
                              m.text,
                              style: const TextStyle(color: Colors.white, fontSize: 12.5, height: 1.4),
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                  SizedBox(
                    height: 34,
                    child: ListView.separated(
                      scrollDirection: Axis.horizontal,
                      padding: const EdgeInsets.symmetric(horizontal: 12),
                      itemBuilder: (_, i) => ActionChip(
                        label: Text(_quickPrompts[i], style: const TextStyle(fontSize: 11)),
                        visualDensity: VisualDensity.compact,
                        onPressed: () => _send(_quickPrompts[i]),
                      ),
                      separatorBuilder: (_, __) => const SizedBox(width: 6),
                      itemCount: _quickPrompts.length,
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.all(10),
                    child: Row(
                      children: [
                        Expanded(
                          child: TextField(
                            controller: _inputCtrl,
                            style: const TextStyle(color: Colors.white, fontSize: 13),
                            decoration: const InputDecoration(
                              hintText: 'Ask Teri™ or type a domain...',
                              isDense: true,
                              contentPadding: EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                            ),
                            onSubmitted: _send,
                          ),
                        ),
                        const SizedBox(width: 8),
                        IconButton.filled(
                          onPressed: () => _send(_inputCtrl.text),
                          icon: const Icon(Icons.send_rounded, size: 17),
                        ),
                      ],
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: TextButton(
                      onPressed: () {
                        setState(() => _open = false);
                        context.go('/onboarding');
                      },
                      child: const Text('Launch 60s Guided Onboarding →', style: TextStyle(fontSize: 12)),
                    ),
                  ),
                ],
              ),
            ),
          FloatingActionButton.extended(
            onPressed: () => setState(() => _open = !_open),
            backgroundColor: ProfibuisColors.violet,
            foregroundColor: Colors.white,
            icon: Icon(_open ? Icons.close_rounded : Icons.auto_awesome_rounded),
            label: Text(_open ? 'Close Teri™' : 'Ask Teri™ AI'),
          ),
        ],
      ),
    );
  }
}
