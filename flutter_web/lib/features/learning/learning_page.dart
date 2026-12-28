import 'package:flutter/material.dart';
import '../../core/theme/profibuis_theme.dart';
import '../../shared/widgets/workspace_shell.dart';

class LearningPage extends StatelessWidget {
  const LearningPage({super.key});

  static const _guides = [
    (
      '1. How 60s Sector Morph Works',
      'Enter any business domain in Onboarding or the Homepage Blueprint Creator. Profibuis Morph™ maps your pipeline stages, custom fields, and BANT rules automatically.',
      Icons.bolt_rounded,
      ProfibuisColors.violet,
    ),
    (
      '2. Human-in-the-Loop Billing Safety',
      'Profibuis Ledger™ never sends an invoice or broadcast without human approval. Every proposal starts in PENDING_APPROVAL until an admin clicks Approve.',
      Icons.verified_user_rounded,
      ProfibuisColors.amber,
    ),
    (
      '3. Row Level Security & Anti-Poaching',
      'Every lead, opportunity, and execution record is isolated by organization_id in Supabase PostgreSQL. No client can ever query another organization’s data.',
      Icons.security_rounded,
      ProfibuisColors.emerald,
    ),
  ];

  @override
  Widget build(BuildContext context) {
    return WorkspaceShell(
      title: 'Learning Centre',
      currentPath: '/learning',
      child: Column(
        children: _guides.map((g) {
          return Card(
            margin: const EdgeInsets.only(bottom: 14),
            child: ListTile(
              contentPadding: const EdgeInsets.all(18),
              leading: CircleAvatar(
                backgroundColor: g.$4.withValues(alpha: 0.2),
                child: Icon(g.$3, color: g.$4),
              ),
              title: Text(g.$1, style: const TextStyle(fontWeight: FontWeight.w800)),
              subtitle: Padding(
                padding: const EdgeInsets.only(top: 6),
                child: Text(g.$2),
              ),
            ),
          );
        }).toList(),
      ),
    );
  }
}
