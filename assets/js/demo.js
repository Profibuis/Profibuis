/**
 * VALUEOS — Interactive AI Auto-MCP & Opportunity Case Sandbox
 */
(function () {
  const PRESETS = {
    material: {
      projectName: 'Apex Sheet Metal — Q4 Margin Audit',
      content:
        'Compare CNC job estimates against actual stainless steel sheet purchases, shop-floor scrap logs, and completed batch quantities from our Excel and accounting CSV exports. Identify where material-cost variance is leaking margin.',
      caseData: {
        title: 'Material Consumption Above Approved Job Estimates',
        issue:
          '14 completed CNC fabrication batches exceeded estimated sheet consumption by 11.4% on average, concentrated on 3mm SS-304 jobs.',
        evidence:
          'Job estimate sheet (12 jobs), purchase invoice ledger, and operator scrap/rework notes.',
        confidence: 'Medium — supplier gauge tolerance & offcut logging require owner check',
        forecast: '8%–11% variance reduction (Illustrative)',
        impact: 'Estimated material-cost variance recovery across recurring sheet jobs (calculated from customer-approved unit cost).',
        effort: '4 hrs/week over 3 weeks (Supervisor + Buyer)',
        risks: 'Product mix shift, alloy price fluctuation, or unrecorded offcut reuse.',
        interventions: [
          'Audit CNC nesting / cutting plans & standardize offcut tracking',
          'Verify incoming sheet gauge from primary supplier',
          'Mandate scrap reason codes on batches > 5% variance'
        ],
        verifiedText: 'Verified -9.2% material variance across 16 comparable jobs (mix-adjusted)'
      }
    },
    dealership: {
      projectName: 'City Motors — WhatsApp Lead & Test-Drive Pipeline',
      content:
        'Connect inbound WhatsApp car inquiries, qualify customer budget and preferred model automatically, book test-drive slots with VIN tracking, and alert sales reps for stalled quotes after 48 hours.',
      caseData: {
        title: 'Slow WhatsApp Replies & Missed Test-Drive Follow-Ups',
        issue:
          '38% of weekend WhatsApp vehicle inquiries waited over 4 hours for a response, and 19 test-drive quotes had no scheduled follow-up.',
        evidence:
          'WhatsApp inquiry log, showroom test-drive sheet, and quote follow-up history.',
        confidence: 'High — verified directly from timestamped message and booking logs',
        forecast: '20%–30% faster lead response & higher test-drive show rate (Illustrative)',
        impact: 'Captures hot weekend buyers instantly and ensures no quoted test drive goes cold.',
        effort: '2 hrs setup review (Showroom Manager)',
        risks: 'Customer opt-out rules and holiday showroom hours require explicit approval.',
        interventions: [
          'Enable instant WhatsApp qualification & test-drive booking (with rep alert)',
          'Schedule 48-hour stalled-quote follow-up drafts for manager approval',
          'Auto-attach Vehicle Model, VIN, and Trade-In fields to every deal card'
        ],
        verifiedText: 'Verified median WhatsApp reply under 30s & +24% completed test drives'
      }
    },
    realestate: {
      projectName: 'Horizon Realty — Buyer Matching & Site-Visit Follow-Ups',
      content:
        'Automatically adapt CRM fields for locality, property budget, and site-visit slots; reply to WhatsApp listing inquiries, update deal stages, and draft stalled-lead follow-ups for broker approval.',
      caseData: {
        title: 'Unqualified Inquiries & Cold Site-Visit Leads',
        issue:
          'Brokers spent 9+ hours/week manually asking basic budget and locality questions on WhatsApp while warm post-visit leads went uncontacted.',
        evidence:
          'Inbound property portal leads, WhatsApp chat exports, and site-visit calendar.',
        confidence: 'High — matched against active property inventory & visit records',
        forecast: '6–9 hrs/week saved & faster site-visit conversion (Illustrative)',
        impact: 'Lets brokers focus on high-intent site visits while keeping every follow-up on track.',
        effort: '2 hrs initial template confirmation (Lead Broker)',
        risks: 'Listing price updates must remain human-approved before sharing with buyers.',
        interventions: [
          'Auto-qualify WhatsApp leads by locality, budget, and move-in date',
          'Trigger site-visit reminders 3 hours before appointment',
          'Activate plain-English manager chat for daily pipeline summaries'
        ],
        verifiedText: 'Verified 7.5 hrs/week saved & 100% post-visit follow-up completion'
      }
    },
    labour: {
      projectName: 'Precision Turning Co. — Rush Order & Change Request Review',
      content:
        'Analyze quotation-to-completion labour hours, rush freight invoices, and unbilled customer change requests across recurring machine-shop orders in accounting exports and production logs.',
      caseData: {
        title: 'Unbilled Change Requests & Rush-Order Labour Variance',
        issue:
          'Mid-production spec revisions and expedite requests added 18.5 extra setup hours/week without triggering change-order billing.',
        evidence:
          'Sales quotes, timecard logs, rush courier invoices, and email revision timestamps.',
        confidence: 'High — cross-checked against signed delivery challans',
        forecast: '4%–6% net job margin recovery (Illustrative)',
        impact: 'Captures unbilled engineering revisions and reduces unplanned overtime setups.',
        effort: '3 hrs/week (Operations Lead + Finance)',
        risks: 'Customer pushback on formal change-order pricing; seasonal rush spikes.',
        interventions: [
          'Enforce change-request sign-off gate before shop-floor rework',
          'Introduce rush-tier surcharge rule in quotation template',
          'Re-sequence setup batches to group repeat tooling'
        ],
        verifiedText: 'Verified +4.8% quote-to-actual margin accuracy over 30-day baseline'
      }
    },
    software: {
      projectName: 'ValueOS Cloud Ops — Project Repository & Spend Alignment',
      content:
        'Inspect Git repository config, Google Cloud billing CSV exports, and support ticket logs to detect idle compute environments and unowned deployment bottlenecks.',
      caseData: {
        title: 'Unowned Staging Services & Idle Build Runners',
        issue:
          'Non-production cloud instances and duplicate API workers remained active outside deployment windows.',
        evidence:
          'Repository CI/CD workflow files, Cloud Billing CSV export, and incident logs.',
        confidence: 'High — deterministic resource-tag correlation',
        forecast: '15%–22% non-prod infra reduction (Illustrative)',
        impact: 'Eliminates idle compute waste without touching production latency or SLA.',
        effort: '2 hrs engineering review',
        risks: 'Scheduled nightly QA jobs may depend on one staging cluster.',
        interventions: [
          'Attach auto-scale-to-zero policy on Cloud Run staging services',
          'Assign explicit owner tags to every cloud project resource',
          'Consolidate duplicate CI artifact caches'
        ],
        verifiedText: 'Verified -19.4% non-prod spend with zero QA pipeline failures'
      }
    }
  };

  // Catalog of MCP servers that our AI model selects dynamically based on content
  const MCP_CATALOG = [
    {
      id: 'mcp://csv-schema-normalizer',
      keywords: ['csv', 'excel', 'spreadsheet', 'export', 'table', 'bom', 'estimate', 'sheet'],
      scope: 'read:tabular_exports',
      description: 'Normalizes jobs, SKUs, units, and date windows from uploaded CSV/Excel files.'
    },
    {
      id: 'mcp://erp-purchase-ledger',
      keywords: ['purchase', 'invoice', 'accounting', 'quickbooks', 'tally', 'erp', 'material', 'cost', 'billing', 'supplier'],
      scope: 'read:po_and_invoices',
      description: 'Correlates material purchase prices and vendor invoices against job estimates.'
    },
    {
      id: 'mcp://shopfloor-production-log',
      keywords: ['scrap', 'rework', 'cnc', 'shop-floor', 'production', 'labour', 'hours', 'setup', 'turning', 'batch'],
      scope: 'read:production_events',
      description: 'Extracts batch yields, scrap reason codes, and actual vs planned machine hours.'
    },
    {
      id: 'mcp://quote-change-order-mcp',
      keywords: ['quote', 'quotation', 'change', 'unbilled', 'rush', 'freight', 'order', 'challan', 'margin'],
      scope: 'read:quotes_and_revisions',
      description: 'Flags unbilled scope changes and expedite costs between quote and invoice.'
    },
    {
      id: 'mcp://cloud-repo-telemetry',
      keywords: ['git', 'repo', 'cloud', 'google', 'billing', 'ci/cd', 'compute', 'deployment', 'ticket', 'api'],
      scope: 'read:infra_usage_metadata',
      description: 'Inspects project manifests, cloud billing CSVs, and service ownership tags.'
    },
    {
      id: 'mcp://whatsapp-lead-qualifier',
      keywords: ['whatsapp', 'lead', 'inquiry', 'inquiries', 'test-drive', 'test drive', 'booking', 'site-visit', 'site visit', 'follow-up', 'follow-ups', 'realty', 'motors', 'dealership', 'clinic', 'crm'],
      scope: 'write:lead_drafts_with_approval',
      description: 'Qualifies inbound WhatsApp leads, updates industry fields, and prepares follow-up drafts for owner approval.'
    },
    {
      id: 'mcp://industry-schema-adapter',
      keywords: ['vin', 'dealership', 'locality', 'property', 'clinic', 'appointment', 'pipeline', 'stages', 'crm', 'fields'],
      scope: 'configure:sector_pipeline_fields',
      description: 'Reshapes deal stages and custom fields automatically when you choose your business sector.'
    },
    {
      id: 'mcp://evidence-baseline-ledger',
      keywords: [], // Always mounted by VALUEOS for audit trail & baseline integrity
      alwaysMount: true,
      scope: 'write:opportunity_audit_log',
      description: 'Records agreed baseline rules, owner approvals, and post-change outcome proof.'
    }
  ];

  let currentPresetKey = 'material';
  let uploadedCsvHeaders = [];
  let actionApproved = false;

  const projectInput = document.getElementById('project-name');
  const contentInput = document.getElementById('user-content');
  const csvInput = document.getElementById('csv-upload');
  const csvStatus = document.getElementById('csv-preview-status');
  const runBtn = document.getElementById('run-analysis-btn');
  const mcpSummary = document.getElementById('mcp-resolution-summary');
  const mcpList = document.getElementById('mcp-server-list');

  const metricForecast = document.getElementById('metric-forecast');
  const metricAction = document.getElementById('metric-action');
  const metricVerified = document.getElementById('metric-verified');

  const ocTitle = document.getElementById('oc-title');
  const ocIssue = document.getElementById('oc-issue');
  const ocEvidence = document.getElementById('oc-evidence');
  const ocConfidence = document.getElementById('oc-confidence');
  const bcImpact = document.getElementById('bc-impact');
  const bcEffort = document.getElementById('bc-effort');
  const bcRisks = document.getElementById('bc-risks');
  const interventionSelect = document.getElementById('intervention-select');
  const approveBtn = document.getElementById('approve-action-btn');
  const verifyBtn = document.getElementById('verify-outcome-btn');
  const outcomeLog = document.getElementById('outcome-log');

  if (!projectInput || !contentInput) return;

  // Load initial preset
  applyPreset('material');

  // Preset buttons
  document.querySelectorAll('[data-preset]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-preset]').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      applyPreset(btn.getAttribute('data-preset'));
    });
  });

  // CSV upload parser (client-side only)
  if (csvInput) {
    csvInput.addEventListener('change', (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const text = String(reader.result || '');
        const firstLine = text.split(/\r?\n/)[0] || '';
        uploadedCsvHeaders = firstLine
          .split(',')
          .map((h) => h.trim().replace(/^["']|["']$/g, ''))
          .filter(Boolean);
        const rowCount = Math.max(0, text.split(/\r?\n/).filter((l) => l.trim()).length - 1);
        csvStatus.textContent = `Loaded "${file.name}" (${rowCount} rows, columns: ${uploadedCsvHeaders.slice(0, 6).join(', ')}${uploadedCsvHeaders.length > 6 ? '...' : ''})`;
        runAnalysis();
      };
      reader.readAsText(file);
    });
  }

  runBtn.addEventListener('click', runAnalysis);

  approveBtn.addEventListener('click', () => {
    actionApproved = true;
    const owner = document.getElementById('owner-input').value.trim() || 'Assigned Owner';
    const actionText = interventionSelect.value;
    metricAction.textContent = 'Approved by Owner';
    metricAction.className = 'val highlight-teal';
    verifyBtn.disabled = false;
    outcomeLog.textContent = `Approved: "${actionText}" assigned to ${owner}. Ready for post-intervention verification.`;
  });

  verifyBtn.addEventListener('click', () => {
    if (!actionApproved) return;
    const preset = PRESETS[currentPresetKey] || PRESETS.material;
    metricVerified.textContent = preset.caseData.verifiedText;
    outcomeLog.textContent =
      `Outcome Verified & Recorded: ${preset.caseData.verifiedText}. Forecast and realised impact remain stored separately in the Evidence Ledger.`;
  });

  function applyPreset(key) {
    currentPresetKey = key;
    const preset = PRESETS[key];
    projectInput.value = preset.projectName;
    contentInput.value = preset.content;
    uploadedCsvHeaders = [];
    if (csvStatus) {
      csvStatus.textContent = 'Using built-in sample export (or upload your own CSV above).';
    }
    runAnalysis();
  }

  function runAnalysis() {
    const combinedText = `${projectInput.value} ${contentInput.value} ${uploadedCsvHeaders.join(' ')}`.toLowerCase();
    const mounted = [];
    const skipped = [];

    MCP_CATALOG.forEach((srv) => {
      if (srv.alwaysMount) {
        mounted.push({
          ...srv,
          matchedSignals: ['baseline_governance']
        });
        return;
      }
      const hits = srv.keywords.filter((kw) => combinedText.includes(kw));
      if (hits.length > 0) {
        mounted.push({ ...srv, matchedSignals: hits });
      } else {
        skipped.push(srv);
      }
    });

    // Guarantee at least csv-schema-normalizer if user typed a short custom prompt
    if (mounted.length === 1) {
      const fallback = MCP_CATALOG[0];
      mounted.unshift({ ...fallback, matchedSignals: ['default_project_context'] });
      const idx = skipped.findIndex((s) => s.id === fallback.id);
      if (idx >= 0) skipped.splice(idx, 1);
    }

    renderMcpResolution(mounted, skipped);
    renderOpportunityCase(combinedText, mounted);
  }

  function renderMcpResolution(mounted, skipped) {
    mcpSummary.innerHTML =
      `<strong>AI Auto-MCP Engine:</strong> Scanned project &amp; user content &rarr; automatically mounted <strong>${mounted.length}</strong> relevant MCP server(s) and skipped <strong>${skipped.length}</strong> unneeded server(s) with zero manual setup.`;

    mcpList.innerHTML = '';

    mounted.forEach((srv) => {
      const el = document.createElement('div');
      el.className = 'mcp-server-item mounted';
      el.innerHTML = `
        <div class="mcp-server-top">
          <span class="mcp-server-name">${escapeHtml(srv.id)}</span>
          <span class="badge badge-emerald">AUTO-MOUNTED</span>
        </div>
        <div style="font-size: 0.86rem; color: var(--text-secondary);">${escapeHtml(srv.description)}</div>
        <div style="display:flex; flex-wrap:wrap; gap:8px; font-family: var(--font-mono); font-size: 0.74rem; color: var(--text-muted);">
          <span>Scope: <strong style="color:var(--accent-cyan);">${escapeHtml(srv.scope)}</strong></span>
          <span>&bull; Signals: ${escapeHtml(srv.matchedSignals.slice(0, 4).join(', '))}</span>
        </div>
      `;
      mcpList.appendChild(el);
    });

    skipped.forEach((srv) => {
      const el = document.createElement('div');
      el.className = 'mcp-server-item';
      el.style.opacity = '0.68';
      el.innerHTML = `
        <div class="mcp-server-top">
          <span class="mcp-server-name">${escapeHtml(srv.id)}</span>
          <span class="badge badge-amber">SKIPPED (NOT NEEDED)</span>
        </div>
        <div style="font-size: 0.82rem; color: var(--text-muted);">Excluded automatically to preserve least-privilege access.</div>
      `;
      mcpList.appendChild(el);
    });
  }

  function renderOpportunityCase(combinedText, mounted) {
    const preset = PRESETS[currentPresetKey] || PRESETS.material;
    const c = preset.caseData;

    actionApproved = false;
    verifyBtn.disabled = true;
    metricAction.textContent = 'Pending Human Review';
    metricAction.className = 'val highlight-amber';
    metricVerified.textContent = 'Not Yet Measured';
    outcomeLog.textContent = 'Awaiting explicit human approval before any operational change.';

    metricForecast.textContent = c.forecast;
    ocTitle.textContent = c.title;
    ocIssue.textContent = c.issue;
    ocEvidence.textContent =
      uploadedCsvHeaders.length > 0
        ? `Uploaded CSV columns (${uploadedCsvHeaders.slice(0, 5).join(', ')}) + ${mounted.length} Auto-MCP sources.`
        : c.evidence;
    ocConfidence.textContent = `Confidence: ${c.confidence}`;
    bcImpact.textContent = c.impact;
    bcEffort.textContent = c.effort;
    bcRisks.textContent = c.risks;

    interventionSelect.innerHTML = '';
    c.interventions.forEach((item) => {
      const opt = document.createElement('option');
      opt.value = item;
      opt.textContent = item;
      interventionSelect.appendChild(opt);
    });
  }

  function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, (c) => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[c]));
  }
})();
