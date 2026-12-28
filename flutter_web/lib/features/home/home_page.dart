import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../core/models/profibuis_models.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';
import '../../shared/widgets/agent_character_avatar.dart';
import '../../shared/widgets/cinematic_intro_modal.dart';
import '../../shared/widgets/teri_copilot_widget.dart';

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  final _scrollCtrl = ScrollController();
  final _featuresKey = GlobalKey();
  final _blueprintKey = GlobalKey();
  final _agentsKey = GlobalKey();
  final _pricingKey = GlobalKey();
  final _faqKey = GlobalKey();
  final _pilotKey = GlobalKey();

  final _domainCtrl = TextEditingController(text: 'Automobile Dealership');
  final _nameCtrl = TextEditingController();
  final _companyCtrl = TextEditingController();
  final _roleCtrl = TextEditingController();
  final _noteCtrl = TextEditingController();

  bool _consent = false;
  bool _morphing = false;
  bool _submitting = false;
  String? _demoStatus;
  String _currency = 'INR';
  String _selectedTier = 'Tier 0 — Live Pilot Trial (14 Days)';
  int _selectedModuleIdx = 0;
  String _heroRole = 'Founder';

  List<AgentProfile> _agents = _canonicalFallbackAgents;
  BlueprintResult _blueprint = const BlueprintResult(
    sectorKey: 'dealership',
    sectorLabel: 'Automobile Dealership',
    stages: ['WhatsApp Inquiry', 'Test Drive Booked', 'Quote Sent', 'Finance Approval', 'Delivered'],
    fields: ['Vehicle Model', 'Variant & Fuel', 'Test Drive Slot', 'Trade-In Vehicle', 'City'],
    botName: 'Profibuis Concierge™',
    botGreeting: 'Welcome! Tell me which model you are exploring and I can book your VIP test drive.',
  );
  String _domainImgUrl = ProfibuisService.instance.customDomainImageUrl('Automobile Dealership');

  static const _canonicalFallbackAgents = [
    AgentProfile(id: 'SectorMorphAgent', name: 'SectorMorphAgent', displayName: 'Profibuis Morph™', roleTitle: '60s Sector Architect', description: 'Adapts pipeline stages, fields & scripts to any industry in 60s.', avatarKey: 'morph', isActive: true),
    AgentProfile(id: 'AutoMCPOrchestratorAgent', name: 'AutoMCPOrchestratorAgent', displayName: 'Profibuis Pulse™', roleTitle: 'Orchestration Strategist', description: 'Mounts least-privilege connectors for active business context.', avatarKey: 'pulse', isActive: true),
    AgentProfile(id: 'LeadQualifierSwarm', name: 'LeadQualifierSwarm', displayName: 'Profibuis Concierge™', roleTitle: '24/7 Omnichannel Qualifier', description: 'Qualifies inbound leads with BANT scoring & catalog receipts.', avatarKey: 'concierge', isActive: true),
    AgentProfile(id: 'PipelineAutopilotSwarm', name: 'PipelineAutopilotSwarm', displayName: 'Profibuis Command™', roleTitle: 'Deal & SLA Autopilot', description: 'Monitors stalled deals and enforces 2-hour Human Takeover.', avatarKey: 'command', isActive: true),
    AgentProfile(id: 'OpportunityEvidenceAgent', name: 'OpportunityEvidenceAgent', displayName: 'Profibuis Retain™', roleTitle: 'Evidence & Retention Lead', description: 'Tracks baseline-to-outcome receipts and Day-10 CSAT.', avatarKey: 'retain', isActive: true),
    AgentProfile(id: 'DigitalTwinAgent', name: 'DigitalTwinAgent', displayName: 'Profibuis Sandbox™', roleTitle: 'Digital Twin Simulator', description: 'Models margin leakage and isolated staging simulations.', avatarKey: 'sandbox', isActive: true),
    AgentProfile(id: 'AutonomousMarketingSwarm', name: 'AutonomousMarketingSwarm', displayName: 'Profibuis Studio™', roleTitle: 'Campaign & QR Designer', description: 'Generates brand-safe QR pamphlets (PDF & PNG).', avatarKey: 'studio', isActive: true),
    AgentProfile(id: 'QualifiedClientGrowthSwarm', name: 'QualifiedClientGrowthSwarm', displayName: 'Profibuis Scout™', roleTitle: 'B2B Prospect Researcher', description: 'Finds high-fit B2B prospects with ICP >= 85 scoring.', avatarKey: 'scout', isActive: true),
    AgentProfile(id: 'ClientOpsSwarm', name: 'ClientOpsSwarm', displayName: 'Profibuis Bridge™', roleTitle: 'Migration & Ops Specialist', description: 'Imports legacy CSVs in 2 minutes and powers Workflows.', avatarKey: 'bridge', isActive: true),
    AgentProfile(id: 'BillingAgent', name: 'BillingAgent', displayName: 'Profibuis Ledger™', roleTitle: 'Human-Approved Billing', description: '5-tier flat pricing, GST/VAT PDFs & approval-gated invoicing.', avatarKey: 'ledger', isActive: true),
    AgentProfile(id: 'SecurityShieldAgent', name: 'SecurityShieldAgent', displayName: 'Profibuis Aegis™', roleTitle: 'Zero-Trust Guardian', description: 'Anti-poaching PII masking, RLS & input firewalling.', avatarKey: 'aegis', isActive: true),
    AgentProfile(id: 'BusinessAnalystAgent', name: 'BusinessAnalystAgent', displayName: 'Profibuis Analyst™', roleTitle: 'Read-Only OLAP BI', description: 'Weighted revenue forecasts and boardroom PDF reports.', avatarKey: 'analyst', isActive: true),
  ];

  static const _quickDomains = [
    'Automobile Dealership',
    'Dental & Healthcare Clinic',
    'Real Estate & Luxury Villas',
    'B2B SaaS & IT Services',
    'Solar EPC & Clean Energy',
  ];

  static const _modules16 = [
    ('Command Centre', 'Single-pane daily priorities, SLA alerts, and live Supabase Realtime telemetry.'),
    ('AI Autopilot', 'Autonomous follow-ups, rotting-deal sweeps, and 2-hour Human Takeover.'),
    ('Lead Discovery', '4-stage B2B prospect finder with ICP scoring and verified observations.'),
    ('Lead Intelligence', 'Website X-Ray gap scanner and BANT qualification receipts.'),
    ('Leads & Contacts', 'Fast indexed search, anti-poaching PII masking, and 2-minute CSV bridge.'),
    ('Companies', 'Account hierarchy, multi-contact tracking, and linked deal history.'),
    ('Sales Pipeline', 'Sector-morphed stages with inline updates and rotting deal alerts.'),
    ('Opportunities', 'Opportunity Case lifecycle from baseline to verified revenue outcome.'),
    ('Conversations', 'Sub-2s omnichannel WhatsApp/Web concierge with catalog evidence receipts.'),
    ('Campaigns & QR', 'Instant QR pamphlet generator for print PDF and WhatsApp PNG.'),
    ('Workflow Studio', 'Visual automation graph with mandatory human approval checkpoints.'),
    ('12 AI Agents', 'Specialized characters coordinated with full PostgreSQL auditability.'),
    ('Tasks & Calendar', 'Automated follow-up tasks, booking links, and SLA reminders.'),
    ('Business Intelligence', 'Read-only SQL OLAP queries and weighted revenue forecasting.'),
    ('Analytics & Reports', 'Boardroom PDF exports and Tally, QuickBooks & Xero ledgers.'),
    ('Integrations & Settings', 'Supabase Auth, Storage, Realtime, and role-based access control.'),
  ];

  static const _featureCards = [
    ('AI-Powered Growth Engine', 'Find high-fit B2B prospects, qualify leads in seconds, and route opportunities automatically.', Icons.rocket_launch_rounded, ProfibuisColors.violet),
    ('Real-Time Analytics', 'Live Supabase Realtime streams, read-only SQL OLAP studio, and weighted pipeline forecasts.', Icons.bar_chart_rounded, ProfibuisColors.electricBlue),
    ('Enterprise RLS Security', 'PostgreSQL Row Level Security by organization_id, deny-by-default APIs, and PII masking.', Icons.shield_rounded, ProfibuisColors.emerald),
    ('360° AI Workflow', '12 unique AI characters collaborating with mandatory human approval before invoices are sent.', Icons.hub_rounded, ProfibuisColors.amber),
    ('16 Native Modules', 'CRM, Inbox, QR Campaigns, Workflow Studio, Billing, and BI unified on one platform.', Icons.layers_rounded, ProfibuisColors.magenta),
    ('Flat Tier Pricing', 'Predictable workspace plans with zero per-seat tax and 100% pilot credit on upgrade.', Icons.credit_card_rounded, ProfibuisColors.cyan),
  ];

  static const _pricingTiers = [
    {'code': 'Tier 0', 'name': 'Live Pilot Trial', 'INR': 999, 'USD': 19, 'EUR': 18, 'GBP': 15, 'AED': 70, 'users': 'Up to 5 users', 'badge': '100% Credited'},
    {'code': 'Tier 1', 'name': 'Basic Starter', 'INR': 2500, 'USD': 49, 'EUR': 45, 'GBP': 39, 'AED': 180, 'users': 'Up to 3 users', 'badge': 'Flat Monthly'},
    {'code': 'Tier 2', 'name': 'Growth', 'INR': 3500, 'USD': 79, 'EUR': 73, 'GBP': 62, 'AED': 290, 'users': 'Up to 8 users', 'badge': 'High-Velocity'},
    {'code': 'Tier 3', 'name': 'Scale Pro', 'INR': 6500, 'USD': 149, 'EUR': 137, 'GBP': 118, 'AED': 545, 'users': 'Up to 20 users', 'badge': 'Most Popular'},
    {'code': 'Tier 4', 'name': 'Ultra Pro', 'INR': 19500, 'USD': 349, 'EUR': 321, 'GBP': 276, 'AED': 1280, 'users': 'Unlimited users', 'badge': 'Enterprise'},
  ];

  static const _faqs = [
    ('How does flat workspace pricing work compared to per-seat CRMs?', 'Each Profibuis tier includes a generous team allowance (up to Unlimited Users on Ultra Pro) with all 16 modules included—no surprise per-seat tax.'),
    ('How fast can we adapt Profibuis to our industry?', 'Sector Morph™ configures your pipeline stages, custom fields, BANT rules, and domain visuals in under 60 seconds.'),
    ('Are invoices or broadcasts sent automatically without review?', 'No. Profibuis enforces a Human-in-the-Loop approval gate (PENDING_APPROVAL → APPROVED → SENT) before any invoice is dispatched.'),
    ('How is customer data isolated in Supabase?', 'Every table in PostgreSQL enforces Row Level Security (RLS) scoped to organization_id, so one organization can never access another organization’s data.'),
  ];

  @override
  void initState() {
    super.initState();
    _loadAgents();
  }

  void _scrollTo(GlobalKey key) {
    final ctx = key.currentContext;
    if (ctx != null) {
      Scrollable.ensureVisible(ctx, duration: const Duration(milliseconds: 500), curve: Curves.easeOutCubic);
    }
  }

  Future<void> _loadAgents() async {
    try {
      final list = await ProfibuisService.instance.fetchAgents();
      if (mounted && list.isNotEmpty) {
        setState(() => _agents = list);
      }
    } catch (_) {}
  }

  Future<void> _runBlueprint(String domain) async {
    final target = domain.trim().isEmpty ? 'Modern Business' : domain.trim();
    setState(() {
      _morphing = true;
      _domainCtrl.text = target;
      _domainImgUrl = '${ProfibuisService.instance.customDomainImageUrl(target)}&t=${DateTime.now().millisecondsSinceEpoch}';
    });
    try {
      final res = await ProfibuisService.instance.previewBlueprint(target);
      if (mounted) setState(() => _blueprint = res);
    } catch (_) {
    } finally {
      if (mounted) setState(() => _morphing = false);
    }
  }

  Future<void> _submitPilot() async {
    if (!_consent) {
      setState(() => _demoStatus = 'Please check consent before submitting.');
      return;
    }
    if (_nameCtrl.text.trim().isEmpty || _companyCtrl.text.trim().isEmpty) {
      setState(() => _demoStatus = 'Please enter your name and company.');
      return;
    }
    setState(() {
      _submitting = true;
      _demoStatus = null;
    });
    try {
      await ProfibuisService.instance.submitDemoLead(
        name: _nameCtrl.text,
        company: _companyCtrl.text,
        role: _roleCtrl.text.isEmpty ? 'Founder' : _roleCtrl.text,
        packageChoice: _selectedTier,
        workflowNote: _noteCtrl.text,
      );
      if (mounted) {
        setState(() {
          _demoStatus = 'Pilot request saved to Supabase! Sign up or sign in to open your workspace.';
          _nameCtrl.clear();
          _companyCtrl.clear();
          _roleCtrl.clear();
          _noteCtrl.clear();
        });
      }
    } catch (e) {
      if (mounted) setState(() => _demoStatus = 'Could not submit: $e');
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  String _currSymbol(String c) {
    switch (c) {
      case 'INR': return '₹';
      case 'USD': return '\$';
      case 'EUR': return '€';
      case 'GBP': return '£';
      case 'AED': return 'AED ';
      default: return '\$';
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final width = MediaQuery.of(context).size.width;
    final isDesktop = width >= 960;

    return Scaffold(
      body: Stack(
        children: [
          Container(
            decoration: BoxDecoration(
              gradient: isDark
                  ? const RadialGradient(
                      center: Alignment(-0.6, -0.8),
                      radius: 1.5,
                      colors: [Color(0x406D28D9), ProfibuisColors.obsidian],
                    )
                  : null,
            ),
            child: SingleChildScrollView(
              controller: _scrollCtrl,
              child: Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 1180),
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(20, 18, 20, 90),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        _buildNavbar(context, isDesktop),
                        const SizedBox(height: 44),
                        _buildHero(context, isDesktop),
                        const SizedBox(height: 56),
                        KeyedSubtree(key: _featuresKey, child: _buildFeatureBento(context)),
                        const SizedBox(height: 56),
                        KeyedSubtree(key: _blueprintKey, child: _buildBlueprintCreator(context)),
                        const SizedBox(height: 56),
                        KeyedSubtree(key: _agentsKey, child: _buildAgentsUniverse(context)),
                        const SizedBox(height: 56),
                        _buildModuleTour(context),
                        const SizedBox(height: 56),
                        KeyedSubtree(key: _pricingKey, child: _buildPricing(context)),
                        const SizedBox(height: 56),
                        KeyedSubtree(key: _faqKey, child: _buildFaq(context)),
                        const SizedBox(height: 56),
                        KeyedSubtree(key: _pilotKey, child: _buildPilotForm(context)),
                        const SizedBox(height: 36),
                        _buildTrustAndFooter(context, isDark),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          ),
          const TeriCopilotWidget(),
        ],
      ),
    );
  }

  Widget _buildNavbar(BuildContext context, bool isDesktop) {
    final user = ProfibuisService.instance.currentUser;
    final isMobile = MediaQuery.of(context).size.width < 520;
    return Container(
      padding: EdgeInsets.symmetric(horizontal: isMobile ? 12 : 18, vertical: 10),
      decoration: BoxDecoration(
        color: Theme.of(context).cardTheme.color,
        borderRadius: BorderRadius.circular(999),
        border: Border.all(
          color: Theme.of(context).brightness == Brightness.dark
              ? ProfibuisColors.borderDark
              : ProfibuisColors.borderLight,
        ),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Row(
            children: [
              Container(
                width: 34,
                height: 34,
                decoration: BoxDecoration(
                  gradient: ProfibuisColors.brandGradient,
                  borderRadius: BorderRadius.circular(10),
                ),
                alignment: Alignment.center,
                child: const Text('P.', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w800)),
              ),
              const SizedBox(width: 10),
              const Text('Profibuis', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 18)),
            ],
          ),
          if (isDesktop)
            Row(
              children: [
                TextButton(onPressed: () => _scrollTo(_featuresKey), child: const Text('Features')),
                TextButton(onPressed: () => _scrollTo(_blueprintKey), child: const Text('Blueprint')),
                TextButton(onPressed: () => _scrollTo(_agentsKey), child: const Text('AI Agents')),
                TextButton(onPressed: () => _scrollTo(_pricingKey), child: const Text('Pricing')),
                TextButton(onPressed: () => _scrollTo(_faqKey), child: const Text('FAQ')),
              ],
            ),
          Row(
            children: [
              IconButton(
                tooltip: 'Toggle Theme',
                onPressed: ProfibuisTheme.toggleTheme,
                icon: ValueListenableBuilder<ThemeMode>(
                  valueListenable: ProfibuisTheme.themeMode,
                  builder: (_, mode, __) => Icon(
                    mode == ThemeMode.dark ? Icons.light_mode_rounded : Icons.dark_mode_rounded,
                    size: 20,
                  ),
                ),
              ),
              if (user != null)
                FilledButton(
                  onPressed: () => context.go('/dashboard'),
                  child: const Text('Workspace'),
                )
              else ...[
                if (!isMobile)
                  TextButton(onPressed: () => context.go('/login'), child: const Text('Sign in')),
                if (!isMobile) const SizedBox(width: 6),
                FilledButton(
                  onPressed: () => context.go(isMobile ? '/login' : '/signup'),
                  style: FilledButton.styleFrom(
                    backgroundColor: ProfibuisColors.violet,
                    foregroundColor: Colors.white,
                    padding: EdgeInsets.symmetric(horizontal: isMobile ? 14 : 18, vertical: 10),
                    shape: const StadiumBorder(),
                  ),
                  child: Text(isMobile ? 'Sign in' : 'Get Started'),
                ),
              ],
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildHero(BuildContext context, bool isDesktop) {
    final left = Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
          decoration: BoxDecoration(
            color: ProfibuisColors.violet.withValues(alpha: 0.2),
            borderRadius: BorderRadius.circular(999),
            border: Border.all(color: ProfibuisColors.violet.withValues(alpha: 0.45)),
          ),
          child: const Text(
            'INTELLIGENCE IN MOTION • FLUTTER WEB + SUPABASE',
            style: TextStyle(fontSize: 11.5, fontWeight: FontWeight.w700, color: ProfibuisColors.cyan),
          ),
        ),
        const SizedBox(height: 18),
        ShaderMask(
          shaderCallback: (bounds) => ProfibuisColors.heroHeadlineGradient.createShader(bounds),
          child: Text(
            'Profibuis',
            style: TextStyle(fontSize: isDesktop ? 54 : 40, fontWeight: FontWeight.w800, color: Colors.white, height: 1.05),
          ),
        ),
        Text(
          'The AI CRM That Moves Your Business Forward',
          style: TextStyle(fontSize: isDesktop ? 40 : 28, fontWeight: FontWeight.w800, height: 1.12),
        ),
        const SizedBox(height: 16),
        Text(
          '12 autonomous AI characters, 60-second domain blueprints, real-time Postgres collaboration, and human approval before invoices are sent.',
          style: TextStyle(
            fontSize: 16,
            height: 1.55,
            color: Theme.of(context).brightness == Brightness.dark ? ProfibuisColors.mutedLight : ProfibuisColors.mutedDark,
          ),
        ),
        const SizedBox(height: 24),
        Wrap(
          spacing: 12,
          runSpacing: 12,
          children: [
            FilledButton.icon(
              onPressed: () => _scrollTo(_pilotKey),
              style: FilledButton.styleFrom(
                backgroundColor: ProfibuisColors.violet,
                padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 16),
                shape: const StadiumBorder(),
              ),
              icon: const Icon(Icons.rocket_launch_rounded, size: 18),
              label: const Text('Start 14-Day Pilot'),
            ),
            OutlinedButton.icon(
              onPressed: () => showDialog(context: context, builder: (_) => const CinematicIntroModal()),
              style: OutlinedButton.styleFrom(
                padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 16),
                shape: const StadiumBorder(),
              ),
              icon: const Icon(Icons.play_circle_outline_rounded, size: 18),
              label: const Text('Watch Intro (30s)'),
            ),
          ],
        ),
      ],
    );

    final heroRoleData = switch (_heroRole) {
      'Sales Rep' => (
          stat1: ('My Queue', '4 Hot'),
          stat2: ('Reply SLA', '<2s'),
          stat3: ('Next Call', '11:30 AM'),
          note: 'Focused split-screen follow-ups & anti-poaching PII masking active.',
        ),
      'Ops Lead' => (
          stat1: ('Workflows', '12 Live'),
          stat2: ('Approvals', 'Pending'),
          stat3: ('Audit Log', '100%'),
          note: 'Visual Workflow Studio + HITL invoice gates keep every dispatch verified.',
        ),
      _ => (
          stat1: ('Modules', '16'),
          stat2: ('Setup', '<60s'),
          stat3: ('Approval', 'HITL'),
          note: 'Organization-isolated PostgreSQL RLS + Realtime telemetry across all 16 modules.',
        ),
    };

    final right = Card(
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Expanded(
                  child: Text('Interactive Live Sandbox', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16)),
                ),
                const SizedBox(width: 8),
                Chip(label: Text('${_agents.length} AI Agents'), visualDensity: VisualDensity.compact),
              ],
            ),
            const SizedBox(height: 10),
            Wrap(
              spacing: 6,
              runSpacing: 6,
              children: ['Founder', 'Sales Rep', 'Ops Lead'].map((role) {
                return ChoiceChip(
                  label: Text(role, style: const TextStyle(fontSize: 11.5)),
                  selected: _heroRole == role,
                  visualDensity: VisualDensity.compact,
                  onSelected: (_) => setState(() => _heroRole = role),
                );
              }).toList(),
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(child: _MiniStat(label: heroRoleData.stat1.$1, value: heroRoleData.stat1.$2)),
                const SizedBox(width: 8),
                Expanded(child: _MiniStat(label: heroRoleData.stat2.$1, value: heroRoleData.stat2.$2)),
                const SizedBox(width: 8),
                Expanded(child: _MiniStat(label: heroRoleData.stat3.$1, value: heroRoleData.stat3.$2)),
              ],
            ),
            const SizedBox(height: 14),
            SizedBox(
              height: 76,
              width: double.infinity,
              child: CustomPaint(painter: _MiniVelocityChartPainter()),
            ),
            const SizedBox(height: 12),
            ListTile(
              dense: true,
              contentPadding: EdgeInsets.zero,
              leading: const Icon(Icons.security_rounded, color: ProfibuisColors.emerald),
              title: Text('$_heroRole View • Zero-Trust RLS', style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
              subtitle: Text(heroRoleData.note, style: const TextStyle(fontSize: 11.5)),
            ),
          ],
        ),
      ),
    );

    if (isDesktop) {
      return Row(
        crossAxisAlignment: CrossAxisAlignment.center,
        children: [
          Expanded(flex: 6, child: left),
          const SizedBox(width: 32),
          Expanded(flex: 5, child: right),
        ],
      );
    }
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [left, const SizedBox(height: 28), right]);
  }

  Widget _buildFeatureBento(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Everything You Need to Scale Your Business', style: TextStyle(fontSize: 26, fontWeight: FontWeight.w800)),
        const SizedBox(height: 6),
        const Text('Enterprise-grade clarity without per-seat CRM bloat.'),
        const SizedBox(height: 18),
        LayoutBuilder(
          builder: (context, c) {
            final cols = c.maxWidth >= 900 ? 3 : (c.maxWidth >= 560 ? 2 : 1);
            return GridView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: _featureCards.length,
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: cols,
                mainAxisSpacing: 14,
                crossAxisSpacing: 14,
                childAspectRatio: 1.75,
              ),
              itemBuilder: (_, i) {
                final f = _featureCards[i];
                return Card(
                  child: Padding(
                    padding: const EdgeInsets.all(18),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Container(
                          width: 40,
                          height: 40,
                          decoration: BoxDecoration(
                            color: f.$4.withValues(alpha: 0.2),
                            borderRadius: BorderRadius.circular(10),
                          ),
                          child: Icon(f.$3, color: f.$4, size: 22),
                        ),
                        const SizedBox(height: 12),
                        Text(f.$1, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15.5)),
                        const SizedBox(height: 6),
                        Text(f.$2, maxLines: 2, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12.5)),
                      ],
                    ),
                  ),
                );
              },
            );
          },
        ),
      ],
    );
  }

  Widget _buildBlueprintCreator(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Live Domain Morph & Blueprint Creator', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w800)),
            const SizedBox(height: 6),
            const Text('Enter any business domain to generate custom pipeline stages, CRM fields, and domain visuals.'),
            const SizedBox(height: 16),
            Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _domainCtrl,
                    decoration: const InputDecoration(hintText: 'e.g. Solar EPC, Dental Clinic, Automobile Dealership...'),
                    onSubmitted: _runBlueprint,
                  ),
                ),
                const SizedBox(width: 12),
                FilledButton.icon(
                  onPressed: _morphing ? null : () => _runBlueprint(_domainCtrl.text),
                  icon: const Icon(Icons.auto_fix_high_rounded, size: 18),
                  label: Text(_morphing ? 'Morphing...' : 'Generate'),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: _quickDomains.map((d) => ActionChip(label: Text(d), onPressed: () => _runBlueprint(d))).toList(),
            ),
            const SizedBox(height: 20),
            LayoutBuilder(
              builder: (context, constraints) {
                final wide = constraints.maxWidth >= 700;
                final imgBox = ClipRRect(
                  borderRadius: BorderRadius.circular(14),
                  child: Image.network(
                    _domainImgUrl,
                    height: 210,
                    width: double.infinity,
                    fit: BoxFit.cover,
                    errorBuilder: (_, __, ___) => Container(
                      height: 210,
                      color: ProfibuisColors.elevated,
                      alignment: Alignment.center,
                      child: Text(_blueprint.sectorLabel, style: const TextStyle(fontWeight: FontWeight.w700, color: ProfibuisColors.cyan)),
                    ),
                  ),
                );
                final details = Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('${_blueprint.sectorLabel} — Stages', style: const TextStyle(fontWeight: FontWeight.w700, color: ProfibuisColors.cyan)),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: _blueprint.stages.map((s) => Chip(label: Text(s), visualDensity: VisualDensity.compact)).toList(),
                    ),
                    const SizedBox(height: 14),
                    Text('${_blueprint.botName}: "${_blueprint.botGreeting}"', style: const TextStyle(fontStyle: FontStyle.italic, fontSize: 13.5)),
                  ],
                );
                if (wide) {
                  return Row(crossAxisAlignment: CrossAxisAlignment.start, children: [Expanded(child: imgBox), const SizedBox(width: 20), Expanded(child: details)]);
                }
                return Column(children: [imgBox, const SizedBox(height: 16), details]);
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildAgentsUniverse(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('12 Original AI Agent Characters', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
        const SizedBox(height: 6),
        const Text('Distinct autonomous specialists backed by Supabase PostgreSQL.'),
        const SizedBox(height: 16),
        LayoutBuilder(
          builder: (context, c) {
            final cols = c.maxWidth >= 900 ? 3 : (c.maxWidth >= 560 ? 2 : 1);
            return GridView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: _agents.length,
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: cols,
                mainAxisSpacing: 14,
                crossAxisSpacing: 14,
                childAspectRatio: cols == 1 ? 2.2 : 1.95,
              ),
              itemBuilder: (context, idx) {
                final agent = _agents[idx];
                return Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Row(
                      children: [
                        AgentCharacterAvatar(agent: agent, size: 54),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Text(agent.displayName, style: const TextStyle(fontWeight: FontWeight.w700)),
                              Text(agent.roleTitle, style: TextStyle(fontSize: 12, color: agent.accentColor, fontWeight: FontWeight.w600)),
                              const SizedBox(height: 4),
                              Text(agent.description, maxLines: 2, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12)),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                );
              },
            );
          },
        ),
      ],
    );
  }

  Widget _buildModuleTour(BuildContext context) {
    final mod = _modules16[_selectedModuleIdx];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Interactive 16-Module Workspace Tour', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
        const SizedBox(height: 14),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: List.generate(_modules16.length, (i) {
            final selected = i == _selectedModuleIdx;
            return ChoiceChip(
              label: Text(_modules16[i].$1),
              selected: selected,
              onSelected: (_) => setState(() => _selectedModuleIdx = i),
            );
          }),
        ),
        const SizedBox(height: 14),
        Card(
          child: ListTile(
            contentPadding: const EdgeInsets.all(20),
            title: Text('Module ${_selectedModuleIdx + 1} of 16: ${mod.$1}', style: const TextStyle(fontWeight: FontWeight.w800, color: ProfibuisColors.cyan)),
            subtitle: Padding(padding: const EdgeInsets.only(top: 6), child: Text(mod.$2)),
            trailing: FilledButton(
              onPressed: () => context.go('/dashboard'),
              child: const Text('Open Workspace'),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildPricing(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Wrap(
          alignment: WrapAlignment.spaceBetween,
          crossAxisAlignment: WrapCrossAlignment.center,
          spacing: 12,
          runSpacing: 12,
          children: [
            const Text('Flat Workspace Pricing', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
            SegmentedButton<String>(
              segments: const [
                ButtonSegment(value: 'INR', label: Text('INR')),
                ButtonSegment(value: 'USD', label: Text('USD')),
                ButtonSegment(value: 'EUR', label: Text('EUR')),
                ButtonSegment(value: 'GBP', label: Text('GBP')),
                ButtonSegment(value: 'AED', label: Text('AED')),
              ],
              selected: {_currency},
              onSelectionChanged: (v) => setState(() => _currency = v.first),
            ),
          ],
        ),
        const SizedBox(height: 16),
        LayoutBuilder(
          builder: (context, c) {
            final cols = c.maxWidth >= 1040 ? 5 : (c.maxWidth >= 640 ? 2 : 1);
            return GridView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              itemCount: _pricingTiers.length,
              gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: cols,
                mainAxisSpacing: 12,
                crossAxisSpacing: 12,
                childAspectRatio: cols == 5 ? 0.92 : 1.45,
              ),
              itemBuilder: (_, i) {
                final t = _pricingTiers[i];
                final price = '${_currSymbol(_currency)}${t[_currency]}';
                return Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text('${t['code']} • ${t['badge']}', style: const TextStyle(color: ProfibuisColors.cyan, fontWeight: FontWeight.w700, fontSize: 11.5)),
                            const SizedBox(height: 4),
                            Text('${t['name']}', style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
                            const SizedBox(height: 8),
                            Text(price, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800)),
                            Text('${t['users']}', style: const TextStyle(fontSize: 12)),
                          ],
                        ),
                        SizedBox(
                          width: double.infinity,
                          child: OutlinedButton(
                            onPressed: () {
                              setState(() => _selectedTier = '${t['code']} — ${t['name']}');
                              _scrollTo(_pilotKey);
                            },
                            child: Text('Select ${t['code']}'),
                          ),
                        ),
                      ],
                    ),
                  ),
                );
              },
            );
          },
        ),
      ],
    );
  }

  Widget _buildFaq(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Frequently Asked Questions', style: TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
        const SizedBox(height: 14),
        ..._faqs.map((f) => Card(
              margin: const EdgeInsets.only(bottom: 10),
              child: ExpansionTile(
                title: Text(f.$1, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14.5)),
                children: [
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
                    child: Text(f.$2, style: const TextStyle(fontSize: 13.5)),
                  ),
                ],
              ),
            )),
      ],
    );
  }

  Widget _buildPilotForm(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Request Your 14-Day Pilot ($_selectedTier)', style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
            const SizedBox(height: 14),
            Row(
              children: [
                Expanded(child: TextField(controller: _nameCtrl, decoration: const InputDecoration(labelText: 'Full Name *'))),
                const SizedBox(width: 12),
                Expanded(child: TextField(controller: _companyCtrl, decoration: const InputDecoration(labelText: 'Company *'))),
              ],
            ),
            const SizedBox(height: 12),
            TextField(controller: _roleCtrl, decoration: const InputDecoration(labelText: 'Role')),
            const SizedBox(height: 12),
            TextField(controller: _noteCtrl, maxLines: 2, decoration: const InputDecoration(labelText: 'Workflow Goal')),
            const SizedBox(height: 10),
            CheckboxListTile(
              value: _consent,
              onChanged: (v) => setState(() => _consent = v ?? false),
              title: const Text('I consent to Profibuis storing this request to schedule onboarding (DPDP/GDPR).', style: TextStyle(fontSize: 13)),
              controlAffinity: ListTileControlAffinity.leading,
              contentPadding: EdgeInsets.zero,
            ),
            if (_demoStatus != null) ...[
              const SizedBox(height: 8),
              Text(_demoStatus!, style: const TextStyle(color: ProfibuisColors.cyan, fontWeight: FontWeight.w600)),
            ],
            const SizedBox(height: 12),
            FilledButton(
              onPressed: _submitting ? null : _submitPilot,
              child: Text(_submitting ? 'Submitting...' : 'Submit Pilot Request'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTrustAndFooter(BuildContext context, bool isDark) {
    return Column(
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Wrap(
              spacing: 24,
              runSpacing: 10,
              alignment: WrapAlignment.spaceAround,
              children: const [
                Text('✓ Deny-by-Default RLS', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
                Text('✓ Human Approval Before Invoices', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
                Text('✓ 16 Native Modules • Zero Seat Tax', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
                Text('✓ Flutter Web + Supabase', style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
              ],
            ),
          ),
        ),
        const SizedBox(height: 20),
        Divider(color: isDark ? ProfibuisColors.borderDark : ProfibuisColors.borderLight),
        const SizedBox(height: 14),
        Wrap(
          alignment: WrapAlignment.spaceBetween,
          crossAxisAlignment: WrapCrossAlignment.center,
          runSpacing: 10,
          spacing: 16,
          children: [
            Text(
              '© ${DateTime.now().year} Profibuis • Flutter Web + Supabase',
              style: TextStyle(color: isDark ? ProfibuisColors.mutedLight : ProfibuisColors.mutedDark, fontSize: 13),
            ),
            Wrap(
              spacing: 8,
              children: [
                TextButton(onPressed: () => context.go('/security'), child: const Text('Security', style: TextStyle(fontSize: 12.5))),
                TextButton(onPressed: () => context.go('/privacy'), child: const Text('Privacy', style: TextStyle(fontSize: 12.5))),
                TextButton(onPressed: () => context.go('/terms'), child: const Text('Terms', style: TextStyle(fontSize: 12.5))),
                TextButton(onPressed: () => context.go('/cookies'), child: const Text('Cookies', style: TextStyle(fontSize: 12.5))),
                TextButton(onPressed: () => context.go('/refunds'), child: const Text('Refunds', style: TextStyle(fontSize: 12.5))),
              ],
            ),
            const Text('Founded by Ashwin G & Karthick V', style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
          ],
        ),
      ],
    );
  }
}

class _MiniStat extends StatelessWidget {
  final String label;
  final String value;
  const _MiniStat({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: Colors.white.withValues(alpha: 0.05),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: Colors.white.withValues(alpha: 0.1)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: const TextStyle(fontSize: 11, color: ProfibuisColors.mutedLight)),
          Text(value, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
        ],
      ),
    );
  }
}

class _MiniVelocityChartPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final path = Path()
      ..moveTo(0, size.height * 0.82)
      ..cubicTo(
        size.width * 0.25,
        size.height * 0.65,
        size.width * 0.52,
        size.height * 0.42,
        size.width,
        size.height * 0.14,
      );

    final fill = Path.from(path)
      ..lineTo(size.width, size.height)
      ..lineTo(0, size.height)
      ..close();

    canvas.drawPath(
      fill,
      Paint()
        ..shader = const LinearGradient(
          colors: [Color(0x5522D3EE), Color(0x056D28D9)],
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
        ).createShader(Rect.fromLTWH(0, 0, size.width, size.height)),
    );

    canvas.drawPath(
      path,
      Paint()
        ..color = ProfibuisColors.cyan
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.5
        ..strokeCap = StrokeCap.round,
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
