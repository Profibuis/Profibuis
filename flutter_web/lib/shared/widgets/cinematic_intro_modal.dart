import 'dart:async';
import 'package:flutter/material.dart';
import '../../core/theme/profibuis_theme.dart';

class CinematicIntroModal extends StatefulWidget {
  const CinematicIntroModal({super.key});

  @override
  State<CinematicIntroModal> createState() => _CinematicIntroModalState();
}

class _CinematicIntroModalState extends State<CinematicIntroModal> {
  int _scene = 0;
  Timer? _timer;

  static const _scenes = [
    (
      title: 'I. THE INTELLIGENCE AWAKENS',
      subtitle: 'Beyond static spreadsheets and fragmented tools.',
      detail: 'Profibuis connects neural reasoning with zero-trust enterprise data.',
      color: ProfibuisColors.violet,
    ),
    (
      title: 'II. 12 AUTONOMOUS AI CHARACTERS',
      subtitle: 'Morph • Concierge • Scout • Command • Aegis • Analyst',
      detail: 'Each specialist executes verified actions with full auditability.',
      color: ProfibuisColors.electricBlue,
    ),
    (
      title: 'III. 360° WORKFLOW ORCHESTRATION',
      subtitle: 'Discover → Qualify → Propose → Human Approval → Retain',
      detail: 'Invoices and broadcasts wait for human approval before dispatch.',
      color: ProfibuisColors.cyan,
    ),
    (
      title: 'IV. PROFIBUIS',
      subtitle: 'The AI CRM That Moves Your Business Forward.',
      detail: 'Powered by Flutter Web & Supabase PostgreSQL + Realtime.',
      color: ProfibuisColors.emerald,
    ),
  ];

  @override
  void initState() {
    super.initState();
    _timer = Timer.periodic(const Duration(seconds: 7), (t) {
      if (!mounted) return;
      if (_scene < _scenes.length - 1) {
        setState(() => _scene++);
      } else {
        t.cancel();
      }
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final s = _scenes[_scene];
    return Dialog(
      backgroundColor: ProfibuisColors.obsidian,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(20),
        side: const BorderSide(color: ProfibuisColors.borderDark),
      ),
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 680, maxHeight: 440),
        child: Padding(
          padding: const EdgeInsets.all(28),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'THE INTELLIGENCE AWAKENS • ${_scene + 1}/${_scenes.length}',
                    style: const TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                      color: ProfibuisColors.cyan,
                      letterSpacing: 1.1,
                    ),
                  ),
                  TextButton(
                    onPressed: () => Navigator.of(context).pop(),
                    child: const Text('Skip Intro'),
                  ),
                ],
              ),
              AnimatedSwitcher(
                duration: const Duration(milliseconds: 550),
                child: Column(
                  key: ValueKey(_scene),
                  children: [
                    Container(
                      width: 84,
                      height: 84,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        gradient: RadialGradient(
                          colors: [s.color, s.color.withValues(alpha: 0.1)],
                        ),
                        border: Border.all(color: s.color, width: 2),
                      ),
                      child: const Icon(Icons.auto_awesome, color: Colors.white, size: 34),
                    ),
                    const SizedBox(height: 22),
                    Text(
                      s.title,
                      textAlign: TextAlign.center,
                      style: const TextStyle(
                        fontSize: 22,
                        fontWeight: FontWeight.w800,
                        color: ProfibuisColors.textLight,
                      ),
                    ),
                    const SizedBox(height: 10),
                    Text(
                      s.subtitle,
                      textAlign: TextAlign.center,
                      style: const TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.w600,
                        color: ProfibuisColors.cyan,
                      ),
                    ),
                    const SizedBox(height: 10),
                    Text(
                      s.detail,
                      textAlign: TextAlign.center,
                      style: const TextStyle(
                        fontSize: 14,
                        color: ProfibuisColors.mutedLight,
                      ),
                    ),
                  ],
                ),
              ),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Row(
                    children: List.generate(_scenes.length, (i) {
                      return Container(
                        width: i == _scene ? 24 : 8,
                        height: 8,
                        margin: const EdgeInsets.only(right: 6),
                        decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(99),
                          color: i == _scene
                              ? ProfibuisColors.cyan
                              : ProfibuisColors.borderDark,
                        ),
                      );
                    }),
                  ),
                  FilledButton(
                    onPressed: () {
                      if (_scene < _scenes.length - 1) {
                        setState(() => _scene++);
                      } else {
                        Navigator.of(context).pop();
                      }
                    },
                    child: Text(_scene < _scenes.length - 1 ? 'Next Scene' : 'Enter Profibuis'),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
