export const CURRENCY_META: Record<string, { symbol: string; locale: string }> = {
  INR: { symbol: '₹', locale: 'en-IN' },
  USD: { symbol: '$', locale: 'en-US' },
  EUR: { symbol: '€', locale: 'de-DE' },
  GBP: { symbol: '£', locale: 'en-GB' },
  AED: { symbol: 'AED ', locale: 'en-AE' },
};

export const PRICING_CATALOG_FALLBACK = [
  {
    id: 'tier_basic',
    code: 'Basic',
    name: 'Basic',
    billing_cycle: 'monthly',
    max_users: 3,
    badge: 'Flat Workspace Plan',
    prices: { INR: 599, USD: 9, EUR: 8, GBP: 7, AED: 33 },
    highlights: [
      'Up to 3 users included',
      'Core CRM: Leads, Contacts, Companies & Pipeline',
      'Tasks, Notes, Custom Fields & Search',
      'Role-based access & tenant isolation',
    ],
  },
  {
    id: 'tier_growth',
    code: 'Growth',
    name: 'Growth',
    billing_cycle: 'monthly',
    max_users: 8,
    badge: 'Growing Teams',
    prices: { INR: 999, USD: 15, EUR: 14, GBP: 12, AED: 55 },
    highlights: [
      'Up to 8 users included',
      'Conversations, Campaigns & QR Studio™',
      'Pipeline alerts & follow-up reminders',
      'Human-in-the-loop approval gates',
    ],
  },
  {
    id: 'tier_professional',
    code: 'Professional',
    name: 'Professional',
    billing_cycle: 'monthly',
    max_users: 20,
    badge: 'Most Popular',
    prices: { INR: 1999, USD: 29, EUR: 27, GBP: 23, AED: 106 },
    highlights: [
      'Up to 20 users included',
      'Scout™ discovery & Lead Intelligence',
      'Workflow Studio & durable job queues',
      'Aegis™ privacy masking & audit logs',
    ],
  },
  {
    id: 'tier_business',
    code: 'Business',
    name: 'Business',
    billing_cycle: 'monthly',
    max_users: 50,
    badge: 'Multi-Team Operations',
    prices: { INR: 2999, USD: 45, EUR: 41, GBP: 35, AED: 165 },
    highlights: [
      'Up to 50 users included',
      'Business Intelligence, Analytics & Reports',
      'API access, integrations & exports',
      'Dedicated Sandbox™ QA controls',
    ],
  },
  {
    id: 'tier_enterprise',
    code: 'Enterprise',
    name: 'Enterprise',
    billing_cycle: 'custom',
    max_users: -1,
    badge: 'Self-Hosted / Dedicated',
    prices: { INR: 0, USD: 0, EUR: 0, GBP: 0, AED: 0 },
    highlights: [
      'Custom user allowance & dedicated server',
      'Dedicated deployment & isolated workspace controls',
      'Optional private GPU worker for Morph & LLMs',
      'Customer Revenue Autopilot & custom SLA terms',
    ],
  },
];

export function buildClientPricing(currency: string) {
  const curr = CURRENCY_META[currency] ? currency : 'INR';
  const sym = CURRENCY_META[curr].symbol;
  const loc = CURRENCY_META[curr].locale;
  return {
    currency: curr,
    symbol: sym,
    tiers: PRICING_CATALOG_FALLBACK.map((t) => {
      const price = (t.prices as Record<string, number>)[curr] ?? t.prices.USD;
      return {
        ...t,
        price,
        currency: curr,
        symbol: sym,
        formatted_price: `${sym}${price.toLocaleString(loc)}`,
      };
    }),
  };
}

export function computeRoiSnapshot(
  monthlyLeads: number,
  avgDealValue: number,
  currentResponseHours: number,
  currency: string
) {
  const leakageRate = Math.min(0.45, Math.max(0.08, currentResponseHours * 0.045));
  const monthlyLeaked = Math.round(monthlyLeads * avgDealValue * 0.12 * leakageRate);
  const monthlyRecovered = Math.round(monthlyLeaked * 0.68);
  const annualRecovered = monthlyRecovered * 12;
  const growthCost = currency === 'INR' ? 999 : currency === 'EUR' ? 14 : currency === 'GBP' ? 12 : currency === 'AED' ? 55 : 15;
  return {
    currency,
    estimated_leakage_pct: Math.round(leakageRate * 1000) / 10,
    monthly_leakage_amount: monthlyLeaked,
    monthly_recoverable_value: monthlyRecovered,
    annual_recoverable_value: annualRecovered,
    roi_multiple_vs_growth_plan: Math.max(1, Math.round((monthlyRecovered / growthCost) * 10) / 10),
  };
}

export const ICONIC_ENGINES_FALLBACK = [
  {
    name: 'SectorMorphAgent',
    product_engine: 'Profibuis Morph™',
    codename: 'Profibuis Morph™',
    role: 'Autonomous Sector Architect',
    category: 'Adaptation',
    description: 'Interviews the user first and builds custom pipelines, fields, BANT rules, and multilingual scripts in 60 seconds.',
    superpower: 'Builds your industry schema, custom fields & multilingual Client Bot in 60 seconds.',
    signature_metric: '<60s Sector Morph',
    accent_color: '#4F46E5',
    mcp_capabilities: ['Industry Schema', 'Omnichannel Bot'],
  },
  {
    name: 'QualifiedClientGrowthSwarm',
    product_engine: 'Profibuis Scout™',
    codename: 'Profibuis Scout™',
    role: 'Global Prospect Discovery Engine',
    category: 'Growth',
    description: 'Discovers verified high-intent buyers, runs 4-stage waterfall enrichment & website X-Ray gap analysis, and sends dignified 3-touch outreach.',
    superpower: 'Finds high-fit buyers (ICP >= 85), audits funnel leaks & enforces 90-day cooldown.',
    signature_metric: 'ICP >= 85 Gate',
    accent_color: '#0D9488',
    mcp_capabilities: ['Website Gap Audit', '3-Touch Dignity'],
  },
  {
    name: 'ClientOpsSwarm',
    product_engine: 'Profibuis Concierge™',
    codename: 'Profibuis Concierge™',
    role: '24/7 Instant Sales & Inbox AI',
    category: 'Revenue',
    description: 'Replies on WhatsApp, email, and web in <2s, qualifies budgets, books demos, and supports 2-Hour Human Takeover.',
    superpower: 'Qualifies every inbound inquiry in 1.4s with verified pricing receipts.',
    signature_metric: '1.4s Reply Speed',
    accent_color: '#10B981',
    mcp_capabilities: ['Multilingual AI', 'Booking Links'],
  },
  {
    name: 'AutonomousMarketingSwarm',
    product_engine: 'Profibuis Studio™',
    codename: 'Profibuis Studio™',
    role: 'Autonomous Creative & QR Engine',
    category: 'Creative',
    description: 'Designs print-ready PDF & WhatsApp PNG QR flyers and local landing pages using verified catalog prices.',
    superpower: 'Renders WhatsApp PNG & print A4 PDF QR brochures in under 1 second.',
    signature_metric: '<1s QR Studio',
    accent_color: '#7C3AED',
    mcp_capabilities: ['QR Pamphlets', 'Brand-Safe Copy'],
  },
  {
    name: 'AutonomousManagerSwarm',
    product_engine: 'Profibuis Command™',
    codename: 'Profibuis Command™',
    role: 'Revenue Operations & Deal Autopsy',
    category: 'Command',
    description: 'Monitors rep SLAs, revives rotting deals, coaches reps, and prevents silent pipeline leakage.',
    superpower: 'Turns messy deal activity into dotted-underline proof with 0% price guesswork.',
    signature_metric: '0% Hallucination',
    accent_color: '#0EA5E9',
    mcp_capabilities: ['Evidence Ledger', 'Executive Copilot'],
  },
  {
    name: 'AutoMCPOrchestratorAgent',
    product_engine: 'Profibuis Bridge™',
    codename: 'Profibuis Bridge™',
    role: '2-Minute Zero-Loss Data Migrator',
    category: 'Integration',
    description: 'Cleans, deduplicates, and imports messy spreadsheets into the locked workspace in 2 minutes.',
    superpower: 'Maps legacy columns and imports clean records with zero duplicate leakage.',
    signature_metric: '2-Min Migration',
    accent_color: '#0284C7',
    mcp_capabilities: ['CSV Importer', 'Ledger Sync'],
  },
  {
    name: 'SecurityShieldAgent',
    product_engine: 'Profibuis Aegis™',
    codename: 'Profibuis Aegis™',
    role: 'Zero-Trust Cyber & Compliance Shield',
    category: 'Security',
    description: 'Blocks spam, prompt injections, and data poaching while enforcing DPDP 2023, GDPR, TRAI DND & CAN-SPAM.',
    superpower: 'Masks phone numbers (+91 98XXX XX412), blocks injections & honors opt-outs immediately.',
    signature_metric: 'Zero-Trust Shield',
    accent_color: '#E11D48',
    mcp_capabilities: ['Contact Masking', 'Privacy Guard'],
  },
  {
    name: 'BillingAgent',
    product_engine: 'Profibuis Ledger™',
    codename: 'Profibuis Ledger™',
    role: 'Autonomous Billing & Tax Engine',
    category: 'Billing',
    description: 'Generates GST/VAT quotes & PRF- invoices, reconciles Razorpay/UPI & Stripe payments, and exports to Tally/QuickBooks/Xero.',
    superpower: 'Closes self-serve upgrades cleanly with 100% trial credit & fixed global rates.',
    signature_metric: '0% Seat Penalty',
    accent_color: '#2563EB',
    mcp_capabilities: ['Razorpay & Stripe', 'GST/VAT PDFs'],
  },
  {
    name: 'PipelineAutopilotSwarm',
    product_engine: 'Profibuis Retain™',
    codename: 'Profibuis Retain™',
    role: 'Lifecycle & Churn Prevention Engine',
    category: 'Retention',
    description: 'Automates post-sale onboarding, renewal/EMI reminders, and churn prevention alongside 2-Hour Human Takeover.',
    superpower: 'Rescues stalled pipeline deals at 48 hours and pauses cleanly for human reps.',
    signature_metric: '48h Decay Guard',
    accent_color: '#F97316',
    mcp_capabilities: ['Decay Monitor', '2h Takeover'],
  },
  {
    name: 'DigitalTwinAgent',
    product_engine: 'Profibuis Pulse™',
    codename: 'Profibuis Pulse™',
    role: 'Executive Alert & Briefing Stream',
    category: 'Intelligence',
    description: 'Delivers 1-click approval cards, SLA alerts, ROI Digital Twin forecasts, and 8:00 AM daily executive briefings.',
    superpower: 'Models revenue recovery interactively and surfaces high-priority owner approvals.',
    signature_metric: 'Live ROI Twin',
    accent_color: '#059669',
    mcp_capabilities: ['Margin Twin', 'Executive Alerts'],
  },
  {
    name: 'WorkflowAutopilotAgent',
    product_engine: 'Profibuis Sandbox™',
    codename: 'Profibuis Sandbox™',
    role: 'Isolated Quality & Staging Lab',
    category: 'Automation',
    description: 'Validates every workflow improvement in an isolated staging lab before production promotion.',
    superpower: 'Tests visual workflows safely in an isolated staging lab before live rollout.',
    signature_metric: 'Isolated Staging',
    accent_color: '#6366F1',
    mcp_capabilities: ['Visual Workflows', 'Staging Lab'],
  },
  {
    name: 'BusinessAnalystAgent',
    product_engine: 'Profibuis Analyst™',
    codename: 'Profibuis Analyst™',
    role: 'Open-Source Power BI & BI Engine',
    category: 'BI & Analytics',
    description: 'Read-only NL-to-SQL & OLAP analytics engine generating interactive cross-filtering charts, pivot tables, and Boardroom PDFs.',
    superpower: 'Runs read-only NL-to-SQL insights, OLAP pivots & instant Boardroom BI PDFs.',
    signature_metric: '0% SQL Mutation',
    accent_color: '#0EA5E9',
    mcp_capabilities: ['NL-to-SQL Guard', 'OLAP & Boardroom PDF'],
  },
];

export const AI_PROVIDERS_FALLBACK = [
  { priority: 1, provider: 'Groq', model: 'Fast Cloud Inference', circuit_state: 'CLOSED', status_label: 'Operational' },
  { priority: 2, provider: 'Google AI Studio', model: 'Gemini Flash Tier', circuit_state: 'CLOSED', status_label: 'Operational' },
  { priority: 3, provider: 'Cerebras', model: 'Low-Latency Tier', circuit_state: 'CLOSED', status_label: 'Operational' },
  { priority: 4, provider: 'OpenRouter', model: 'Community Routing', circuit_state: 'CLOSED', status_label: 'Operational' },
  { priority: 5, provider: 'Local Fallback', model: 'Deterministic Engine', circuit_state: 'CLOSED', status_label: 'Operational' },
];
