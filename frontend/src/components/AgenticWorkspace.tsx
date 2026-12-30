'use client';

import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { ApiError, apiFetch, formatMoney, getApiBase, getCsrfToken } from '@/lib/api';
import {
  BarChart3,
  Bot,
  Briefcase,
  Building2,
  CalendarDays,
  Columns3,
  History,
  LayoutDashboard,
  LineChart,
  LogOut,
  Megaphone,
  Palette,
  PanelRightClose,
  PanelRightOpen,
  Plus,
  RefreshCw,
  Search,
  Settings2,
  ShieldCheck,
  Sparkles,
  Target,
  Users,
  Workflow,
} from 'lucide-react';
import { AgentConstellation } from './AgentConstellation';
import {
  AnalyticsModule,
  AutopilotModule,
  BusinessIntelModule,
  CampaignsModule,
  CompaniesModule,
  IntegrationsSettingsModule,
  LeadDiscoveryModule,
  LeadIntelligenceModule,
  OpportunitiesModule,
  TasksCalendarModule,
} from './WorkspaceModules';
import { ProfibuisMark } from './BrandMark';
import styles from './AgenticWorkspace.module.css';

type ViewId = 'command' | 'autopilot' | 'discovery' | 'intelligence' | 'leads' | 'companies' | 'pipeline' | 'opportunities' | 'approvals' | 'campaigns' | 'workflows' | 'agents' | 'tasks' | 'bi' | 'analytics' | 'audit' | 'blueprint' | 'settings';
type Row = Record<string, any>;

const NAV: Array<{id: ViewId; label: string; icon: React.ComponentType<{size?: number; strokeWidth?: number}>; group: string}> = [
  {id:'command',label:'Command Centre',icon:LayoutDashboard,group:'Core'},
  {id:'autopilot',label:'AI Autopilot',icon:Sparkles,group:'Core'},
  {id:'discovery',label:'Lead Discovery',icon:Search,group:'Revenue CRM'},
  {id:'intelligence',label:'Lead Intelligence',icon:Target,group:'Revenue CRM'},
  {id:'leads',label:'Leads & Contacts',icon:Users,group:'Revenue CRM'},
  {id:'companies',label:'Companies',icon:Building2,group:'Revenue CRM'},
  {id:'pipeline',label:'Sales Pipeline',icon:Columns3,group:'Revenue CRM'},
  {id:'opportunities',label:'Opportunities',icon:Briefcase,group:'Revenue CRM'},
  {id:'approvals',label:'Approvals Gate',icon:ShieldCheck,group:'Operations'},
  {id:'campaigns',label:'Campaigns & QR',icon:Megaphone,group:'Operations'},
  {id:'workflows',label:'Workflow Studio',icon:Workflow,group:'Operations'},
  {id:'agents',label:'12 AI Agents',icon:Bot,group:'Operations'},
  {id:'tasks',label:'Tasks & Calendar',icon:CalendarDays,group:'Operations'},
  {id:'bi',label:'Business Intelligence',icon:LineChart,group:'Intelligence & System'},
  {id:'analytics',label:'Analytics & Reports',icon:BarChart3,group:'Intelligence & System'},
  {id:'audit',label:'Audit Trail',icon:History,group:'Intelligence & System'},
  {id:'blueprint',label:'Sector Blueprint',icon:Palette,group:'Intelligence & System'},
  {id:'settings',label:'Integrations & Settings',icon:Settings2,group:'Intelligence & System'},
];

function messageOf(error: unknown): string {
  return error instanceof Error ? error.message : 'The request could not be completed.';
}

export function AgenticWorkspace() {
  const [view, setView] = useState<ViewId>('command');
  const [showAssistant, setShowAssistant] = useState(true);
  const [currentUser, setCurrentUser] = useState<Row | null>(null);
  const [deals, setDeals] = useState<Row[]>([]);
  const [leads, setLeads] = useState<Row[]>([]);
  const [approvals, setApprovals] = useState<Row[]>([]);
  const [audit, setAudit] = useState<Row[]>([]);
  const [workflows, setWorkflows] = useState<Row[]>([]);
  const [moduleLoading, setModuleLoading] = useState(false);
  const [objectives, setObjectives] = useState<Row[]>([]);
  const [prospects, setProspects] = useState<Row[]>([]);
  const [companies, setCompanies] = useState<Row[]>([]);
  const [cases, setCases] = useState<Row[]>([]);
  const [tasks, setTasks] = useState<Row[]>([]);
  const [bookingLinks, setBookingLinks] = useState<Row[]>([]);
  const [analytics, setAnalytics] = useState<Row | null>(null);
  const [olapData, setOlapData] = useState<Row | null>(null);
  const [ceoDigest, setCeoDigest] = useState<Row | null>(null);
  const [playbooks, setPlaybooks] = useState<Row[]>([]);
  const [integrations, setIntegrations] = useState<Row[]>([]);
  const [quarantineLogs, setQuarantineLogs] = useState<Row[]>([]);
  const [suppressions, setSuppressions] = useState<Row[]>([]);
  const [apiKeys, setApiKeys] = useState<Row[]>([]);
  const [outboundWebhooks, setOutboundWebhooks] = useState<Row[]>([]);
  const [ssoConfig, setSsoConfig] = useState<Row | null>(null);
  const [tokenWatchdog, setTokenWatchdog] = useState<Row | null>(null);
  const [blueprint, setBlueprint] = useState<Row | null>(null);
  const [blueprintPreview, setBlueprintPreview] = useState<Row | null>(null);
  const [blueprintInput, setBlueprintInput] = useState('');
  const [selectedLead, setSelectedLead] = useState<Row | null>(null);
  const [showLeadForm, setShowLeadForm] = useState(false);
  const [leadDraft, setLeadDraft] = useState({
    name: '',
    email: '',
    phone: '',
    company: '',
    stage: 'New Inquiry',
    estimated_value: '150000',
    currency: 'INR',
    source_channel: 'Website',
    notes: '',
  });
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [banner, setBanner] = useState('');
  const [search, setSearch] = useState('');
  const [offset, setOffset] = useState(0);
  const [hasMore, setHasMore] = useState(false);
  const [dealOffset, setDealOffset] = useState(0);
  const [hasMoreDeals, setHasMoreDeals] = useState(false);
  const [dealTotal, setDealTotal] = useState(0);
  const [dealDiscounts, setDealDiscounts] = useState<Record<string, string>>({});
  const [dealQuotes, setDealQuotes] = useState<Record<string, Row>>({});
  const [pendingApprovalTotal, setPendingApprovalTotal] = useState(0);
  const [approvalCursor, setApprovalCursor] = useState<string | null>(null);
  const [approvalNextCursor, setApprovalNextCursor] = useState<string | null>(null);
  const [approvalCursorStack, setApprovalCursorStack] = useState<Array<string | null>>([]);
  const [auditCursor, setAuditCursor] = useState<string | null>(null);
  const [auditNextCursor, setAuditNextCursor] = useState<string | null>(null);
  const [auditCursorStack, setAuditCursorStack] = useState<Array<string | null>>([]);
  const [copilotInput, setCopilotInput] = useState('');
  const [copilotReply, setCopilotReply] = useState('');
  const [draft, setDraft] = useState<Row | null>(null);
  const [editId, setEditId] = useState<string | null>(null);
  const [editSummary, setEditSummary] = useState('');
  const [editDraftSubject, setEditDraftSubject] = useState('');
  const [editDraftBody, setEditDraftBody] = useState('');
  const [editVersion, setEditVersion] = useState(1);

  const stages = useMemo(() => {
    const list = blueprint?.stages;
    if (Array.isArray(list) && list.length) return list as string[];
    const found = Array.from(new Set(deals.map((d) => d.stage).filter(Boolean)));
    return found.length ? found : ['New Inquiry','Qualified Lead','Quote Sent','Closed Won'];
  }, [blueprint, deals]);
  const pendingCount = pendingApprovalTotal;

  const loadData = useCallback(async (page = offset, term = search, dealPage = dealOffset) => {
    setLoading(true);
    const q = term.trim() ? '&q=' + encodeURIComponent(term.trim()) : '';
    const results = await Promise.allSettled([
      apiFetch<Row>('/api/v1/deals?limit=60&offset=' + dealPage + q),
      apiFetch<Row[]>('/api/v1/leads?limit=50&offset=' + page + q),
      apiFetch<Row>('/api/v1/approvals?limit=50'),
      apiFetch<Row>('/api/v1/audit-logs?limit=50'),
      apiFetch<Row[]>('/api/v1/enterprise/workflows'),
      apiFetch<Row>('/api/v1/blueprints/active'),
    ]);
    if (results[0].status === 'fulfilled') {
      setDeals(results[0].value.items || []);
      setDealTotal(Number(results[0].value.total || 0));
      setHasMoreDeals(Boolean(results[0].value.has_more));
    } else {
      setBanner(messageOf(results[0].reason));
    }
    if (results[1].status === 'fulfilled') {
      const rows = Array.isArray(results[1].value) ? results[1].value : [];
      setLeads(rows);
      setHasMore(rows.length === 50);
    }
    if (results[2].status === 'fulfilled') {
      setApprovals(results[2].value.items || []);
      setPendingApprovalTotal(Number(results[2].value.pending_total ?? (results[2].value.items || []).filter((item: Row) => item.status === 'PENDING_APPROVAL').length));
      setApprovalCursor(null);
      setApprovalNextCursor(results[2].value.next_cursor || null);
      setApprovalCursorStack([]);
    }
    if (results[3].status === 'fulfilled') {
      setAudit(results[3].value.items || []);
      setAuditCursor(null);
      setAuditNextCursor(results[3].value.next_cursor || null);
      setAuditCursorStack([]);
    }
    if (results[4].status === 'fulfilled') setWorkflows(Array.isArray(results[4].value) ? results[4].value : []);
    if (results[5].status === 'fulfilled') {
      const activeBlueprint = results[5].value as Row;
      setBlueprint(activeBlueprint);
      setBlueprintInput((current) => current || activeBlueprint.sector_label || '');
    }
    setLoading(false);
  }, [offset, search, dealOffset]);

  const fetchApprovalPage = async (cursor: string | null) => {
    const query = cursor ? '&cursor=' + encodeURIComponent(cursor) : '';
    const result = await apiFetch<Row>('/api/v1/approvals?limit=50' + query);
    setApprovals(result.items || []);
    setPendingApprovalTotal(Number(result.pending_total ?? (result.items || []).filter((item: Row) => item.status === 'PENDING_APPROVAL').length));
    setApprovalCursor(cursor);
    setApprovalNextCursor(result.next_cursor || null);
  };

  const nextApprovalPage = async () => {
    if (!approvalNextCursor) return;
    setApprovalCursorStack((stack) => [...stack, approvalCursor]);
    await fetchApprovalPage(approvalNextCursor);
  };

  const previousApprovalPage = async () => {
    if (!approvalCursorStack.length) return;
    const previous = approvalCursorStack[approvalCursorStack.length - 1];
    setApprovalCursorStack((stack) => stack.slice(0, -1));
    await fetchApprovalPage(previous);
  };

  const fetchAuditPage = async (cursor: string | null) => {
    const query = cursor ? '&cursor=' + encodeURIComponent(cursor) : '';
    const result = await apiFetch<Row>('/api/v1/audit-logs?limit=50' + query);
    setAudit(result.items || []);
    setAuditCursor(cursor);
    setAuditNextCursor(result.next_cursor || null);
  };

  const nextAuditPage = async () => {
    if (!auditNextCursor) return;
    setAuditCursorStack((stack) => [...stack, auditCursor]);
    await fetchAuditPage(auditNextCursor);
  };

  const previousAuditPage = async () => {
    if (!auditCursorStack.length) return;
    const previous = auditCursorStack[auditCursorStack.length - 1];
    setAuditCursorStack((stack) => stack.slice(0, -1));
    await fetchAuditPage(previous);
  };

  const loadModuleData = useCallback(async (target: ViewId) => {
    const loadRows = async (url: string, setter: (value: Row[]) => void) => {
      try {
        const value = await apiFetch<any>(url);
        setter(Array.isArray(value) ? value : Array.isArray(value?.items) ? value.items : []);
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) window.location.replace('/signin/');
        else setBanner(messageOf(error));
      }
    };
    const loadObject = async (url: string, setter: (value: Row | null) => void) => {
      try { setter(await apiFetch<Row>(url)); }
      catch (error) {
        if (error instanceof ApiError && error.status === 401) window.location.replace('/signin/');
        else setBanner(messageOf(error));
      }
    };

    setModuleLoading(true);
    try {
      if (target === 'autopilot') {
        await loadRows('/api/v1/os/autopilot/objectives', setObjectives);
      } else if (target === 'discovery' || target === 'campaigns') {
        await loadRows('/api/v1/enterprise/growth/prospects', setProspects);
      } else if (target === 'companies') {
        await loadRows('/api/v1/os/companies', setCompanies);
      } else if (target === 'opportunities') {
        await loadRows('/api/v1/cases?limit=100&offset=0', setCases);
      } else if (target === 'tasks') {
        await Promise.all([
          loadRows('/api/v1/os/tasks', setTasks),
          loadRows('/api/v1/enterprise/booking-links', setBookingLinks),
        ]);
      } else if (target === 'bi') {
        await Promise.all([
          loadObject('/api/v1/analyst/olap', setOlapData),
          loadObject('/api/v1/pulse/ceo-weekly-digest', setCeoDigest),
          loadRows('/api/v1/playbooks', setPlaybooks),
        ]);
      } else if (target === 'analytics') {
        await loadObject('/api/v1/os/analytics', setAnalytics);
      } else if (target === 'settings') {
        await Promise.all([
          loadRows('/api/v1/os/integrations', setIntegrations),
          loadRows('/api/v1/enterprise/quarantine', setQuarantineLogs),
          loadRows('/api/v1/enterprise/growth/suppressions', setSuppressions),
          loadRows('/api/v1/developer/api-keys', setApiKeys),
          loadRows('/api/v1/developer/webhooks', setOutboundWebhooks),
          loadObject('/api/v1/auth/sso/config', setSsoConfig),
          loadObject('/api/v1/os/token-watchdog', setTokenWatchdog),
        ]);
      }
    } finally {
      setModuleLoading(false);
    }
  }, []);

  const openView = (target: ViewId) => {
    setView(target);
    void loadModuleData(target);
  };

  const refreshCurrentView = () => {
    void loadData(offset, search, dealOffset);
    void loadModuleData(view);
  };

  const downloadQr = async (format: 'png' | 'pdf') => {
    const payload = {
      business_name: 'Profibuis Workspace',
      sector_label: blueprint?.sector_label || 'Business',
      headline: 'A faster, clearer way to manage customer relationships',
      booking_url: 'https://profibuis.com/signin/',
    };
    const response = format === 'png'
      ? await fetch(`${getApiBase()}/api/v1/documents/qr-pamphlet/png`, {
          method: 'POST',
          credentials: 'include',
          headers: { 'Content-Type': 'application/json', Accept: 'image/png', ...(getCsrfToken() ? { 'X-CSRF-Token': getCsrfToken() } : {}) },
          body: JSON.stringify(payload),
        })
      : await fetch(`${getApiBase()}/api/v1/documents/qr-pamphlet/pdf`, {
          method: 'POST',
          credentials: 'include',
          headers: { 'Content-Type': 'application/json', Accept: 'application/pdf', ...(getCsrfToken() ? { 'X-CSRF-Token': getCsrfToken() } : {}) },
          body: JSON.stringify(payload),
        });
    if (!response.ok) {
      const detail = await response.text().catch(() => '');
      throw new Error(detail || `QR export failed (${response.status})`);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = `profibuis-workspace-qr.${format}`;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
  };

  useEffect(() => {
    let active = true;
    apiFetch<Row>('/api/v1/auth/me')
      .then((user) => {
        if (active) {
          setCurrentUser(user);
          void loadData(0, '');
        }
      })
      .catch((error) => {
        if (!active) return;
        if (error instanceof ApiError && error.status === 401) {
          window.location.replace('/signin/');
          return;
        }
        setBanner(messageOf(error));
        setLoading(false);
      });
    return () => { active = false; };
  }, []);

  const signOut = async () => {
    setBusy(true);
    try {
      await apiFetch('/api/v1/auth/logout', { method: 'POST' });
    } finally {
      window.location.replace('/signin/');
    }
  };

  const runAction = async (action: () => Promise<unknown>, success: string) => {
    setBusy(true);
    setBanner('');
    try {
      await action();
      setBanner(success);
      await loadData(offset, search);
    } catch (error) {
      setBanner(messageOf(error));
    } finally {
      setBusy(false);
    }
  };

  const createLead = async () => {
    const name = leadDraft.name.trim();
    if (!name) {
      setBanner('Enter the lead name before saving.');
      return;
    }
    const estimatedValue = Number(leadDraft.estimated_value);
    if (!Number.isFinite(estimatedValue) || estimatedValue < 0) {
      setBanner('Enter a valid non-negative estimated value.');
      return;
    }

    setBusy(true);
    setBanner('');
    try {
      await apiFetch('/api/v1/leads', {
        method: 'POST',
        body: JSON.stringify({
          name,
          email: leadDraft.email.trim(),
          phone: leadDraft.phone.trim(),
          company: leadDraft.company.trim(),
          stage: leadDraft.stage || 'New Inquiry',
          estimated_value: estimatedValue,
          currency: leadDraft.currency,
          source_channel: leadDraft.source_channel,
          sector_key: blueprint?.sector_key || 'dealership',
          language: 'en',
          notes: leadDraft.notes.trim(),
        }),
      });
      setLeadDraft({
        name: '',
        email: '',
        phone: '',
        company: '',
        stage: 'New Inquiry',
        estimated_value: '150000',
        currency: 'INR',
        source_channel: 'Website',
        notes: '',
      });
      setShowLeadForm(false);
      setSelectedLead(null);
      setOffset(0);
      setDealOffset(0);
      await loadData(0, search, 0);
      setBanner('Lead created in this workspace.');
    } catch (error) {
      setBanner(messageOf(error));
    } finally {
      setBusy(false);
    }
  };

  const moveDeal = (deal: Row, stage: string) => {
    if (!stage || stage === deal.stage) return;
    void runAction(
      () => apiFetch('/api/v1/deals/' + deal.deal_id + '/stage', {
        method: 'PATCH',
        body: JSON.stringify({stage}),
      }),
      'Moved ' + deal.title + ' to ' + stage + '.',
    );
  };

  const previewDealQuote = async (deal: Row) => {
    setBusy(true);
    setBanner('');
    try {
      const response = await apiFetch<Row>(`/api/v1/deals/${deal.deal_id}/quote-preview`, {
        method: 'POST',
        body: JSON.stringify({
          discount_percent: Number(dealDiscounts[deal.deal_id] || 0),
          currency: deal.currency || 'INR',
        }),
      });
      setDealQuotes((current) => ({ ...current, [deal.deal_id]: response }));
    } catch (error) {
      setBanner(messageOf(error));
    } finally {
      setBusy(false);
    }
  };

  const approvalAction = (item: Row, action: 'approve' | 'reject') => {
    void runAction(
      () => apiFetch(action === 'approve' ? '/api/v1/hitl/approve' : '/api/v1/hitl/reject', {
        method: 'POST',
        body: JSON.stringify({entity_type:item.entity_type,entity_id:item.entity_id}),
      }),
      action === 'approve' ? 'Approval recorded. No message or payment was sent.' : 'Approval rejected and recorded.',
    );
  };

  const saveSummary = (item: Row) => {
    if (!editSummary.trim()) return;
    const payload: Row = {
      summary: editSummary.trim(),
      expected_version: editVersion,
    };
    if (item.draft_body) {
      payload.draft_subject = editDraftSubject;
      payload.draft_body = editDraftBody;
    }
    void runAction(
      () => apiFetch(`/api/v1/approvals/${item.id}`, {
        method:'PATCH',
        body:JSON.stringify(payload),
      }),
      'Approval saved as v' + (editVersion + 1) + '.',
    );
    setEditId(null);
  };

  const revealContact = async (lead: Row) => {
    setBusy(true);
    try {
      const result = await apiFetch<Row>('/api/v1/leads/' + lead.id + '/reveal-contact', {method:'POST'});
      setLeads((old) => old.map((item) => item.id === lead.id ? {...item,phone:result.phone,email:result.email,pii_masked:false} : item));
      setSelectedLead((old: Row | null) => old?.id === lead.id ? {...old,phone:result.phone,email:result.email,pii_masked:false} : old);
      setBanner('Contact revealed. An audit event was recorded.');
    } catch (error) {
      setBanner(messageOf(error));
    } finally {
      setBusy(false);
    }
  };

  const askTeri = async () => {
    const message = copilotInput.trim();
    if (!message) return;
    setBusy(true);
    setCopilotReply('');
    try {
      const context = selectedLead
        ? 'Selected lead: ' + selectedLead.name + ', ' + (selectedLead.company || 'direct client') + ', stage ' + selectedLead.stage + '. '
        : 'Current view: ' + view + '. ';
      const result = await apiFetch<Row>('/api/v1/teri/chat', {
        method:'POST',
        body:JSON.stringify({message:context + message,mode:'workspace'}),
      });
      setCopilotReply(result.reply || result.answer || 'Teri did not return a reply.');
      setCopilotInput('');
    } catch (error) {
      setCopilotReply(messageOf(error));
    } finally {
      setBusy(false);
    }
  };

  const draftFollowUp = async () => {
    if (!selectedLead) {
      setBanner('Select a lead first.');
      return;
    }
    setBusy(true);
    try {
      const result = await apiFetch<Row>('/api/v1/leads/' + selectedLead.id + '/compose-draft', {
        method:'POST',
        body:JSON.stringify({channel:'whatsapp'}),
      });
      setDraft(result);
    } catch (error) {
      setBanner(messageOf(error));
    } finally {
      setBusy(false);
    }
  };

  const queueDraft = () => {
    if (!selectedLead || !draft?.body) return;
    void runAction(
      () => apiFetch('/api/v1/approvals/drafts', {
        method:'POST',
        body:JSON.stringify({lead_id:selectedLead.id,channel:'whatsapp',subject:draft.subject || '',body:draft.body}),
      }),
      'Draft moved to Approvals Gate. It has not been sent.',
    );
    setDraft(null);
  };

  const morphPreview = async () => {
    if (!blueprintInput.trim()) return;
    setBusy(true);
    try {
      const result = await apiFetch<Row>('/api/v1/public/blueprint-preview', {
        method:'POST',
        body:JSON.stringify({business_input:blueprintInput.trim(),apply_to_workspace:false}),
      });
      setBlueprintPreview(result);
    } catch (error) {
      setBanner(messageOf(error));
    } finally {
      setBusy(false);
    }
  };

  const applyBlueprint = () => {
    if (!blueprintInput.trim()) return;
    void runAction(
      () => apiFetch('/api/v1/sector-morph', {
        method:'POST',
        body:JSON.stringify({business_input:blueprintInput.trim(),apply_to_workspace:true}),
      }),
      'Sector blueprint applied to this workspace.',
    );
    setBlueprintPreview(null);
  };

  const commandView = (
    <div className={styles.view}>
      <div className={styles.viewHead}>
        <div>
          <span className={styles.eyebrow}>PROFIBUIS WORKSPACE</span>
          <h1>Command Centre</h1>
          <p>Your customer work, revenue pipeline and team approvals in one place.</p>
        </div>
        <button className={styles.secondary} onClick={refreshCurrentView}>Refresh overview</button>
      </div>
      <div className={styles.commandStats}>
        <button className={styles.commandStat} onClick={() => openView('leads')}>
          <span>Leads on this page</span><strong>{leads.length}</strong><small>Open customer records</small>
        </button>
        <button className={styles.commandStat} onClick={() => openView('pipeline')}>
          <span>Pipeline records</span><strong>{dealTotal.toLocaleString()}</strong><small>Lead-backed opportunities</small>
        </button>
        <button className={styles.commandStat} onClick={() => openView('approvals')}>
          <span>Pending approvals</span><strong>{pendingCount.toLocaleString()}</strong><small>Human review required</small>
        </button>
        <button className={styles.commandStat} onClick={() => openView('workflows')}>
          <span>Saved workflows</span><strong>{workflows.length}</strong><small>Workspace automations</small>
        </button>
      </div>
      <div className={styles.commandGrid}>
        <section className={styles.commandPanel}>
          <div className={styles.commandPanelHead}><div><span className={styles.eyebrow}>REVENUE</span><h2>Pipeline snapshot</h2></div><button className={styles.textButton} onClick={() => openView('pipeline')}>Open pipeline →</button></div>
          <div className={styles.commandRevenue}>{formatMoney(deals.reduce((sum, deal) => sum + Number(deal.value || 0), 0), deals[0]?.currency || 'INR')}</div>
          <p>Value visible in the currently loaded deal page. Use the pipeline view to browse every page.</p>
          <div className={styles.commandStageList}>
            {stages.slice(0, 5).map((stage) => {
              const count = deals.filter((deal) => deal.stage === stage).length;
              return <div className={styles.commandStage} key={stage}><span>{stage}</span><b>{count}</b></div>;
            })}
          </div>
        </section>
        <section className={styles.commandPanel}>
          <div className={styles.commandPanelHead}><div><span className={styles.eyebrow}>CUSTOMER ACTIVITY</span><h2>Recent leads</h2></div><button className={styles.textButton} onClick={() => openView('leads')}>View all →</button></div>
          {leads.slice(0, 6).map((lead) => <button className={styles.commandLead} key={lead.id} onClick={() => { setSelectedLead(lead); openView('leads'); }}>
            <span className={styles.commandLeadAvatar}>{String(lead.name || 'L').trim().charAt(0).toUpperCase()}</span>
            <span><b>{lead.name}</b><small>{lead.company || lead.source_channel || 'New customer'}</small></span>
            <em>{lead.stage}</em>
          </button>)}
          {!leads.length && <div className={styles.empty}>No lead records on the current page.</div>}
        </section>
      </div>
      <section className={styles.commandPanel}>
        <div className={styles.commandPanelHead}><div><span className={styles.eyebrow}>SAFE AUTOMATION</span><h2>What needs attention</h2></div></div>
        <div className={styles.commandActions}>
          <button onClick={() => openView('approvals')}><b>{pendingCount.toLocaleString()}</b><span>Items awaiting human review</span><i>Review approvals →</i></button>
          <button onClick={() => { openView('leads'); setShowLeadForm(true); }}><b>+ New lead</b><span>Add a customer record to this workspace</span><i>Create a lead →</i></button>
          <button onClick={() => openView('autopilot')}><b>AI Autopilot</b><span>Prepare governed objectives and action plans</span><i>Open Autopilot →</i></button>
          <button onClick={() => openView('audit')}><b>Audit Trail</b><span>Review traceable changes in this workspace</span><i>Open audit trail →</i></button>
        </div>
      </section>

      <section className={styles.commandPanel}>
        <div className={styles.commandPanelHead}>
          <div><span className={styles.eyebrow}>TRACEABLE WORK</span><h2>Recent workspace activity</h2></div>
          <button className={styles.textButton} onClick={() => openView('audit')}>Open audit trail →</button>
        </div>
        {audit.length ? <div className={styles.activityList}>
          {audit.slice(0,5).map((entry) => <div className={styles.activityRow} key={entry.id}>
            <span className={styles.activityIcon}><History size={15}/></span>
            <span className={styles.activityCopy}>
              <b>{String(entry.field_name || 'Workspace record').replace(/_/g,' ')} updated</b>
              <small>{entry.actor_name || 'Workspace member'} · {entry.lead_id || 'Customer record'}</small>
            </span>
            <time>{entry.changed_at ? new Date(entry.changed_at).toLocaleDateString() : 'Recent'}</time>
          </div>)}
        </div> : <div className={styles.activityEmpty}>No recent field changes have been recorded for this workspace.</div>}
      </section>
    </div>
  );

  const autopilotView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>GOVERNED AUTOMATION</span><h1>AI Autopilot</h1><p>Objectives are prepared for review; the human approval gate remains in control.</p></div></div><AutopilotModule objectives={objectives} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const discoveryView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>PROSPECTING</span><h1>Lead Discovery</h1><p>Find potential accounts and review verified evidence before outreach.</p></div></div><LeadDiscoveryModule prospects={prospects} activeSectorLabel={blueprint?.sector_label || 'Your industry'} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const intelligenceView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>QUALIFICATION</span><h1>Lead Intelligence</h1><p>Review qualification signals and supporting evidence for your current lead page.</p></div><button className={styles.secondary} onClick={refreshCurrentView}>Refresh</button></div><LeadIntelligenceModule leads={leads} onSelectLead={(lead) => { setSelectedLead(lead); openView('leads'); }} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const companiesView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>ACCOUNT MANAGEMENT</span><h1>Companies</h1><p>Organize customer accounts and connected pipeline activity.</p></div></div><CompaniesModule companies={companies} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const opportunitiesView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>VALUE DELIVERY</span><h1>Opportunities</h1><p>Track commercial cases, evidence and approval checkpoints.</p></div></div><OpportunitiesModule cases={cases} leads={leads} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const campaignsView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>CUSTOMER ENGAGEMENT</span><h1>Campaigns &amp; QR Studio</h1><p>Prepare campaigns and downloadable QR materials.</p></div></div><CampaignsModule prospects={prospects} activeSector={blueprint || {sector_label:'Business'}} onDownloadQr={(fmt) => { void downloadQr(fmt).catch((error) => setBanner(messageOf(error))); }} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const tasksView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>TEAM EXECUTION</span><h1>Tasks &amp; Calendar</h1><p>Coordinate follow-ups, ownership and booking links.</p></div></div><TasksCalendarModule tasks={tasks} bookingLinks={bookingLinks} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const agentsView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>PROFIBUIS AGENT NETWORK</span><h1>AI Agents</h1><p>Explore the available agent engines and their defined responsibilities.</p></div></div><AgentConstellation onSelectAgent={(agent) => setBanner('Selected ' + (agent?.name || agent?.engine || 'AI agent') + '.')} /></div>;

  const totalLoadedPipelineValue = deals.reduce((sum, deal) => sum + Number(deal.value || 0), 0);
  const biView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>DECISION SUPPORT</span><h1>Business Intelligence</h1><p>Explore workspace summaries and grounded read-only business questions.</p></div></div><BusinessIntelModule totalPipelineValue={totalLoadedPipelineValue} olapData={olapData || undefined} ceoDigest={ceoDigest || undefined} playbooks={playbooks} /></div>;

  const analyticsView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>PERFORMANCE</span><h1>Analytics &amp; Reports</h1><p>Workspace metrics, activity and available exports.</p></div></div><AnalyticsModule analytics={analytics || {}} roleView={String(currentUser?.role || 'rep')} onBanner={setBanner} /></div>;

  const integrationsView = <div className={styles.view}><div className={styles.viewHead}><div><span className={styles.eyebrow}>ADMINISTRATION</span><h1>Integrations &amp; Settings</h1><p>Manage connected services, access credentials, webhooks and security settings.</p></div></div><IntegrationsSettingsModule integrations={integrations} quarantineLogs={quarantineLogs} suppressions={suppressions} apiKeys={apiKeys} outboundWebhooks={outboundWebhooks} ssoConfig={ssoConfig || undefined} tokenWatchdog={tokenWatchdog || undefined} onRefresh={refreshCurrentView} onBanner={setBanner} /></div>;

  const pipelineView = (
    <div className={styles.view}>
      <div className={styles.viewHead}>
        <div><span className={styles.eyebrow}>REVENUE WORKSPACE</span><h1>Deal pipeline</h1><p>{dealTotal.toLocaleString()} lead-backed pipeline records · {stages.length} blueprint stages</p></div>
        <button className={styles.secondary} onClick={() => void loadData(offset,search)}>Refresh</button>
      </div>
      <div className={styles.kanban}>
        {stages.map((stage) => {
          const rows = deals.filter((deal) => deal.stage === stage);
          const value = rows.reduce((sum, deal) => sum + Number(deal.value || 0), 0);
          return <section className={styles.kanbanColumn} key={stage}>
            <div className={styles.columnHead}><div><strong>{stage}</strong><small>{rows.length} deals</small></div><b>{formatMoney(value,rows[0]?.currency || 'INR')}</b></div>
            {rows.map((deal) => <article className={styles.dealCard} key={deal.id}>
              <button className={styles.cardTitle} onClick={() => {setSelectedLead(deal);openView('leads');}}>{deal.title}</button>
              <small>{deal.name} · {deal.company || 'Direct client'}</small>
              <strong>{formatMoney(Number(deal.value || 0),deal.currency || 'INR')}</strong>
              <label>Move stage<select value={deal.stage} disabled={busy} onChange={(event) => moveDeal(deal,event.target.value)}>{stages.map((next) => <option key={next}>{next}</option>)}</select></label>
              <div className={styles.dealQuoteControls}>
                <label>Discount % <input
                  type="number"
                  min="0"
                  max="100"
                  step="0.5"
                  value={dealDiscounts[deal.deal_id] ?? '0'}
                  onChange={(event) => setDealDiscounts((current) => ({ ...current, [deal.deal_id]: event.target.value }))}
                /></label>
                <button className={styles.textButton} disabled={busy} onClick={() => void previewDealQuote(deal)}>Preview discount + GST</button>
                {dealQuotes[deal.deal_id] && <div className={styles.quoteSummary}>
                  <span>Discount <b>{formatMoney(dealQuotes[deal.deal_id].discount_amount,dealQuotes[deal.deal_id].currency)}</b></span>
                  <span>GST ({(Number(dealQuotes[deal.deal_id].tax_rate || 0)*100).toFixed(1)}%) <b>{formatMoney(dealQuotes[deal.deal_id].tax_amount,dealQuotes[deal.deal_id].currency)}</b></span>
                  <strong>Total incl. GST {formatMoney(dealQuotes[deal.deal_id].total_amount,dealQuotes[deal.deal_id].currency)}</strong>
                </div>}
              </div>
            </article>)}
            {!rows.length && <div className={styles.emptyColumn}>No deals in this stage.</div>}
          </section>;
        })}
      </div>
      <div className={styles.pager}>
        <button className={styles.secondary} disabled={dealOffset === 0} onClick={() => {
          const next = Math.max(0, dealOffset - 60);
          setDealOffset(next);
          void loadData(offset, search, next);
        }}>Previous deals</button>
        <span>Showing {deals.length ? dealOffset + 1 : 0}–{dealOffset + deals.length} of {dealTotal}</span>
        <button className={styles.secondary} disabled={!hasMoreDeals} onClick={() => {
          const next = dealOffset + 60;
          setDealOffset(next);
          void loadData(offset, search, next);
        }}>Next deals</button>
      </div>
      <div className={styles.note}>Deals are currently projected from lead stage and estimated value fields. GST is displayed only for invoices calculated by the billing service.</div>
    </div>
  );

  const leadsView = (
    <div className={styles.view}>
      <div className={styles.viewHead}>
        <div><span className={styles.eyebrow}>CUSTOMER RELATIONSHIPS</span><h1>Leads</h1><p>Server-masked PII and paginated records.</p></div>
        <button className={styles.primary} onClick={() => setShowLeadForm((visible) => !visible)}>{showLeadForm ? 'Close form' : '+ New Lead'}</button>
      </div>
      {showLeadForm && <form className={styles.leadCreateForm} onSubmit={(event) => { event.preventDefault(); void createLead(); }}>
        <div className={styles.leadCreateHeading}><div><b>Create a lead</b><span>New records are saved to this workspace.</span></div><span className={styles.eyebrow}>CUSTOMER RECORD</span></div>
        <div className={styles.leadCreateGrid}>
          <label>Lead name *<input required maxLength={140} value={leadDraft.name} onChange={(event) => setLeadDraft((old) => ({...old,name:event.target.value}))} placeholder="Full name" /></label>
          <label>Company<input maxLength={160} value={leadDraft.company} onChange={(event) => setLeadDraft((old) => ({...old,company:event.target.value}))} placeholder="Company name" /></label>
          <label>Email<input type="email" maxLength={160} value={leadDraft.email} onChange={(event) => setLeadDraft((old) => ({...old,email:event.target.value}))} placeholder="name@company.com" /></label>
          <label>Phone<input type="tel" maxLength={40} value={leadDraft.phone} onChange={(event) => setLeadDraft((old) => ({...old,phone:event.target.value}))} placeholder="+91…" /></label>
          <label>Pipeline stage<select value={leadDraft.stage} onChange={(event) => setLeadDraft((old) => ({...old,stage:event.target.value}))}>{Array.from(new Set([leadDraft.stage,...stages])).map((stage) => <option key={stage} value={stage}>{stage}</option>)}</select></label>
          <label>Source<select value={leadDraft.source_channel} onChange={(event) => setLeadDraft((old) => ({...old,source_channel:event.target.value}))}>{['Website','WhatsApp','Referral','Phone','Manual'].map((source) => <option key={source} value={source}>{source}</option>)}</select></label>
          <label>Estimated value<input type="number" min="0" step="0.01" value={leadDraft.estimated_value} onChange={(event) => setLeadDraft((old) => ({...old,estimated_value:event.target.value}))} /></label>
          <label>Currency<select value={leadDraft.currency} onChange={(event) => setLeadDraft((old) => ({...old,currency:event.target.value}))}>{['INR','USD','EUR','GBP','AED'].map((currency) => <option key={currency} value={currency}>{currency}</option>)}</select></label>
          <label className={styles.leadNotes}>Notes<textarea maxLength={2000} rows={3} value={leadDraft.notes} onChange={(event) => setLeadDraft((old) => ({...old,notes:event.target.value}))} placeholder="Context, needs or next step…" /></label>
        </div>
        <div className={styles.leadFormActions}><span>Contact information is protected by workspace access controls.</span><button className={styles.primary} type="submit" disabled={busy || !leadDraft.name.trim()}>{busy ? 'Saving…' : 'Save lead'}</button></div>
      </form>}
      <div className={styles.searchRow}><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search leads, company or email" /><button className={styles.primary} onClick={() => {setOffset(0);setDealOffset(0);void loadData(0,search,0);}}>Search</button></div>
      <div className={styles.tableWrap}><table className={styles.table}><thead><tr><th>Contact</th><th>Company</th><th>Stage</th><th>Value</th><th>Contact info</th></tr></thead><tbody>
        {leads.map((lead) => <tr key={lead.id} className={selectedLead?.id === lead.id ? styles.selectedRow : undefined}><td><button type="button" className={styles.recordLink} onClick={() => setSelectedLead(lead)}>{lead.name}</button><small>{lead.source_channel || 'Website'}</small></td><td>{lead.company || '—'}</td><td><span className={styles.status}>{lead.stage}</span></td><td>{formatMoney(Number(lead.estimated_value || 0),lead.currency || 'INR')}</td><td>{lead.pii_masked ? <div className={styles.contact}><span>{lead.phone || '••••••'}<small>{lead.email || '••••••'}</small></span><button className={styles.linkButton} disabled={busy} onClick={(event) => {event.stopPropagation();void revealContact(lead);}}>Reveal Contact</button></div> : <span>{lead.phone || '—'}<small>{lead.email || '—'}</small></span>}</td></tr>)}
      </tbody></table>{!leads.length && <div className={styles.empty}>No leads found on this page.</div>}</div>
      <div className={styles.pager}><button className={styles.secondary} disabled={offset===0} onClick={() => {const next=Math.max(0,offset-50);setOffset(next);void loadData(next,search);}}>Previous</button><span>Showing {leads.length ? offset+1 : 0}–{offset+leads.length}</span><button className={styles.secondary} disabled={!hasMore} onClick={() => {const next=offset+50;setOffset(next);void loadData(next,search);}}>Next</button></div>
    </div>
  );

  const approvalsView = (
    <div className={styles.view}>
      <div className={styles.viewHead}><div><span className={styles.eyebrow}>HUMAN-IN-THE-LOOP</span><h1>Approvals Gate <i>{pendingCount}</i></h1><p>Review drafts and server-calculated invoice totals before downstream actions.</p></div><button className={styles.secondary} onClick={() => void loadData(offset,search)}>Refresh</button></div>
      <div className={styles.pager}>
        <button className={styles.secondary} disabled={!approvalCursorStack.length} onClick={() => void previousApprovalPage()}>Previous approvals</button>
        <span>{pendingCount.toLocaleString()} pending across this workspace</span>
        <button className={styles.secondary} disabled={!approvalNextCursor} onClick={() => void nextApprovalPage()}>Next approvals</button>
      </div>
      <div className={styles.approvalList}>{approvals.map((item) => <article className={styles.approvalCard} key={item.id}>
        <div className={styles.approvalMeta}><span className={styles.status}>{item.status}</span><small>{String(item.entity_type).toUpperCase()} · v{item.version || 1}</small></div>
        {editId === item.id ? <><textarea className={styles.editBox} value={editSummary} onChange={(event) => setEditSummary(event.target.value)} placeholder="Approval summary" />{item.draft_body && <><input className={styles.editInput} value={editDraftSubject} onChange={(event) => setEditDraftSubject(event.target.value)} placeholder="Message subject" /><textarea className={styles.editBox} value={editDraftBody} onChange={(event) => setEditDraftBody(event.target.value)} placeholder="Draft message" /></>}<div className={styles.actions}><button className={styles.primary} disabled={busy} onClick={() => saveSummary(item)}>Save v{(item.version || 1)+1}</button><button className={styles.secondary} onClick={() => setEditId(null)}>Cancel</button></div></> : <><h3>{item.summary}</h3>{item.draft_body && <div className={styles.draftPreview}>{item.draft_subject && <b>{item.draft_subject}</b>}<p>{item.draft_body}</p></div>}{item.invoice && <div className={styles.invoiceTotals}><div><span>Subtotal</span><b>{formatMoney(item.invoice.subtotal,item.invoice.currency)}</b></div><div><span>GST / tax ({(Number(item.invoice.tax_rate || 0)*100).toFixed(1)}%)</span><b>{formatMoney(item.invoice.tax_amount,item.invoice.currency)}</b></div><div><span>Total</span><b>{formatMoney(item.invoice.total_amount,item.invoice.currency)}</b></div></div>}{item.campaign && <div className={styles.note}>Prospect: {item.campaign.company_name} · ICP {item.campaign.icp_score}. Verified: {item.campaign.verified_observation}</div>}</>}
        {item.status==='PENDING_APPROVAL' && <div className={styles.actions}><button className={styles.secondary} onClick={() => {setEditId(item.id);setEditSummary(item.summary);setEditDraftSubject(item.draft_subject || '');setEditDraftBody(item.draft_body || '');setEditVersion(item.version || 1);}}>Edit summary</button><button className={styles.primary} disabled={busy} onClick={() => void runAction(() => apiFetch('/api/v1/hitl/approve',{method:'POST',body:JSON.stringify({entity_type:item.entity_type,entity_id:item.entity_id})}),'Approval recorded. Nothing was sent or paid.')}>Approve</button><button className={styles.danger} disabled={busy} onClick={() => void runAction(() => apiFetch('/api/v1/hitl/reject',{method:'POST',body:JSON.stringify({entity_type:item.entity_type,entity_id:item.entity_id})}),'Approval rejected.')}>Reject</button></div>}
        {item.entity_type==='message' && <div className={styles.note}>Approval records the decision only. Outbound delivery is disabled until a verified messaging provider is configured.</div>}
      </article>)}{!approvals.length && <div className={styles.empty}>No items in the current approval page.</div>}</div>
    </div>
  );

  const workflowsView = (
    <div className={styles.view}><span className={styles.eyebrow}>GOVERNED AUTOMATION</span><h1>Workflows</h1><p>Every automation should show trigger, AI work, human approval and final action.</p>
      <div className={styles.flowNodes}>{['Trigger','AI Agent','Human Approval','Action'].map((label,index)=><div className={styles.flowNode} key={label}><span>0{index+1}</span><b>{label}</b><small>{['Event or schedule','Qualify and prepare','Approve or reject','Execute permitted action'][index]}</small></div>)}</div>
      <div className={styles.workflowList}>{workflows.map((item,index)=><article className={styles.workflowCard} key={item.id || index}><b>{item.name || item.title || item.id}</b><span>{Number(item.active)===1 ? 'Active' : 'Paused'}</span><p>{item.description || 'Saved workspace workflow.'}</p><div className={styles.actions}><button className={styles.secondary} disabled={busy} onClick={() => void runAction(() => apiFetch('/api/v1/enterprise/workflows/' + item.id + '/active',{method:'PATCH',body:JSON.stringify({active:Number(item.active)!==1})}),Number(item.active)===1 ? 'Workflow paused.' : 'Workflow activated.')}>{Number(item.active)===1 ? 'Pause' : 'Activate'}</button><button className={styles.primary} disabled={busy || Number(item.active)!==1} onClick={() => void runAction(() => apiFetch('/api/v1/enterprise/workflows/' + item.id + '/run',{method:'POST'}),'Workflow run recorded.')}>Run now</button></div></article>)}{!workflows.length && <div className={styles.empty}>No saved workflows returned by the backend.</div>}</div>
    </div>
  );

  const auditView = (
    <div className={styles.view}><span className={styles.eyebrow}>TRACEABLE CHANGES</span><h1>Audit Trail</h1><p>Recent workspace field changes, loaded with a server cursor.</p>
      <div className={styles.pager}>
        <button className={styles.secondary} disabled={!auditCursorStack.length} onClick={() => void previousAuditPage()}>Previous audit page</button>
        <span>{audit.length ? '50 or fewer events on this page' : 'No events'}</span>
        <button className={styles.secondary} disabled={!auditNextCursor} onClick={() => void nextAuditPage()}>Next audit page</button>
      </div>
      <div className={styles.auditList}>{audit.map((item)=><article className={styles.auditRow} key={item.id}><span className={styles.auditDot}/><div><b>{item.field_name}</b><p>{item.old_value || '—'} → {item.new_value || '—'}</p><small>{item.actor_name} · {new Date(item.changed_at).toLocaleString()}</small></div></article>)}{!audit.length && <div className={styles.empty}>No audit events in this page.</div>}</div>
    </div>
  );

  const selectedBlueprint = blueprintPreview ?? blueprint;

  const blueprintView = (
    <div className={styles.view}><span className={styles.eyebrow}>INDUSTRY-AWARE CRM</span><h1>Sector Blueprint</h1><p>Preview an industry model before applying it to this workspace.</p>
      <div className={styles.searchRow}><input value={blueprintInput} onChange={(event)=>setBlueprintInput(event.target.value)} placeholder="Solar EPC, Dental Clinic, Car Dealership…"/><button className={styles.primary} disabled={busy} onClick={() => void (async()=>{setBusy(true);try{setBlueprintPreview(await apiFetch('/api/v1/public/blueprint-preview',{method:'POST',body:JSON.stringify({business_input:blueprintInput,apply_to_workspace:false})}));}catch(error){setBanner(messageOf(error));}finally{setBusy(false);}})()}>Morph preview</button></div>
      {selectedBlueprint && <div className={styles.blueprintCard}>{selectedBlueprint.image_url && <img src={selectedBlueprint.image_url} alt="Industry blueprint" onError={(event)=>{event.currentTarget.src='/images/hero-executive.jpg';}}/>}<h2>{selectedBlueprint.sector_label}</h2><p>{selectedBlueprint.summary}</p><h3>Pipeline stages</h3><div className={styles.chips}>{(selectedBlueprint.stages || []).map((item:string)=><span key={item}>{item}</span>)}</div><h3>Tracked fields</h3><div className={styles.chips}>{(selectedBlueprint.fields || []).map((item:string)=><span key={item}>{item}</span>)}</div>{blueprintPreview && <button className={styles.primary} disabled={busy} onClick={()=>void runAction(()=>apiFetch('/api/v1/sector-morph',{method:'POST',body:JSON.stringify({business_input:blueprintInput,apply_to_workspace:true})}),'Blueprint applied to workspace.')}>Apply blueprint</button>}</div>}
    </div>
  );

  const settingsView = integrationsView;

  const contents: Record<ViewId, React.ReactNode> = {
    command: commandView,
    autopilot: autopilotView,
    discovery: discoveryView,
    intelligence: intelligenceView,
    leads: leadsView,
    companies: companiesView,
    pipeline: pipelineView,
    opportunities: opportunitiesView,
    approvals: approvalsView,
    campaigns: campaignsView,
    workflows: workflowsView,
    agents: agentsView,
    tasks: tasksView,
    bi: biView,
    analytics: analyticsView,
    audit: auditView,
    blueprint: blueprintView,
    settings: settingsView,
  };

  return <main className={styles.workspace}>
    <header className={styles.topBar}>
      <a href="/" className={styles.brandLockup} aria-label="Profibuis home">
        <ProfibuisMark size={34} />
        <span className={styles.brandWordmark}>Profibuis</span>
      </a>
      <div className={styles.topBarDivider} />
      <div className={styles.workspaceIdentity}>
        <span className={styles.workspaceState}><i/>Private workspace</span>
        <span className={styles.workspaceLabel}>CRM · {NAV.find((item)=>item.id===view)?.label || 'Workspace'}</span>
      </div>
      <form className={styles.globalSearch} role="search" onSubmit={(event)=>{event.preventDefault();setOffset(0);openView('leads');void loadData(0,search,0);}}>
        <Search size={15} />
        <input aria-label="Search leads" value={search} onChange={(event)=>setSearch(event.target.value)} placeholder="Search leads, companies…" />
        <kbd>Enter</kbd>
      </form>
      <div className={styles.topActions}>
        <button className={styles.newLeadButton} aria-label="Create a new lead" onClick={()=>{openView('leads');setShowLeadForm(true);}}>
          <Plus size={15} strokeWidth={2.3}/><span>New lead</span>
        </button>
        <button className={styles.iconAction} onClick={refreshCurrentView} aria-label="Sync workspace data" title="Sync data">
          <RefreshCw size={15}/>
        </button>
        <button className={styles.assistantToggle} aria-label={showAssistant ? 'Hide Teri assistant' : 'Show Teri assistant'} onClick={()=>setShowAssistant((visible)=>!visible)} aria-expanded={showAssistant}>
          {showAssistant ? <PanelRightClose size={15}/> : <PanelRightOpen size={15}/>}
          <span>Teri</span>
        </button>
        <button className={styles.signOutButton} aria-label="Sign out" onClick={()=>void signOut()}>
          <LogOut size={14}/><span>Sign out</span>
        </button>
      </div>
    </header>
    <div className={showAssistant ? styles.layout : styles.layoutCompact}>
      <nav className={styles.leftRail} aria-label="Workspace navigation">
        {NAV.map((item,index)=><React.Fragment key={item.id}>
          {(index===0 || NAV[index-1].group!==item.group) && <span className={styles.railLabel}>{item.group}</span>}
          <button className={view===item.id ? styles.navActive : styles.navButton} onClick={()=>openView(item.id)} aria-current={view===item.id ? 'page' : undefined}>
            <span className={styles.navIcon}><item.icon size={16} strokeWidth={1.8} /></span><span>{item.label}</span>
            {item.id==='approvals' && pendingCount>0 && <b className={styles.navBadge}>{pendingCount}</b>}
          </button>
        </React.Fragment>)}
        <div className={styles.railFoot}>Workspace-scoped data · Humans approve important actions</div>
      </nav>
      <section className={styles.canvas}>{banner && <div className={styles.banner} role="status">{banner}<button onClick={()=>setBanner('')}>×</button></div>}{loading && <div className={styles.loading}>Loading workspace…</div>}{moduleLoading && <div className={styles.loadHint}>Refreshing module data…</div>}{contents[view]}</section>
      {showAssistant && <aside className={styles.teriPane}><div className={styles.teriHeader}><div className={styles.teriAvatar}>T</div><div><b>Teri™ Co-Pilot</b><small>Workspace assistant</small></div><span className={styles.presence}/></div><div className={styles.contextBox}><span>ACTIVE CONTEXT</span><b>{selectedLead ? selectedLead.name : NAV.find((item)=>item.id===view)?.label}</b><small>{selectedLead ? (selectedLead.company || 'Direct client') + ' · ' + selectedLead.stage : 'Select a lead for more context.'}</small></div><div className={styles.teriBody}><div className={styles.teriMessage}>I can help summarize lead risk, prepare follow-ups and place drafts into the human review queue.</div>{copilotReply && <div className={styles.teriMessage}>{copilotReply}</div>}{draft && <div className={styles.draftPreview}><b>Draft preview</b>{draft.subject && <strong>{draft.subject}</strong>}<p>{draft.body}</p><button className={styles.primary} disabled={busy} onClick={queueDraft}>Add to approvals</button></div>}</div>{selectedLead && <button className={styles.secondary} disabled={busy} onClick={draftFollowUp}>Draft lead follow-up</button>}<div className={styles.composer}><textarea rows={3} value={copilotInput} onChange={(event)=>setCopilotInput(event.target.value)} placeholder="Ask Teri about this workspace…"/><button className={styles.primary} disabled={busy || !copilotInput.trim()} onClick={askTeri}>Ask Teri</button></div><small className={styles.teriFoot}>Teri prepares. You decide. The approval gate controls what happens next.</small></aside>}
    </div>
  </main>;
}
