'use client';

import React, { useEffect, useState } from 'react';
import dynamic from 'next/dynamic';
import Link from 'next/link';
import {
  Activity,
  ArrowLeft,
  BarChart3,
  Bell,
  Bot,
  Briefcase,
  Building2,
  CalendarClock,
  Check,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Command,
  Compass,
  Cpu,
  Edit3,
  FileSpreadsheet,
  GitBranch,
  Inbox,
  Kanban,
  LayoutDashboard,
  LineChart,
  Lock,
  Megaphone,
  PauseCircle,
  Plus,
  Search,
  Send,
  Settings,
  ShieldCheck,
  Sparkles,
  Unlock,
  Users,
  Webhook,
  X,
} from 'lucide-react';
import { SectorOnboardingBot } from '@/components/SectorOnboardingBot';
import { ProfibuisTeri } from '@/components/ProfibuisTeri';
import {
  AnalyticsModule,
  AutopilotModule,
  CampaignsModule,
  CompaniesModule,
  IntegrationsSettingsModule,
  LeadDiscoveryModule,
  LeadIntelligenceModule,
  OpportunitiesModule,
  TasksCalendarModule,
} from '@/components/WorkspaceModules';

const WorkflowCanvas = dynamic(() => import('@/components/WorkflowCanvas').then((m) => m.WorkflowCanvas), {
  ssr: false,
  loading: () => <div className="card">Loading Workflow Studio...</div>,
});
const BusinessIntelModule = dynamic(() => import('@/components/WorkspaceModules').then((m) => m.BusinessIntelModule), {
  ssr: false,
  loading: () => <div className="card">Loading Profibuis Analyst™ BI Studio...</div>,
});
const AgentConstellation = dynamic(() => import('@/components/AgentConstellation').then((m) => m.AgentConstellation), {
  ssr: false,
  loading: () => <div className="card">Loading 12 Iconic Engines...</div>,
});
const LiveAgentChoreography = dynamic(() => import('@/components/LiveAgentChoreography').then((m) => m.LiveAgentChoreography), {
  ssr: false,
  loading: () => <div className="card">Loading Neural Choreography...</div>,
});
import { BrandLogo, useBrand } from '@/components/BrandMark';
import { apiFetch, formatMoney, getApiBase } from '@/lib/api';
import { AI_PROVIDERS_FALLBACK, ICONIC_ENGINES_FALLBACK } from '@/lib/catalog';
import { setBrandConfigLocal } from '@/config/brand';

type WorkspaceModuleId =
  | 'command'
  | 'autopilot'
  | 'discovery'
  | 'intelligence'
  | 'contacts'
  | 'companies'
  | 'pipeline'
  | 'opportunities'
  | 'conversations'
  | 'campaigns'
  | 'workflows'
  | 'agents'
  | 'tasks'
  | 'bi'
  | 'analytics'
  | 'settings';

const DEFAULT_STAGES = [
  'WhatsApp Inquiry',
  'Qualified Lead',
  'Test Drive Booked',
  'Quote Sent',
  'Closed Won',
];

const INITIAL_DEMO_LEADS = [
  {
    id: 'lead_01',
    name: 'Arjun Mehta',
    company: 'Mehta Logistics',
    sector_key: 'dealership',
    stage: 'Test Drive Booked',
    estimated_value: 1650000,
    currency: 'INR',
    bant_score: 91,
    bant_breakdown: { budget: 24, authority: 23, need: 24, timeline: 20 },
    rotting_status: 'healthy',
    assigned_owner: 'Ashwin G',
    source_channel: 'WhatsApp',
    phone: '+919840112233',
    email: 'arjun.mehta@example.in',
    notes: 'Hot SUV buyer requesting Saturday test drive and trade-in appraisal.',
    evidence_receipts: [
      {
        field: 'Estimated Deal Value',
        value: '₹16,50,000',
        source: 'WhatsApp Inquiry #WA-9041',
        snippet: 'Looking at the 1.5 TSI Monte Carlo on-road around 16.5L with exchange.',
        confidence: 0.96,
      },
      {
        field: 'BANT Score',
        value: '91/100',
        source: 'Sales Concierge Receipt',
        snippet: 'Confirmed HDFC pre-approval + weekend showroom visit Saturday 11:30 AM.',
        confidence: 0.94,
      },
    ],
  },
  {
    id: 'lead_02',
    name: 'Priya Subramanian',
    company: 'Kaveri Clinics',
    sector_key: 'dealership',
    stage: 'Quote Sent',
    estimated_value: 1120000,
    currency: 'INR',
    bant_score: 84,
    bant_breakdown: { budget: 22, authority: 22, need: 21, timeline: 19 },
    rotting_status: 'warning',
    assigned_owner: 'Karthick V',
    source_channel: 'QR Pamphlet',
    phone: '+919884556677',
    email: 'priya.s@example.in',
    notes: 'No reply for 52 hours after corporate quote sent.',
    evidence_receipts: [
      {
        field: 'Quoted On-Road Price',
        value: '₹11,20,000',
        source: 'Quote PDF #Q-2026-118',
        snippet: 'Approved corporate quote valid 7 days; verified catalog pricing.',
        confidence: 0.99,
      },
    ],
  },
  {
    id: 'lead_03',
    name: 'Rohan Deshmukh',
    company: 'Apex Sheet Metal',
    sector_key: 'manufacturing',
    stage: 'Qualified Lead',
    estimated_value: 640000,
    currency: 'INR',
    bant_score: 88,
    bant_breakdown: { budget: 22, authority: 24, need: 23, timeline: 19 },
    rotting_status: 'healthy',
    assigned_owner: 'Ashwin G',
    source_channel: 'CSV Upload',
    phone: '+919765443322',
    email: 'rohan.d@example.in',
    notes: 'Manufacturing pilot prospect migrating from spreadsheets.',
    evidence_receipts: [
      {
        field: 'Detected Leakage',
        value: '₹6,40,000 / quarter',
        source: 'Revenue Command Ledger',
        snippet: '14 batches exceeded estimate by 11.4% on 3mm SS-304 sheets.',
        confidence: 0.91,
      },
    ],
  },
  {
    id: 'lead_04',
    name: 'Ananya Narayanan',
    company: 'Sterling Infra Group',
    sector_key: 'dealership',
    stage: 'WhatsApp Inquiry',
    estimated_value: 500000,
    currency: 'INR',
    bant_score: 82,
    bant_breakdown: { budget: 20, authority: 21, need: 22, timeline: 19 },
    rotting_status: 'healthy',
    assigned_owner: 'Karthick V',
    source_channel: 'WhatsApp',
    phone: '+919820334455',
    email: 'ananya.n@example.in',
    notes: 'New corporate fleet inquiry captured on WhatsApp in 1.3 seconds.',
    evidence_receipts: [
      {
        field: 'Fleet Advance Deposit',
        value: '₹5,00,000',
        source: 'Sales Concierge Receipt',
        snippet: 'Requesting proforma GST quote for initial executive fleet allocation.',
        confidence: 0.95,
      },
    ],
  },
];

function initials(name: string): string {
  return (name || 'AO')
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() || '')
    .join('');
}

function BantRing({ score }: { score: number }) {
  const r = 13;
  const circ = 2 * Math.PI * r;
  const pct = Math.max(0, Math.min(100, score));
  const offset = circ - (pct / 100) * circ;
  const color = pct >= 85 ? 'var(--emerald)' : pct >= 70 ? 'var(--indigo)' : 'var(--amber)';
  return (
    <div style={{ position: 'relative', width: 34, height: 34, display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }} title={`Qualification Score: ${pct}/100`}>
      <svg width="34" height="34" viewBox="0 0 34 34" style={{ transform: 'rotate(-90deg)' }}>
        <circle cx="17" cy="17" r={r} fill="none" stroke="var(--border-hairline)" strokeWidth="3.5" />
        <circle
          cx="17"
          cy="17"
          r={r}
          fill="none"
          strokeWidth="3.5"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ stroke: color, transition: 'stroke-dashoffset 0.65s cubic-bezier(0.16, 1, 0.3, 1)' }}
        />
      </svg>
      <span className="mono" style={{ position: 'absolute', fontSize: 10, fontWeight: 700, color: 'var(--ink-primary)' }}>{pct}</span>
    </div>
  );
}

export default function BusinessOSDashboard() {
  const brand = useBrand();
  const [railCollapsed, setRailCollapsed] = useState(false);
  const [activeView, setActiveView] = useState<WorkspaceModuleId>('command');
  const [onboardingChecked, setOnboardingChecked] = useState(false);
  const [sectorLocked, setSectorLocked] = useState(true);
  const [activeSector, setActiveSector] = useState<any>(null);
  const [stages, setStages] = useState<string[]>(DEFAULT_STAGES);
  const [sandboxMode, setSandboxMode] = useState(false);

  // Core Business OS State
  const [leads, setLeads] = useState<any[]>(INITIAL_DEMO_LEADS);
  const [companies, setCompanies] = useState<any[]>([]);
  const [tasks, setTasks] = useState<any[]>([]);
  const [objectives, setObjectives] = useState<any[]>([]);
  const [integrations, setIntegrations] = useState<any[]>([]);
  const [analytics, setAnalytics] = useState<any>(null);
  const [olapData, setOlapData] = useState<any>(null);
  const [cases, setCases] = useState<any[]>([]);
  const [circuits, setCircuits] = useState<any[]>(AI_PROVIDERS_FALLBACK);
  const [xrayLogs, setXrayLogs] = useState<any[]>([]);
  const [prospects, setProspects] = useState<any[]>([]);
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [bookingLinks, setBookingLinks] = useState<any[]>([]);
  const [quarantineLogs, setQuarantineLogs] = useState<any[]>([]);
  const [suppressions, setSuppressions] = useState<any[]>([]);
  const [lifecycleCheckin, setLifecycleCheckin] = useState<any>(null);
  const [csatReply, setCsatReply] = useState<any>(null);
  const [ceoDigest, setCeoDigest] = useState<any>(null);
  const [playbooks, setPlaybooks] = useState<any[]>([]);
  const [apiKeys, setApiKeys] = useState<any[]>([]);
  const [outboundWebhooks, setOutboundWebhooks] = useState<any[]>([]);
  const [ssoConfig, setSsoConfig] = useState<any>(null);
  const [tokenWatchdog, setTokenWatchdog] = useState<any>(null);

  // Drag & Drop, Contacts Tabs, Peek Drawer
  const [contactsTab, setContactsTab] = useState<'grid' | 'timeline'>('grid');
  const [dragLeadId, setDragLeadId] = useState<string | null>(null);
  const [roleView, setRoleView] = useState<'owner' | 'rep'>('owner');
  const [selectedLead, setSelectedLead] = useState<any>(null);
  const [selectedEngine, setSelectedEngine] = useState<any>(null);
  const [peekTab, setPeekTab] = useState<'evidence' | 'overview' | 'messages' | 'composer' | 'audit'>('evidence');
  const [statusBanner, setStatusBanner] = useState('');
  const [draftChannel, setDraftChannel] = useState<'email' | 'whatsapp'>('email');
  const [draftSubject, setDraftSubject] = useState('');
  const [draftBody, setDraftBody] = useState('');
  const [draftUrl, setDraftUrl] = useState('');
  const [draftLoading, setDraftLoading] = useState(false);
  const [leadAuditLogs, setLeadAuditLogs] = useState<any[]>([]);
  const [auditLoading, setAuditLoading] = useState(false);

  // Modals & Inputs
  const [cmdOpen, setCmdOpen] = useState(false);
  const [cmdQuery, setCmdQuery] = useState('');
  const [copilotAnswer, setCopilotAnswer] = useState('');
  const [showNewLead, setShowNewLead] = useState(false);
  const [newLeadForm, setNewLeadForm] = useState({ name: '', phone: '', email: '', company: '', estimated_value: '250000', notes: '' });
  const [showMigration, setShowMigration] = useState(false);
  const [csvText, setCsvText] = useState('Name,Phone,Email,Company,Stage,Value\nKarthik Raja,+919840123456,karthik.r@example.in,Raja Motors,Qualified Lead,1650000');
  const [editingLeadValue, setEditingLeadValue] = useState('');
  const [isEditingReceipt, setIsEditingReceipt] = useState(false);
  const [inboundText, setInboundText] = useState('');
  const [qualifyResult, setQualifyResult] = useState<any>(null);
  const [showQuickStart, setShowQuickStart] = useState(true);
  const [quickStartDone, setQuickStartDone] = useState<{ receipt: boolean; takeover: boolean; qr: boolean }>({
    receipt: false,
    takeover: false,
    qr: false,
  });

  async function refreshAll(role = roleView) {
    try {
      const [ob, br] = await Promise.all([
        apiFetch('/api/v1/onboarding/status'),
        apiFetch('/api/v1/brand').catch(() => null),
      ]);
      if (br?.name) {
        setBrandConfigLocal({ name: br.name, tagline: br.tagline, domain: br.domain });
      }
      setSectorLocked(Boolean(ob.sector_locked));
      setActiveSector(ob.sector_config);
      if (Array.isArray(ob.sector_config?.stages) && ob.sector_config.stages.length > 0) {
        setStages(ob.sector_config.stages);
      }
      setOnboardingChecked(true);

      const [sum, ld, cs, cb, xr, pr, wf, bk, qr, sup, comp, tsk, obj, intg, anl, olap, chk, pb, dig, keys, hooks, sso, wd] = await Promise.all([
        apiFetch('/api/v1/crm/workspace-summary'),
        apiFetch(`/api/v1/leads?role_override=${role}`),
        apiFetch('/api/v1/cases'),
        apiFetch('/api/v1/enterprise/llm-circuit-breaker'),
        apiFetch('/api/v1/enterprise/xray'),
        apiFetch('/api/v1/enterprise/growth/prospects'),
        apiFetch('/api/v1/enterprise/workflows'),
        apiFetch('/api/v1/enterprise/booking-links'),
        apiFetch('/api/v1/enterprise/quarantine'),
        apiFetch('/api/v1/enterprise/growth/suppressions'),
        apiFetch('/api/v1/os/companies'),
        apiFetch('/api/v1/os/tasks'),
        apiFetch('/api/v1/os/autopilot/objectives'),
        apiFetch('/api/v1/os/integrations'),
        apiFetch('/api/v1/os/analytics'),
        apiFetch('/api/v1/analyst/olap').catch(() => null),
        apiFetch('/api/v1/retain/checkin').catch(() => null),
        apiFetch('/api/v1/playbooks').catch(() => []),
        apiFetch('/api/v1/pulse/ceo-weekly-digest').catch(() => null),
        apiFetch('/api/v1/developer/api-keys').catch(() => []),
        apiFetch('/api/v1/developer/webhooks').catch(() => []),
        apiFetch('/api/v1/auth/sso/config').catch(() => null),
        apiFetch('/api/v1/os/token-watchdog').catch(() => null),
      ]);

      setSandboxMode(Boolean(sum?.staging_isolated));
      setLeads(ld);
      setCases(cs);
      if (Array.isArray(cb?.providers) && cb.providers.length) setCircuits(cb.providers);
      setXrayLogs(xr);
      setProspects(pr);
      setWorkflows(wf);
      setBookingLinks(bk);
      setQuarantineLogs(qr);
      setSuppressions(sup);
      setCompanies(comp);
      setTasks(tsk);
      setObjectives(obj);
      setIntegrations(intg);
      setAnalytics(anl);
      if (olap) setOlapData(olap);
      if (chk) setLifecycleCheckin(chk);
      if (Array.isArray(pb)) setPlaybooks(pb);
      if (dig) setCeoDigest(dig);
      if (Array.isArray(keys)) setApiKeys(keys);
      if (Array.isArray(hooks)) setOutboundWebhooks(hooks);
      if (sso) setSsoConfig(sso);
      if (wd) setTokenWatchdog(wd);

      if (selectedLead) {
        const ref = ld.find((x: any) => x.id === selectedLead.id);
        if (ref) setSelectedLead(ref);
      }
    } catch {
      setOnboardingChecked(true);
    }
  }

  useEffect(() => {
    refreshAll(roleView);
  }, [roleView]);

  // Keyboard shortcuts: Cmd+K, J/K glide, H = 2h Human Takeover, A = Approve
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setCmdOpen((v) => !v);
        return;
      }
      if (e.key === 'Escape') {
        setCmdOpen(false);
        setSelectedLead(null);
        setSelectedEngine(null);
        return;
      }
      const tag = (e.target as HTMLElement)?.tagName?.toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || !leads.length) return;
      const key = e.key.toLowerCase();
      if (key === 'j' || key === 'k') {
        e.preventDefault();
        const idx = selectedLead ? leads.findIndex((l) => l.id === selectedLead.id) : -1;
        const nextIdx = key === 'j' ? Math.min(leads.length - 1, idx + 1) : Math.max(0, idx - 1);
        setSelectedEngine(null);
        setSelectedLead(leads[nextIdx]);
      } else if (key === 'h' && selectedLead) {
        e.preventDefault();
        triggerHumanTakeover(selectedLead.id);
      } else if (key === 'a' && selectedLead) {
        e.preventDefault();
        triggerApproveLead(selectedLead.id);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [leads, selectedLead]);

  const totalPipelineValue = leads.reduce((acc, l) => acc + Number(l.estimated_value || 0), 0);
  const avgBantScore = leads.length
    ? Math.round((leads.reduce((acc, l) => acc + Number(l.bant_score || 0), 0) / leads.length) * 10) / 10
    : 0;
  const rottingCount = leads.filter((l) => l.rotting_status === 'warning').length;
  const pendingApprovals =
    cases.filter((c) => c.status === 'pending_review').length +
    rottingCount +
    objectives.filter((o) => o.status === 'awaiting_approval').length;

  async function toggleStagingSandbox() {
    const res = await apiFetch('/api/v1/enterprise/staging-sandbox/toggle', { method: 'POST' });
    setSandboxMode(Boolean(res.staging_isolated));
    setStatusBanner(res.staging_isolated ? 'Switched to Quality Sandbox (Isolated).' : 'Switched to Production Live.');
  }

  async function createQuickLead(e: React.FormEvent) {
    e.preventDefault();
    if (!newLeadForm.name.trim()) return;
    await apiFetch('/api/v1/leads', {
      method: 'POST',
      body: JSON.stringify({
        name: newLeadForm.name,
        phone: newLeadForm.phone,
        email: newLeadForm.email,
        company: newLeadForm.company,
        sector_key: activeSector?.sector_key || 'dealership',
        stage: stages[0] || 'WhatsApp Inquiry',
        estimated_value: Number(newLeadForm.estimated_value) || 50000,
        notes: newLeadForm.notes,
      }),
    });
    setShowNewLead(false);
    setNewLeadForm({ name: '', phone: '', email: '', company: '', estimated_value: '250000', notes: '' });
    setStatusBanner('New record saved to pipeline.');
    refreshAll();
  }

  async function triggerHumanTakeover(leadId: string) {
    const res = await apiFetch(`/api/v1/leads/${leadId}/takeover`, { method: 'POST' });
    setStatusBanner(`2-Hour Human Takeover ON until ${res.human_takeover_until.slice(11, 16)} UTC.`);
    refreshAll();
  }

  async function triggerApproveLead(leadId: string) {
    await apiFetch(`/api/v1/leads/${leadId}/approve`, { method: 'POST' });
    setStatusBanner('Follow-up approved and record marked healthy.');
    refreshAll();
  }

  async function patchLeadInline(leadId: string, patch: any) {
    await apiFetch(`/api/v1/leads/${leadId}`, {
      method: 'PATCH',
      body: JSON.stringify(patch),
    });
    setIsEditingReceipt(false);
    setStatusBanner('Pipeline record updated.');
    refreshAll();
  }

  async function confirmReceipt(leadId: string, idx: number) {
    await apiFetch(`/api/v1/leads/${leadId}/evidence/${idx}/confirm`, { method: 'POST' });
    setStatusBanner('Evidence Receipt confirmed.');
    refreshAll();
  }

  async function submitQualify(leadId: string) {
    if (!inboundText.trim()) return;
    const res = await apiFetch(`/api/v1/leads/${leadId}/qualify`, {
      method: 'POST',
      body: JSON.stringify({ message: inboundText, language: 'en' }),
    });
    setQualifyResult(res);
    setInboundText('');
    refreshAll();
  }

  async function runCsvMigration() {
    try {
      const res = await apiFetch('/api/v1/leads/migrate-csv', {
        method: 'POST',
        body: JSON.stringify({ csv_text: csvText, sector_key: activeSector?.sector_key || 'dealership' }),
      });
      setStatusBanner(`Data Bridge imported ${res.imported_count} lead(s).`);
      setShowMigration(false);
      refreshAll();
    } catch (err: any) {
      setStatusBanner(err.message || 'CSV blocked by Aegis Shield.');
      refreshAll();
    }
  }

  async function downloadQr(fmt: 'png' | 'pdf') {
    const res = await fetch(`${getApiBase()}/api/v1/documents/qr-pamphlet/${fmt}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        business_name: activeSector?.sector_label || `${brand.name} Partner`,
        sector_label: activeSector?.sector_label || 'Business OS',
        headline: activeSector?.qr_headline || 'Scan to Connect & Book Instantly',
        booking_url: `${brand.bookingBaseUrl}/${activeSector?.sector_key || 'demo'}`,
      }),
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${brand.name.toLowerCase()}-qr-${fmt}.${fmt}`;
    a.click();
    URL.revokeObjectURL(url);
  }

  async function askCopilot() {
    const q = cmdQuery.trim();
    if (!q) return;
    try {
      const res = await apiFetch('/api/v1/enterprise/copilot', {
        method: 'POST',
        body: JSON.stringify({ question: q }),
      });
      setCopilotAnswer(res.answer || 'Done.');
    } catch {
      setCopilotAnswer('Revenue Command temporarily unavailable.');
    }
  }

  // Mandatory Sector Onboarding Gate
  if (onboardingChecked && !sectorLocked) {
    return (
      <div style={{ minHeight: '100vh', background: 'var(--bg-canvas)', padding: '32px 16px' }}>
        <div className="container" style={{ maxWidth: 1000 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 18 }}>
            <Link href="/" className="brand">
              <BrandLogo size={32} />
            </Link>
            <Link href="/" className="btn btn-secondary btn-sm">
              <ArrowLeft size={14} /> Back to Website
            </Link>
          </div>
          <div className="evidence-box" style={{ marginBottom: 18, borderLeftColor: 'var(--indigo)' }}>
            <strong>Sector Architect Setup Required:</strong> Lock your industry blueprint to unlock the 16-module workspace.
          </div>
          <SectorOnboardingBot
            mode="fullscreen"
            onConfirmed={(cfg) => {
              setActiveSector(cfg);
              if (Array.isArray(cfg?.stages)) setStages(cfg.stages);
              setSectorLocked(true);
              refreshAll();
            }}
          />
        </div>
      </div>
    );
  }

  const sidebarGroups: Array<{
    section: string;
    items: Array<{ id: WorkspaceModuleId; label: string; icon: React.ReactNode; badge?: number }>;
  }> = [
    {
      section: 'Core',
      items: [
        { id: 'command', label: 'Command Centre', icon: <LayoutDashboard size={16} /> },
        { id: 'autopilot', label: 'AI Autopilot', icon: <Cpu size={16} />, badge: objectives.filter((o) => o.status === 'awaiting_approval').length },
      ],
    },
    {
      section: 'Revenue CRM',
      items: [
        { id: 'discovery', label: 'Lead Discovery', icon: <Compass size={16} /> },
        { id: 'intelligence', label: 'Lead Intelligence', icon: <Sparkles size={16} /> },
        { id: 'contacts', label: 'Leads & Contacts', icon: <Users size={16} />, badge: leads.length },
        { id: 'companies', label: 'Companies', icon: <Building2 size={16} /> },
        { id: 'pipeline', label: 'Sales Pipeline', icon: <Kanban size={16} /> },
        { id: 'opportunities', label: 'Opportunities', icon: <Briefcase size={16} /> },
      ],
    },
    {
      section: 'Autonomous Ops',
      items: [
        { id: 'conversations', label: 'Conversations', icon: <Inbox size={16} /> },
        { id: 'campaigns', label: 'Campaigns & QR', icon: <Megaphone size={16} /> },
        { id: 'workflows', label: 'Workflow Studio', icon: <GitBranch size={16} /> },
        { id: 'agents', label: '12 AI Agents', icon: <Bot size={16} /> },
        { id: 'tasks', label: 'Tasks & Calendar', icon: <CalendarClock size={16} /> },
      ],
    },
    {
      section: 'Intelligence & System',
      items: [
        { id: 'bi', label: 'Business Intelligence', icon: <LineChart size={16} /> },
        { id: 'analytics', label: 'Analytics & Reports', icon: <BarChart3 size={16} /> },
        { id: 'settings', label: 'Integrations & Settings', icon: <Settings size={16} /> },
      ],
    },
  ];

  const allFlatItems = sidebarGroups.flatMap((g) => g.items);
  const currentModuleTitle = allFlatItems.find((i) => i.id === activeView)?.label || 'Command Centre';
  async function generateLeadDraft(leadId: string, channel: 'email' | 'whatsapp') {
    setDraftLoading(true);
    try {
      const res = await apiFetch(`/api/v1/leads/${leadId}/compose-draft`, {
        method: 'POST',
        body: JSON.stringify({ channel }),
      });
      setDraftSubject(res.subject || '');
      setDraftBody(res.body || '');
      setDraftUrl(res.dynamic_booking_url || '');
    } catch {
      const l = leads.find((x) => x.id === leadId) || selectedLead;
      const slug = String(l?.stage || 'active').toLowerCase().replace(/[^a-z0-9]+/g, '-');
      const link = `https://profibuis.app/book/ws_demo?lead=${leadId}&stage=${slug}&utm_source=${channel}`;
      setDraftUrl(link);
      setDraftSubject(`Next steps for ${l?.name || 'Client'} — ${l?.stage || 'Active'}`);
      setDraftBody(`Hi ${l?.name || 'there'},\n\nYour verified catalog estimate is ready. Book your preferred slot directly: ${link}`);
    } finally {
      setDraftLoading(false);
    }
  }

  async function loadLeadAudit(leadId: string) {
    setAuditLoading(true);
    try {
      const res = await apiFetch(`/api/v1/leads/${leadId}/audit`);
      setLeadAuditLogs(Array.isArray(res.history) ? res.history : []);
    } catch {
      setLeadAuditLogs([]);
    } finally {
      setAuditLoading(false);
    }
  }

  const inboxLead = selectedLead || leads[0];
  const allBoardStages = [...stages, ...(leads.some((l) => !stages.includes(l.stage)) ? ['Other Active'] : [])];

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', background: 'var(--bg-canvas)' }}>
      {/* COMPACT DEDICATED OS TOP BAR (ZERO WEBSITE NAVBAR) */}
      <header
        style={{
          minHeight: 58,
          background: 'var(--bg-surface)',
          borderBottom: '1px solid var(--border-hairline)',
          padding: '8px 16px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: 10,
          position: 'sticky',
          top: 0,
          zIndex: 45,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, minWidth: 0 }}>
          <Link href="/" className="brand" style={{ fontSize: 16 }}>
            <BrandLogo size={30} />
          </Link>
          <span className="pill pill-indigo" style={{ maxWidth: 240, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
            <Lock size={11} /> {activeSector?.sector_label || 'Automobile Dealership'}
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => setCmdOpen(true)} title="Quick Command (Ctrl+K)">
            <Command size={13} /> Cmd+K
          </button>

          <button
            type="button"
            className={`pill ${sandboxMode ? 'pill-amber' : 'pill-emerald'}`}
            style={{ border: '1px solid var(--border-hairline)', cursor: 'pointer' }}
            onClick={toggleStagingSandbox}
          >
            <span className="pill-dot" />
            {sandboxMode ? 'Sandbox Mode' : 'Production Live'}
          </button>

          <button type="button" className="btn btn-primary btn-sm" onClick={() => setShowNewLead(true)}>
            <Plus size={14} /> New Lead
          </button>

          <button
            type="button"
            className={`btn btn-sm ${roleView === 'rep' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setRoleView((r) => (r === 'owner' ? 'rep' : 'owner'))}
          >
            {roleView === 'rep' ? <Lock size={13} /> : <Unlock size={13} />}
            {roleView === 'rep' ? 'Rep (Masked)' : 'Owner'}
          </button>

          <button type="button" className="btn btn-secondary btn-sm" onClick={() => setActiveView('autopilot')} title="Approvals Queue">
            <Bell size={14} /> {pendingApprovals}
          </button>

          <span className="avatar-circle" title="Ashwin G • Founder & CEO">AG</span>
        </div>
      </header>

      {/* FULL-SCREEN 16-MODULE BUSINESS OS SHELL */}
      <div className="workspace-shell" style={{ flex: 1 }}>
        <aside className={`left-rail ${railCollapsed ? 'collapsed' : ''}`} aria-label="16-Module Business OS Navigation">
          <div className="rail-header-row" style={{ display: 'flex', justifyContent: railCollapsed ? 'center' : 'space-between', alignItems: 'center', padding: '4px 8px 8px' }}>
            {!railCollapsed && (
              <span style={{ fontSize: 11, fontWeight: 700, color: 'var(--ink-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                16 Modules
              </span>
            )}
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              style={{ padding: '4px 7px' }}
              onClick={() => setRailCollapsed((c) => !c)}
              aria-label="Toggle Left Rail"
            >
              {railCollapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
            </button>
          </div>

          <div className="rail-nav-group" style={{ display: 'grid', gap: 2 }}>
            {sidebarGroups.map((grp) => (
              <React.Fragment key={grp.section}>
                {!railCollapsed && <div className="rail-section-label">{grp.section}</div>}
                {grp.items.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    className={`rail-item ${activeView === item.id ? 'active' : ''}`}
                    onClick={() => setActiveView(item.id)}
                    title={item.label}
                    style={{ justifyContent: railCollapsed ? 'center' : 'space-between' }}
                  >
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 9 }}>
                      <span style={{ flexShrink: 0, display: 'inline-flex' }}>{item.icon}</span>
                      {!railCollapsed && <span>{item.label}</span>}
                    </span>
                    {!railCollapsed && item.badge !== undefined && item.badge > 0 && (
                      <span className="mono" style={{ fontSize: 10.5, background: 'var(--indigo-soft)', color: 'var(--indigo)', padding: '1px 6px', borderRadius: 999 }}>
                        {item.badge}
                      </span>
                    )}
                  </button>
                ))}
              </React.Fragment>
            ))}
          </div>

          <div className="rail-footer-group" style={{ marginTop: 'auto', paddingTop: 12, borderTop: '1px solid var(--border-hairline)', display: 'grid', gap: 4 }}>
            <button type="button" className="rail-item" onClick={() => setShowMigration(true)}>
              <FileSpreadsheet size={15} />
              {!railCollapsed && <span>CSV Migration</span>}
            </button>
            <Link href="/" className="rail-item">
              <ArrowLeft size={15} />
              {!railCollapsed && <span>Public Website</span>}
            </Link>
          </div>
        </aside>

        {/* FULL-HEIGHT ACTIVE MODULE CANVAS */}
        <main className="workspace-main">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 18 }}>
            <h1 style={{ margin: 0, fontSize: 21 }}>{currentModuleTitle}</h1>
            {statusBanner && (
              <span className="pill pill-emerald">
                <CheckCircle2 size={13} /> {statusBanner}
              </span>
            )}
          </div>

          {/* 1. COMMAND CENTRE */}
          {activeView === 'command' && (
            <div style={{ display: 'grid', gap: 20 }}>
              {showQuickStart && (
                <div
                  className="spatial-stage"
                  style={{
                    padding: '18px 22px',
                    borderColor: 'var(--border-strong)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 14 }}>
                    <div className="pill-group">
                      <span className="eyebrow" style={{ margin: 0 }}>
                        <Sparkles size={13} /> Quick-Start Executive Checklist
                      </span>
                      <span className="pill pill-emerald mono">
                        {Object.values(quickStartDone).filter(Boolean).length}/3 Explored
                      </span>
                    </div>
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => setShowQuickStart(false)}
                      aria-label="Dismiss Quick-Start Checklist"
                    >
                      <X size={13} /> Dismiss
                    </button>
                  </div>

                  <div className="grid-3" style={{ gap: 12 }}>
                    <button
                      type="button"
                      className="card card-sm card-hover"
                      style={{
                        padding: '12px 14px',
                        textAlign: 'left',
                        cursor: 'pointer',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        gap: 10,
                        borderColor: quickStartDone.receipt ? 'var(--emerald)' : 'var(--border-hairline)',
                      }}
                      onClick={() => {
                        const target = leads.find((l) => /Arjun/i.test(l.name)) || leads[0];
                        setQuickStartDone((s) => ({ ...s, receipt: true }));
                        if (target) {
                          setSelectedEngine(null);
                          setSelectedLead(target);
                          setPeekTab('evidence');
                        }
                        setActiveView('pipeline');
                      }}
                    >
                      <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--ink-primary)' }}>
                        1. Inspect Arjun Mehta&apos;s Evidence Receipt
                      </span>
                      <span className={`pill ${quickStartDone.receipt ? 'pill-emerald' : 'pill-indigo'}`}>
                        {quickStartDone.receipt ? <CheckCircle2 size={12} /> : <ChevronRight size={13} />}
                      </span>
                    </button>

                    <button
                      type="button"
                      className="card card-sm card-hover"
                      style={{
                        padding: '12px 14px',
                        textAlign: 'left',
                        cursor: 'pointer',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        gap: 10,
                        borderColor: quickStartDone.takeover ? 'var(--emerald)' : 'var(--border-hairline)',
                      }}
                      onClick={() => {
                        const target = leads.find((l) => /Arjun/i.test(l.name)) || leads[0];
                        setQuickStartDone((s) => ({ ...s, takeover: true }));
                        if (target) setSelectedLead(target);
                        setActiveView('conversations');
                      }}
                    >
                      <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--ink-primary)' }}>
                        2. Test 2-Hour Human Takeover in Conversations
                      </span>
                      <span className={`pill ${quickStartDone.takeover ? 'pill-emerald' : 'pill-amber'}`}>
                        {quickStartDone.takeover ? <CheckCircle2 size={12} /> : <ChevronRight size={13} />}
                      </span>
                    </button>

                    <button
                      type="button"
                      className="card card-sm card-hover"
                      style={{
                        padding: '12px 14px',
                        textAlign: 'left',
                        cursor: 'pointer',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        gap: 10,
                        borderColor: quickStartDone.qr ? 'var(--emerald)' : 'var(--border-hairline)',
                      }}
                      onClick={() => {
                        setQuickStartDone((s) => ({ ...s, qr: true }));
                        setActiveView('campaigns');
                      }}
                    >
                      <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--ink-primary)' }}>
                        3. Generate a QR Flyer in Campaigns &amp; QR
                      </span>
                      <span className={`pill ${quickStartDone.qr ? 'pill-emerald' : 'pill-sky'}`}>
                        {quickStartDone.qr ? <CheckCircle2 size={12} /> : <ChevronRight size={13} />}
                      </span>
                    </button>
                  </div>
                </div>
              )}

              <div className="grid-2" style={{ gap: 16 }}>
                <div className="card card-sm">
                  <div className="eyebrow"><Sparkles size={13} /> Profibuis Retain™ • 2-Hour White-Glove Check-In</div>
                  <p style={{ fontSize: 13, marginBottom: 12 }}>
                    {lifecycleCheckin?.two_hour_checkin?.message ||
                      'Welcome to Profibuis! Need 1-click help importing messy legacy spreadsheets with Profibuis Bridge™?'}
                  </p>
                  <button type="button" className="btn btn-secondary btn-sm" onClick={() => setShowMigration(true)}>
                    <FileSpreadsheet size={13} /> Launch 1-Click CSV Migration
                  </button>
                </div>

                <div className="card card-sm">
                  <div className="eyebrow"><Activity size={13} /> Profibuis Pulse™ • Day-10 Executive CSAT Pulse</div>
                  <p style={{ fontSize: 12.5, marginBottom: 10 }}>
                    Rate your team&apos;s experience (5★ unlocks partner showcase; ≤3★ triggers immediate Founder escalation):
                  </p>
                  <div className="pill-group" style={{ marginBottom: csatReply ? 10 : 0 }}>
                    {[1, 2, 3, 4, 5].map((star) => (
                      <button
                        key={star}
                        type="button"
                        className={`btn btn-sm ${csatReply?.rating === star ? 'btn-primary' : 'btn-secondary'}`}
                        onClick={async () => {
                          const res = await apiFetch('/api/v1/retain/csat', {
                            method: 'POST',
                            body: JSON.stringify({
                              rating: star,
                              comment: star <= 3 ? 'Need priority walkthrough with founder' : 'Seamless automation performance',
                            }),
                          });
                          setCsatReply(res);
                          refreshAll();
                        }}
                      >
                        {star} ★
                      </button>
                    ))}
                  </div>
                  {csatReply && (
                    <div
                      className="evidence-box"
                      style={{
                        fontSize: 12.5,
                        borderLeftColor: csatReply.founder_alert_triggered ? 'var(--rose)' : 'var(--emerald)',
                      }}
                    >
                      {csatReply.message}
                    </div>
                  )}
                </div>
              </div>

              <div className="grid-4">
                {[
                  {
                    label: 'Total Pipeline Value',
                    val: formatMoney(totalPipelineValue, 'INR'),
                    pill: 'pill-emerald',
                    sub: `${leads.length} verified records`,
                    pts: 'M2 18 L14 14 L26 15 L38 8 L54 3',
                    color: 'var(--emerald)',
                  },
                  {
                    label: 'Qualified Leads & Avg BANT',
                    val: `${leads.length} • ${avgBantScore}/100`,
                    pill: 'pill-indigo',
                    sub: '1.4s median reply',
                    pts: 'M2 16 L14 15 L26 10 L38 9 L54 4',
                    color: 'var(--indigo)',
                  },
                  {
                    label: 'Pending Approvals & Decay',
                    val: `${pendingApprovals}`,
                    pill: 'pill-amber',
                    sub: `${rottingCount} rotting deal alert`,
                    pts: 'M2 6 L14 9 L26 11 L38 14 L54 16',
                    color: 'var(--amber)',
                  },
                  {
                    label: 'Aegis Shield Probes Blocked',
                    val: `${quarantineLogs.length}`,
                    pill: 'pill-rose',
                    sub: 'Zero-Trust Active',
                    pts: 'M2 14 L14 14 L26 12 L38 15 L54 12',
                    color: 'var(--rose)',
                  },
                ].map((kpi) => (
                  <div key={kpi.label} className="card card-sm card-hover">
                    <div style={{ fontSize: 12, color: 'var(--ink-muted)', fontWeight: 600 }}>{kpi.label}</div>
                    <div className="mono" style={{ fontSize: 22, fontWeight: 800, margin: '6px 0' }}>{kpi.val}</div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span className={`pill ${kpi.pill}`}>{kpi.sub}</span>
                      <svg width="56" height="22" viewBox="0 0 56 22" fill="none">
                        <path d={kpi.pts} style={{ stroke: kpi.color }} strokeWidth="2.2" strokeLinecap="round" />
                      </svg>
                    </div>
                  </div>
                ))}
              </div>

              <div className="grid-2">
                <div className="card">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                    <div>
                      <div className="eyebrow" style={{ marginBottom: 2 }}>Revenue Velocity Trajectory</div>
                      <h3 style={{ margin: 0, fontSize: 16 }}>Pipeline Growth &amp; Verified Value</h3>
                    </div>
                    <span className="pill pill-emerald mono">{formatMoney(totalPipelineValue, 'INR')}</span>
                  </div>
                  <svg viewBox="0 0 460 156" style={{ width: '100%', height: 'auto', display: 'block' }} role="img" aria-label="Pipeline Velocity Area Chart">
                    <defs>
                      <linearGradient id="areaFillDash" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#6366F1" stopOpacity="0.34" />
                        <stop offset="55%" stopColor="#0EA5E9" stopOpacity="0.12" />
                        <stop offset="100%" stopColor="#4F46E5" stopOpacity="0.0" />
                      </linearGradient>
                      <linearGradient id="strokeLineDash" x1="0" y1="0" x2="1" y2="0">
                        <stop offset="0%" stopColor="#4F46E5" />
                        <stop offset="65%" stopColor="#0EA5E9" />
                        <stop offset="100%" stopColor="#10B981" />
                      </linearGradient>
                    </defs>
                    <line x1="20" y1="30" x2="440" y2="30" stroke="var(--border-hairline)" strokeWidth="1" strokeDasharray="4 4" />
                    <line x1="20" y1="75" x2="440" y2="75" stroke="var(--border-hairline)" strokeWidth="1" strokeDasharray="4 4" />
                    <line x1="20" y1="120" x2="440" y2="120" stroke="var(--border-strong)" strokeWidth="1" />
                    <path d="M 20 110 C 80 105, 110 88, 160 82 C 210 76, 250 56, 300 50 C 350 44, 395 34, 440 24 L 440 120 L 20 120 Z" fill="url(#areaFillDash)" />
                    <path d="M 20 110 C 80 105, 110 88, 160 82 C 210 76, 250 56, 300 50 C 350 44, 395 34, 440 24" fill="none" stroke="url(#strokeLineDash)" strokeWidth="3" strokeLinecap="round" />
                    {[
                      [20, 110, 'Mon'],
                      [160, 82, 'Wed'],
                      [300, 50, 'Fri'],
                      [440, 24, 'Today'],
                    ].map(([cx, cy, lbl], idx) => (
                      <g key={String(lbl)}>
                        {idx === 3 && <circle cx={Number(cx)} cy={Number(cy)} r="8" fill="#10B981" fillOpacity="0.22" />}
                        <circle cx={Number(cx)} cy={Number(cy)} r="4.5" fill="var(--bg-surface)" stroke={idx === 3 ? '#10B981' : 'var(--indigo)'} strokeWidth="2.5" />
                        <text x={Number(cx)} y="140" fontSize="10.5" fill="var(--ink-muted)" textAnchor="middle" fontFamily="Inter, sans-serif">
                          {lbl}
                        </text>
                      </g>
                    ))}
                  </svg>
                </div>

                <div className="card">
                  <div className="eyebrow">Stage Distribution (Exact Record Counts)</div>
                  <div style={{ display: 'grid', gap: 11 }}>
                    {allBoardStages.map((st, idx) => {
                      const count =
                        st === 'Other Active'
                          ? leads.filter((l) => !stages.includes(l.stage)).length
                          : leads.filter((l) => l.stage === st).length;
                      const pct = leads.length ? Math.round((count / leads.length) * 100) : 0;
                      return (
                        <div key={st}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12.5, marginBottom: 4 }}>
                            <span><strong>{idx + 1}. {st}</strong></span>
                            <span className="mono">{count} lead(s) ({pct}%)</span>
                          </div>
                          <div style={{ height: 10, borderRadius: 999, background: 'var(--bg-subtle)', overflow: 'hidden' }}>
                            <div style={{ width: `${Math.max(4, pct)}%`, height: '100%', background: st === 'Other Active' ? 'var(--amber)' : 'var(--indigo)', borderRadius: 999 }} />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>

              <div className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                  <div className="eyebrow" style={{ margin: 0 }}>
                    <Activity size={13} /> System Health &amp; Multi-Provider AI Continuity
                  </div>
                  <span className="pill pill-emerald">All 5 Tiers Ready</span>
                </div>
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Failover Order</th>
                        <th>AI Provider</th>
                        <th>Routing Profile</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {circuits.map((c) => (
                        <tr key={c.provider}>
                          <td className="mono">#{c.priority}</td>
                          <td><strong>{c.provider}</strong></td>
                          <td style={{ fontSize: 12.5, color: 'var(--ink-secondary)' }}>
                            {c.provider === 'Local Fallback' ? 'Deterministic Grounded Engine' : 'Zero-Cost Cloud Inference'}
                          </td>
                          <td>
                            <span className={`pill ${c.circuit_state === 'CLOSED' ? 'pill-emerald' : 'pill-amber'}`}>
                              <span className="pill-dot" /> {c.status_label || (c.circuit_state === 'CLOSED' ? 'Operational' : 'Cooling Down')}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* 2. AI AUTOPILOT */}
          {activeView === 'autopilot' && (
            <AutopilotModule objectives={objectives} onRefresh={refreshAll} onBanner={setStatusBanner} />
          )}

          {/* 3. LEAD DISCOVERY */}
          {activeView === 'discovery' && (
            <LeadDiscoveryModule
              prospects={prospects}
              activeSectorLabel={activeSector?.sector_label || 'Automobile Dealership'}
              onRefresh={refreshAll}
              onBanner={setStatusBanner}
            />
          )}

          {/* 4. LEAD INTELLIGENCE */}
          {activeView === 'intelligence' && (
            <LeadIntelligenceModule
              leads={leads}
              onSelectLead={(l) => {
                setSelectedEngine(null);
                setSelectedLead(l);
              }}
              onRefresh={refreshAll}
              onBanner={setStatusBanner}
            />
          )}

          {/* 5. LEADS & CONTACTS (GRID + 360 TIMELINE) */}
          {activeView === 'contacts' && (
            <div style={{ display: 'grid', gap: 16 }}>
              <div style={{ display: 'flex', gap: 8 }}>
                <button type="button" className={`btn btn-sm ${contactsTab === 'grid' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setContactsTab('grid')}>
                  Spreadsheet Grid
                </button>
                <button type="button" className={`btn btn-sm ${contactsTab === 'timeline' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setContactsTab('timeline')}>
                  Customer 360 Timeline
                </button>
              </div>

              {contactsTab === 'grid' ? (
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Lead &amp; Company</th>
                        <th>Phone / Email</th>
                        <th>Inline Stage</th>
                        <th>Value (Inline)</th>
                        <th>BANT</th>
                        <th>Owner / Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {leads.map((lead) => (
                        <tr key={lead.id} className={selectedLead?.id === lead.id ? 'selected-row' : ''}>
                          <td style={{ cursor: 'pointer' }} onClick={() => { setSelectedEngine(null); setSelectedLead(lead); }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 9 }}>
                              <span className="avatar-circle">{initials(lead.name)}</span>
                              <div>
                                <strong>{lead.name}</strong>
                                <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>{lead.company}</div>
                              </div>
                            </div>
                          </td>
                          <td className="mono" style={{ fontSize: 12 }}>
                            <div>{lead.phone}</div>
                            <div>{lead.email}</div>
                          </td>
                          <td>
                            <select
                              aria-label={`Stage for ${lead.name}`}
                              className="select"
                              style={{ padding: '5px 8px', fontSize: 12 }}
                              value={lead.stage}
                              onChange={(e) => patchLeadInline(lead.id, { stage: e.target.value })}
                            >
                              {[...new Set([...stages, lead.stage])].map((s) => (
                                <option key={s} value={s}>{s}</option>
                              ))}
                            </select>
                          </td>
                          <td>
                            <input
                              aria-label={`Estimated value for ${lead.name}`}
                              type="number"
                              className="input mono"
                              style={{ width: 120, padding: '5px 8px', fontSize: 12 }}
                              defaultValue={lead.estimated_value}
                              onBlur={(e) => {
                                const v = Number(e.target.value);
                                if (!Number.isNaN(v) && v !== lead.estimated_value) {
                                  patchLeadInline(lead.id, { estimated_value: v });
                                }
                              }}
                            />
                          </td>
                          <td><BantRing score={Number(lead.bant_score || 0)} /></td>
                          <td>
                            <div style={{ fontSize: 12 }}>{lead.assigned_owner}</div>
                            {lead.pii_masked ? <span className="pill pill-rose">Masked</span> : <span className="pill pill-emerald">{lead.rotting_status}</span>}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <div className="card">
                  <div style={{ display: 'grid', gap: 10 }}>
                    {leads.map((l) => (
                      <div key={l.id} className="evidence-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                          <span className="avatar-circle">{initials(l.name)}</span>
                          <div>
                            <strong>{l.name}</strong> ({l.source_channel}) &mdash; {l.notes}
                            <div style={{ fontSize: 12, color: 'var(--ink-muted)', marginTop: 2 }}>
                              Stage: <strong>{l.stage}</strong>
                            </div>
                          </div>
                        </div>
                        <button type="button" className="btn btn-secondary btn-sm" onClick={() => { setSelectedEngine(null); setSelectedLead(l); }}>
                          Open 480px Drawer
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* 6. COMPANIES */}
          {activeView === 'companies' && (
            <CompaniesModule companies={companies} onRefresh={refreshAll} onBanner={setStatusBanner} />
          )}

          {/* 7. SALES PIPELINE (DRAG-AND-DROP KANBAN) */}
          {activeView === 'pipeline' && (
            <div style={{ display: 'grid', gap: 14 }}>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                <span className="pill pill-indigo">Drag cards between stages</span>
                <span className="pill pill-amber">H = 2h Human Takeover</span>
                <span className="pill pill-emerald">A = Approve</span>
              </div>
              <div className="kanban-board">
                {allBoardStages.map((stage) => {
                  const colLeads =
                    stage === 'Other Active'
                      ? leads.filter((l) => !stages.includes(l.stage))
                      : leads.filter((l) => l.stage === stage);
                  const colSum = colLeads.reduce((acc, item) => acc + Number(item.estimated_value || 0), 0);
                  return (
                    <div
                      key={stage}
                      className="kanban-col"
                      onDragOver={(e) => e.preventDefault()}
                      onDrop={() => {
                        if (dragLeadId && stage !== 'Other Active') {
                          patchLeadInline(dragLeadId, { stage });
                          setDragLeadId(null);
                        }
                      }}
                    >
                      <div style={{ borderBottom: '1px solid var(--border-hairline)', paddingBottom: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <strong style={{ fontSize: 13 }}>{stage}</strong>
                          <span className="mono" style={{ fontSize: 11.5, background: 'var(--bg-surface)', padding: '1px 7px', borderRadius: 999, border: '1px solid var(--border-hairline)' }}>
                            {colLeads.length}
                          </span>
                        </div>
                        <div className="mono" style={{ fontSize: 11.5, color: 'var(--ink-muted)', marginTop: 2 }}>
                          {formatMoney(colSum, 'INR')}
                        </div>
                      </div>

                      {colLeads.map((lead) => (
                        <div
                          key={lead.id}
                          draggable
                          onDragStart={() => setDragLeadId(lead.id)}
                          className={`kanban-card card-hover ${selectedLead?.id === lead.id ? 'active' : ''}`}
                          onClick={() => {
                            setSelectedEngine(null);
                            setSelectedLead(lead);
                            setEditingLeadValue(String(lead.estimated_value));
                          }}
                        >
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 6, marginBottom: 6 }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 7 }}>
                              <span className="avatar-circle">{initials(lead.name)}</span>
                              <div>
                                <strong style={{ fontSize: 13, display: 'block', lineHeight: 1.2 }}>{lead.name}</strong>
                                <span style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>{lead.company || lead.sector_key}</span>
                              </div>
                            </div>
                            <BantRing score={Number(lead.bant_score || 0)} />
                          </div>

                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 12, marginTop: 6 }}>
                            <span className="evidence-trigger mono">{formatMoney(lead.estimated_value, lead.currency)}</span>
                            {lead.human_takeover_until ? (
                              <span className="pill pill-amber">2h Human</span>
                            ) : lead.rotting_status === 'warning' ? (
                              <span className="pill pill-rose">SLA Decay</span>
                            ) : (
                              <span className="pill pill-emerald">Healthy</span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* 8. OPPORTUNITIES */}
          {activeView === 'opportunities' && (
            <OpportunitiesModule cases={cases} leads={leads} onRefresh={refreshAll} onBanner={setStatusBanner} />
          )}

          {/* 9. CONVERSATIONS (UNIFIED INBOX + 2H HUMAN TAKEOVER) */}
          {activeView === 'conversations' && (
            <div className="split-inbox">
              <div className="card card-sm" style={{ display: 'grid', gap: 8, alignContent: 'start' }}>
                <div className="eyebrow">Active Threads ({leads.length})</div>
                {leads.map((l) => (
                  <button
                    key={l.id}
                    type="button"
                    className={`rail-item ${inboxLead?.id === l.id ? 'active' : ''}`}
                    style={{ border: '1px solid var(--border-hairline)', justifyContent: 'space-between' }}
                    onClick={() => setSelectedLead(l)}
                  >
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                      <span className="avatar-circle">{initials(l.name)}</span>
                      <span>
                        <strong style={{ display: 'block', fontSize: 13 }}>{l.name}</strong>
                        <span style={{ fontSize: 11, color: 'var(--ink-muted)' }}>{l.source_channel}</span>
                      </span>
                    </span>
                    <BantRing score={Number(l.bant_score || 0)} />
                  </button>
                ))}
              </div>

              <div className="card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 14 }}>
                  <div>
                    <div className="eyebrow">Unified WhatsApp, Email &amp; Web Inbox</div>
                    <h3 style={{ margin: 0 }}>{inboxLead?.name || 'Select a Contact'}</h3>
                  </div>
                  {inboxLead && (
                    <button
                      type="button"
                      className={`btn btn-sm ${inboxLead.human_takeover_until ? 'takeover-glow' : 'btn-secondary'}`}
                      onClick={() => triggerHumanTakeover(inboxLead.id)}
                    >
                      <PauseCircle size={14} />
                      {inboxLead.human_takeover_until ? '2-Hour Human Takeover ACTIVE' : 'Activate 2-Hour Human Takeover'}
                    </button>
                  )}
                </div>

                {inboxLead && (
                  <div style={{ display: 'grid', gap: 10 }}>
                    <textarea
                      className="textarea"
                      rows={3}
                      placeholder="Simulate inbound WhatsApp/Email buyer message or type a consultative test..."
                      value={inboundText}
                      onChange={(e) => setInboundText(e.target.value)}
                    />
                    <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                      <button type="button" className="btn btn-primary btn-sm" onClick={() => submitQualify(inboxLead.id)}>
                        <Send size={14} /> Run Sub-2s Sales Concierge Reply
                      </button>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={async () => {
                          await apiFetch('/api/v1/leads/webhook/chennai-south', {
                            method: 'POST',
                            body: JSON.stringify({
                              name: 'Vikramaditya S',
                              phone: '+919840771122',
                              company: 'Southern Fleet',
                              estimated_value: 2150000,
                              message: 'Need instant quote & booking this Saturday.',
                            }),
                          });
                          setStatusBanner('Inbound webhook lead captured cleanly.');
                          refreshAll();
                        }}
                      >
                        <Webhook size={14} /> Simulate Inbound Channel Lead
                      </button>
                    </div>
                    {qualifyResult && (
                      <div className="evidence-box">
                        <strong>Sales Concierge:</strong> {qualifyResult.reply}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* 10. CAMPAIGNS & QR STUDIO */}
          {activeView === 'campaigns' && (
            <CampaignsModule
              prospects={prospects}
              activeSector={activeSector}
              onDownloadQr={downloadQr}
              onRefresh={refreshAll}
              onBanner={setStatusBanner}
            />
          )}

          {/* 11. VISUAL WORKFLOW STUDIO */}
          {activeView === 'workflows' && (
            <div style={{ display: 'grid', gap: 20 }}>
              <LiveAgentChoreography compact />
              <WorkflowCanvas workflows={workflows} xrayLogs={xrayLogs} onRefresh={refreshAll} onBanner={setStatusBanner} />
            </div>
          )}

          {/* 12. 12 AI AGENTS */}
          {activeView === 'agents' && (
            <div style={{ display: 'grid', gap: 20 }}>
              <LiveAgentChoreography compact />
              <AgentConstellation
                onSelectAgent={(eng) => {
                  setSelectedLead(null);
                  setSelectedEngine(eng);
                }}
              />
            </div>
          )}

          {/* 13. TASKS & CALENDAR */}
          {activeView === 'tasks' && (
            <TasksCalendarModule tasks={tasks} bookingLinks={bookingLinks} onRefresh={refreshAll} onBanner={setStatusBanner} />
          )}

          {/* 14. BUSINESS INTELLIGENCE (PROFIBUIS ANALYST + DIGITAL TWIN) */}
          {activeView === 'bi' && (
            <BusinessIntelModule totalPipelineValue={totalPipelineValue} olapData={olapData} ceoDigest={ceoDigest} playbooks={playbooks} />
          )}

          {/* 15. ANALYTICS & REPORTS */}
          {activeView === 'analytics' && (
            <AnalyticsModule analytics={analytics} roleView={roleView} onBanner={setStatusBanner} />
          )}

          {/* 16. INTEGRATIONS & SETTINGS */}
          {activeView === 'settings' && (
            <IntegrationsSettingsModule
              integrations={integrations}
              quarantineLogs={quarantineLogs}
              suppressions={suppressions}
              apiKeys={apiKeys}
              outboundWebhooks={outboundWebhooks}
              ssoConfig={ssoConfig}
              tokenWatchdog={tokenWatchdog}
              onRefresh={refreshAll}
              onBanner={setStatusBanner}
            />
          )}
        </main>
      </div>

      {/* 480PX SLIDE-OVER PEEK DRAWER */}
      {(selectedLead || selectedEngine) && (
        <aside className="peek-drawer" aria-label="480px Slide-Over Peek Drawer">
          <div className="peek-header">
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <span className="avatar-circle" style={{ width: 38, height: 38, fontSize: 14 }}>
                {selectedLead ? initials(selectedLead.name) : brand.shortMark}
              </span>
              <div>
                <div style={{ fontWeight: 800, fontSize: 16 }}>
                  {selectedLead ? selectedLead.name : selectedEngine.product_engine || selectedEngine.codename}
                </div>
                <div style={{ fontSize: 12.5, color: 'var(--ink-muted)' }}>
                  {selectedLead
                    ? `${selectedLead.company || selectedLead.sector_key} • ${selectedLead.source_channel}`
                    : `${selectedEngine.category} • ${selectedEngine.role}`}
                </div>
              </div>
            </div>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => {
                setSelectedLead(null);
                setSelectedEngine(null);
              }}
              aria-label="Close Peek Drawer"
            >
              <X size={15} />
            </button>
          </div>

          <div className="peek-body">
            {selectedLead ? (
              <>
                <div>
                  <div style={{ fontSize: 11, fontWeight: 700, color: 'var(--ink-muted)', marginBottom: 6 }}>
                    PIPELINE STAGE STEPPER
                  </div>
                  <div className="stage-stepper">
                    {stages.map((st, idx) => {
                      const curIdx = stages.indexOf(selectedLead.stage);
                      const cls = st === selectedLead.stage ? 'current' : curIdx > idx ? 'done' : '';
                      return (
                        <button
                          key={st}
                          type="button"
                          className={`stage-step-btn ${cls}`}
                          onClick={() => patchLeadInline(selectedLead.id, { stage: st })}
                        >
                          {st}
                        </button>
                      );
                    })}
                  </div>
                </div>

                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                  <button
                    type="button"
                    className={`btn btn-sm ${selectedLead.human_takeover_until ? 'takeover-glow' : 'btn-secondary'}`}
                    onClick={() => triggerHumanTakeover(selectedLead.id)}
                  >
                    <PauseCircle size={14} /> 2-Hour Human Takeover
                  </button>
                  <button type="button" className="btn btn-primary btn-sm" onClick={() => triggerApproveLead(selectedLead.id)}>
                    <Check size={14} /> Approve (A)
                  </button>
                </div>

                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', borderBottom: '1px solid var(--border-hairline)', paddingBottom: 10 }}>
                  {[
                    ['evidence', 'Evidence Receipts'],
                    ['composer', 'AI Draft + Link'],
                    ['audit', 'Audit Diffs'],
                    ['overview', 'Contact & Access'],
                    ['messages', 'Notes & Qualify'],
                  ].map(([id, label]) => (
                    <button
                      key={id}
                      type="button"
                      className={`btn btn-sm ${peekTab === id ? 'btn-primary' : 'btn-secondary'}`}
                      style={{ padding: '5px 10px', fontSize: 12 }}
                      onClick={() => {
                        setPeekTab(id as any);
                        if (id === 'composer' && selectedLead) void generateLeadDraft(selectedLead.id, draftChannel);
                        if (id === 'audit' && selectedLead) void loadLeadAudit(selectedLead.id);
                      }}
                    >
                      {label}
                    </button>
                  ))}
                </div>

                {peekTab === 'overview' && (
                  <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                      <strong style={{ fontSize: 12.5 }}>Contact &amp; Aegis Shield Masking</strong>
                      {selectedLead.pii_masked && <span className="pill pill-rose">Masked</span>}
                    </div>
                    <div className="mono" style={{ fontSize: 12.5 }}>Phone: {selectedLead.phone}</div>
                    <div className="mono" style={{ fontSize: 12.5 }}>Email: {selectedLead.email}</div>
                    <div style={{ fontSize: 12.5, marginTop: 4 }}>Owner: {selectedLead.assigned_owner}</div>
                  </div>
                )}

                {peekTab === 'evidence' && (
                  <div>
                    <div className="eyebrow">Dotted-Underline Evidence Receipts</div>
                    <div style={{ display: 'grid', gap: 10 }}>
                      {(selectedLead.evidence_receipts || []).map((rec: any, idx: number) => (
                        <div key={idx} className="evidence-box">
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                            <span
                              className="evidence-trigger"
                              title={`Verbatim Quote: "${rec.snippet}" (${Math.round((rec.confidence || 0.95) * 100)}% confidence)`}
                            >
                              {rec.field}: {rec.value}
                            </span>
                            <span className="mono" style={{ fontSize: 11, color: 'var(--emerald)' }}>
                              {Math.round((rec.confidence || 0.95) * 100)}% conf
                            </span>
                          </div>
                          <div style={{ fontSize: 12, color: 'var(--ink-secondary)', marginBottom: 8 }}>
                            Verbatim Quote: &ldquo;{rec.snippet}&rdquo; ({rec.source})
                          </div>
                          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                            <button type="button" className="btn btn-secondary btn-sm" onClick={() => confirmReceipt(selectedLead.id, idx)}>
                              <Check size={12} /> {rec.confirmed ? 'Confirmed' : 'Confirm'}
                            </button>
                            <button
                              type="button"
                              className="btn btn-secondary btn-sm"
                              onClick={() => {
                                setIsEditingReceipt((v) => !v);
                                setEditingLeadValue(String(selectedLead.estimated_value));
                              }}
                            >
                              <Edit3 size={12} /> Edit
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>

                    {isEditingReceipt && (
                      <div className="card card-sm" style={{ marginTop: 10 }}>
                        <label style={{ display: 'block', fontSize: 12, fontWeight: 600, marginBottom: 6 }}>
                          Edit Verified Estimate ({selectedLead.currency})
                        </label>
                        <div style={{ display: 'flex', gap: 8 }}>
                          <input type="number" className="input mono" value={editingLeadValue} onChange={(e) => setEditingLeadValue(e.target.value)} />
                          <button type="button" className="btn btn-primary btn-sm" onClick={() => patchLeadInline(selectedLead.id, { estimated_value: Number(editingLeadValue) })}>
                            Save
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {peekTab === 'composer' && (
                  <div style={{ display: 'grid', gap: 10 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                      <div style={{ display: 'flex', gap: 6 }}>
                        {(['email', 'whatsapp'] as const).map((ch) => (
                          <button
                            key={ch}
                            type="button"
                            className={`btn btn-sm ${draftChannel === ch ? 'btn-primary' : 'btn-secondary'}`}
                            onClick={() => {
                              setDraftChannel(ch);
                              void generateLeadDraft(selectedLead.id, ch);
                            }}
                          >
                            {ch === 'email' ? 'Email Draft' : 'WhatsApp Draft'}
                          </button>
                        ))}
                      </div>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => void generateLeadDraft(selectedLead.id, draftChannel)}
                        disabled={draftLoading}
                      >
                        <Sparkles size={12} /> {draftLoading ? 'Drafting...' : 'Refresh Draft'}
                      </button>
                    </div>
                    {draftChannel === 'email' && (
                      <input
                        aria-label="Draft Subject"
                        className="input"
                        value={draftSubject}
                        onChange={(e) => setDraftSubject(e.target.value)}
                      />
                    )}
                    <textarea
                      aria-label="Draft Message Body"
                      className="textarea"
                      rows={5}
                      value={draftBody}
                      onChange={(e) => setDraftBody(e.target.value)}
                    />
                    {draftUrl && (
                      <div className="evidence-box mono" style={{ fontSize: 11, wordBreak: 'break-all', borderLeftColor: 'var(--emerald)' }}>
                        <strong>Dynamic Merge Link:</strong> {draftUrl}
                      </div>
                    )}
                    <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                      <button
                        type="button"
                        className="btn btn-primary btn-sm"
                        onClick={() => {
                          if (typeof navigator !== 'undefined' && navigator.clipboard) {
                            void navigator.clipboard.writeText(draftChannel === 'email' ? `${draftSubject}\n\n${draftBody}` : draftBody);
                          }
                          setStatusBanner('Catalog-verified draft with dynamic booking link copied.');
                        }}
                      >
                        <Check size={13} /> Copy Draft
                      </button>
                    </div>
                  </div>
                )}

                {peekTab === 'audit' && (
                  <div style={{ display: 'grid', gap: 8 }}>
                    <div className="eyebrow">Aegis™ Field-Level Audit Trail (Before → After)</div>
                    {auditLoading ? (
                      <div style={{ fontSize: 12.5, color: 'var(--ink-muted)' }}>Loading audit history...</div>
                    ) : leadAuditLogs.length === 0 ? (
                      <div className="evidence-box" style={{ fontSize: 12.5 }}>
                        No field edits logged yet for this record. Update stage, estimate, or notes to capture immutable before → after diffs.
                      </div>
                    ) : (
                      leadAuditLogs.map((log: any) => (
                        <div key={log.id} className="evidence-box" style={{ fontSize: 12 }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 3 }}>
                            <strong className="mono">{log.field_name}</strong>
                            <span style={{ fontSize: 11, color: 'var(--ink-muted)' }}>{log.actor_name}</span>
                          </div>
                          <div>
                            <span style={{ color: 'var(--rose)' }}>{log.old_value || '(empty)'}</span>
                            {' → '}
                            <span style={{ color: 'var(--emerald)', fontWeight: 600 }}>{log.new_value || '(empty)'}</span>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}

                {peekTab === 'messages' && (
                  <div style={{ display: 'grid', gap: 8 }}>
                    <div className="evidence-box">{selectedLead.notes || 'No notes recorded yet.'}</div>
                    <textarea
                      className="textarea"
                      rows={2}
                      placeholder="Send message to qualify with Sales Concierge..."
                      value={inboundText}
                      onChange={(e) => setInboundText(e.target.value)}
                    />
                    <button type="button" className="btn btn-primary btn-sm" onClick={() => submitQualify(selectedLead.id)}>
                      <Send size={13} /> Qualify Now
                    </button>
                  </div>
                )}
              </>
            ) : (
              <>
                <div className="evidence-box" style={{ borderLeftColor: selectedEngine.accent_color || 'var(--indigo)' }}>
                  <strong>Key Outcome:</strong> {selectedEngine.superpower || selectedEngine.description}
                </div>
                <div className="evidence-box">
                  <strong>How It Works:</strong> {selectedEngine.description}
                </div>
                <div>
                  <div className="eyebrow">Built-In Capabilities</div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                    {(selectedEngine.mcp_capabilities || []).map((m: string) => (
                      <span key={m} className="pill pill-sky">{m}</span>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>
        </aside>
      )}

      {/* Cmd+K Modal */}
      {cmdOpen && (
        <div className="modal-backdrop" onClick={() => setCmdOpen(false)}>
          <div className="command-card" onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '12px 16px', borderBottom: '1px solid var(--border-hairline)' }}>
              <Search size={16} color="var(--ink-muted)" />
              <input
                autoFocus
                className="input"
                style={{ border: 'none', padding: 4, boxShadow: 'none' }}
                placeholder="Search leads or ask Revenue Command in plain English..."
                value={cmdQuery}
                onChange={(e) => setCmdQuery(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') askCopilot();
                }}
              />
              <button type="button" className="btn btn-primary btn-sm" onClick={askCopilot}>
                <Sparkles size={14} /> Ask Command
              </button>
              <button type="button" className="btn btn-secondary btn-sm" onClick={() => setCmdOpen(false)} aria-label="Close">
                <X size={14} />
              </button>
            </div>
            <div style={{ padding: 16, display: 'grid', gap: 12, maxHeight: 380, overflowY: 'auto' }}>
              {copilotAnswer && (
                <div className="evidence-box">
                  <strong>Revenue Command:</strong> {copilotAnswer}
                </div>
              )}
              <div>
                <div className="eyebrow">Matching Pipeline Records</div>
                {leads
                  .filter((l) => !cmdQuery.trim() || `${l.name} ${l.company} ${l.stage}`.toLowerCase().includes(cmdQuery.toLowerCase()))
                  .slice(0, 5)
                  .map((l) => (
                    <button
                      key={l.id}
                      type="button"
                      className="btn btn-secondary"
                      style={{ justifyContent: 'space-between', width: '100%', marginBottom: 6 }}
                      onClick={() => {
                        setCmdOpen(false);
                        setActiveView('pipeline');
                        setSelectedLead(l);
                      }}
                    >
                      <span><strong>{l.name}</strong> &bull; {l.company}</span>
                      <span className="pill pill-indigo">{l.stage}</span>
                    </button>
                  ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* + New Lead Modal */}
      {showNewLead && (
        <div className="modal-backdrop" onClick={() => setShowNewLead(false)}>
          <div className="card" style={{ width: 'min(480px, calc(100% - 24px))' }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <h3 style={{ margin: 0 }}>Create New Pipeline Record</h3>
              <button type="button" className="btn btn-secondary btn-sm" onClick={() => setShowNewLead(false)}>
                <X size={14} />
              </button>
            </div>
            <form onSubmit={createQuickLead} style={{ display: 'grid', gap: 10 }}>
              <input className="input" placeholder="Full Name *" value={newLeadForm.name} onChange={(e) => setNewLeadForm({ ...newLeadForm, name: e.target.value })} required />
              <input className="input" placeholder="Phone (+91...)" value={newLeadForm.phone} onChange={(e) => setNewLeadForm({ ...newLeadForm, phone: e.target.value })} />
              <input className="input" placeholder="Email" value={newLeadForm.email} onChange={(e) => setNewLeadForm({ ...newLeadForm, email: e.target.value })} />
              <input className="input" placeholder="Company / Account" value={newLeadForm.company} onChange={(e) => setNewLeadForm({ ...newLeadForm, company: e.target.value })} />
              <input type="number" className="input mono" placeholder="Estimated Value" value={newLeadForm.estimated_value} onChange={(e) => setNewLeadForm({ ...newLeadForm, estimated_value: e.target.value })} />
              <textarea className="textarea" rows={2} placeholder="Notes..." value={newLeadForm.notes} onChange={(e) => setNewLeadForm({ ...newLeadForm, notes: e.target.value })} />
              <button type="submit" className="btn btn-primary btn-sm">Save Record</button>
            </form>
          </div>
        </div>
      )}

      {/* CSV Migration Modal */}
      {showMigration && (
        <div className="modal-backdrop" onClick={() => setShowMigration(false)}>
          <div className="card" style={{ width: 'min(560px, calc(100% - 24px))' }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
              <h3 style={{ margin: 0 }}>Data Bridge &mdash; 2-Minute CSV Migration</h3>
              <button type="button" className="btn btn-secondary btn-sm" onClick={() => setShowMigration(false)}>
                <X size={14} />
              </button>
            </div>
            <p style={{ fontSize: 13 }}>
              Paste exported rows from spreadsheets or previous tools. Protected by Aegis Shield input validation.
            </p>
            <textarea className="textarea mono" rows={5} value={csvText} onChange={(e) => setCsvText(e.target.value)} style={{ fontSize: 12, marginBottom: 12 }} />
            <button type="button" className="btn btn-primary btn-sm" onClick={runCsvMigration}>
              <Plus size={14} /> Import &amp; Map Fields
            </button>
          </div>
        </div>
      )}
      <ProfibuisTeri mode="workspace" activeModule={activeView} onWorkspaceRefresh={() => refreshAll()} />
    </div>
  );
}
