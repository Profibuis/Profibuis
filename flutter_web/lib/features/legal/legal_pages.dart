import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../core/theme/profibuis_theme.dart';

class LegalTrustPage extends StatelessWidget {
  final String docType;
  const LegalTrustPage({super.key, required this.docType});

  @override
  Widget build(BuildContext context) {
    final content = switch (docType) {
      'privacy' => (
          title: 'Privacy Policy (DPDP & GDPR Ready)',
          updated: 'Effective December 2026',
          sections: [
            ('1. Data We Collect', 'Profibuis collects only the account, workspace, and lead/opportunity information you explicitly submit or authorize.'),
            ('2. Consent & Purpose Limitation', 'Public pilot and demo forms require explicit consent before submission. Data is used strictly to deliver your workspace and onboarding.'),
            ('3. Organization Isolation', 'Every tenant workspace in Supabase PostgreSQL is protected by Row Level Security (RLS) scoped to organization_id.'),
            ('4. Deletion & Export Rights', 'Workspace admins may request full data export or account deletion at any time via Settings or support.'),
          ],
        ),
      'terms' => (
          title: 'Terms of Service',
          updated: 'Effective December 2026',
          sections: [
            ('1. Service Scope', 'Profibuis provides an autonomous AI business operating system and CRM platform under flat workspace tiers.'),
            ('2. Human-in-the-Loop Billing', 'Invoices and outbound broadcasts require explicit human approval (PENDING_APPROVAL → APPROVED → SENT).'),
            ('3. Acceptable Use', 'Users must comply with anti-spam, DPDP, TRAI DND, and GDPR regulations and respect opt-out signals.'),
          ],
        ),
      'cookies' => (
          title: 'Cookie Policy',
          updated: 'Effective December 2026',
          sections: [
            ('1. Essential Session Storage', 'Profibuis uses essential authentication tokens and theme preferences required for sign-in and security.'),
            ('2. Zero Unauthorized Tracking', 'No third-party advertising trackers are loaded without explicit user consent.'),
          ],
        ),
      'refunds' => (
          title: 'Refund & Pilot Credit Policy',
          updated: 'Effective December 2026',
          sections: [
            ('1. 14-Day Live Pilot Credit', '100% of your Tier 0 Live Pilot Trial fee is credited toward any monthly subscription plan upon upgrade.'),
            ('2. Billing Transparency', 'Flat workspace tiers have zero hidden per-seat or contact-tier surcharges.'),
          ],
        ),
      _ => (
          title: 'Security & Zero-Trust Architecture',
          updated: 'Verified Architecture',
          sections: [
            ('1. Deny-by-Default Authorization', 'All protected API endpoints and PostgreSQL tables deny anonymous access by default and enforce server-side role & organization checks.'),
            ('2. Row Level Security (RLS)', 'Every tenant table in Supabase enforces organization_id membership checks via private security-definer helpers.'),
            ('3. Anti-Poaching & Auditability', 'Junior rep views mask sensitive phone/email PII, and admin/agent actions are recorded in immutable audit logs.'),
          ],
        ),
    };

    return Scaffold(
      appBar: AppBar(
        title: Text(content.title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 17)),
        leading: IconButton(
          onPressed: () => context.go('/'),
          icon: const Icon(Icons.arrow_back_rounded),
        ),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 820),
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: Card(
              child: Padding(
                padding: const EdgeInsets.all(28),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(content.updated, style: const TextStyle(color: ProfibuisColors.cyan, fontWeight: FontWeight.w700, fontSize: 12.5)),
                    const SizedBox(height: 6),
                    Text(content.title, style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w800)),
                    const Divider(height: 28),
                    ...content.sections.map((s) => Padding(
                          padding: const EdgeInsets.only(bottom: 18),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(s.$1, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16)),
                              const SizedBox(height: 6),
                              Text(s.$2, style: const TextStyle(height: 1.55)),
                            ],
                          ),
                        )),
                    const SizedBox(height: 8),
                    FilledButton(onPressed: () => context.go('/'), child: const Text('Back to Home')),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
