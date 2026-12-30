'use client';

import React from 'react';
import {
  Activity, ArrowRight, ArrowUpRight, CalendarClock, CheckCircle2,
  CircleAlert, Layers3, Plus, ShieldCheck, Sparkles, Users,
} from 'lucide-react';

type Lead = {
  id: string; name?: string; company?: string; stage?: string;
  estimated_value?: number | string; currency?: string; bant_score?: number;
  source_channel?: string; updated_at?: string; created_at?: string;
};

const money = (value: number) => new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', maximumFractionDigits: 0,
}).format(Number.isFinite(value) ? value : 0);

const titleCase = (value: string) => value.replace(/[_-]+/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());

export function ExecutiveCommandCenter({
  leads, tasks, objectives, cases, pipelineValue, pendingApprovals, rottingCount,
  sandboxMode, onToggleSandbox, onCreateLead, onOpenLead, onNavigate,
}: {
  leads: Lead[];
  tasks: any[];
  objectives: any[];
  cases: any[];
  pipelineValue: number;
  pendingApprovals: number;
  rottingCount: number;
  sandboxMode: boolean;
  onToggleSandbox: () => void | Promise<void>;
  onCreateLead: () => void;
  onOpenLead: (lead: Lead) => void;
  onNavigate: (view: string) => void;
}) {
  const stageCounts = leads.reduce<Record<string, number>>((acc, lead) => {
    const stage = lead.stage || 'Unassigned';
    acc[stage] = (acc[stage] || 0) + 1;
    return acc;
  }, {});
  const stages = Object.entries(stageCounts).sort((a, b) => b[1] - a[1]).slice(0, 5);
  const maxStageCount = Math.max(1, ...stages.map(([, count]) => count));
  const pendingItems = [
    ...objectives.filter((item) => item.status === 'awaiting_approval').map((item) => ({
      id: String(item.id), title: item.title || item.objective || 'AI objective awaiting review',
      type: 'AI objective',
    })),
    ...cases.filter((item) => item.status === 'pending_review').map((item) => ({
      id: String(item.id), title: item.title || item.subject || 'Business action awaiting review',
      type: 'Approval',
    })),
  ].slice(0, 4);
  const recentLeads = [...leads].slice(0, 5);
  const openTasks = tasks.filter((task) => !['done', 'completed', 'cancelled'].includes(String(task.status || '').toLowerCase())).slice(0, 4);

  return (
    <section className="exec-center" aria-label="Business command centre">
      <div className="exec-welcome">
        <div className="exec-welcome-copy">
          <div className="exec-eyebrow"><span className="exec-live-dot" /> WORKSPACE OVERVIEW</div>
          <h2>Your business, in one clear view.</h2>
          <p>See what is moving, what needs attention, and where your team should focus next.</p>
          <div className="exec-welcome-actions">
            <button className="exec-primary-btn" type="button" onClick={onCreateLead}><Plus size={16} /> Add a lead</button>
            <button className="exec-secondary-btn" type="button" onClick={() => onNavigate('autopilot')}><Sparkles size={16} /> Open AI Autopilot <ArrowRight size={14} /></button>
          </div>
        </div>
        <div className="exec-welcome-aside">
          <div className="exec-orbit" aria-hidden="true"><span /><i /><b /></div>
          <div className="exec-aside-label">PROFIBUIS INTELLIGENCE</div>
          <strong>One workspace.<br />Clearer decisions.</strong>
          <span>Human oversight stays in control.</span>
        </div>
      </div>

      <div className="exec-metric-grid">
        <article className="exec-metric">
          <div className="exec-metric-top"><span>Lead records</span><span className="exec-icon-tile violet"><Users size={17} /></span></div>
          <strong>{leads.length.toLocaleString('en-IN')}</strong>
          <small>Across your current workspace</small>
        </article>
        <article className="exec-metric">
          <div className="exec-metric-top"><span>Pipeline value</span><span className="exec-icon-tile blue"><Layers3 size={17} /></span></div>
          <strong>{money(pipelineValue)}</strong>
          <small>Sum of recorded lead values</small>
        </article>
        <article className="exec-metric">
          <div className="exec-metric-top"><span>Needs review</span><span className="exec-icon-tile amber"><ShieldCheck size={17} /></span></div>
          <strong>{pendingApprovals.toLocaleString('en-IN')}</strong>
          <small>Items awaiting human attention</small>
        </article>
        <article className="exec-metric">
          <div className="exec-metric-top"><span>At-risk leads</span><span className="exec-icon-tile rose"><CircleAlert size={17} /></span></div>
          <strong>{rottingCount.toLocaleString('en-IN')}</strong>
          <small>Records flagged for follow-up</small>
        </article>
      </div>

      <div className="exec-main-grid">
        <article className="exec-panel exec-pipeline-panel">
          <div className="exec-panel-heading">
            <div><span className="exec-kicker">REVENUE CRM</span><h3>Pipeline overview</h3><p>Lead distribution by current stage.</p></div>
            <button className="exec-link-btn" type="button" onClick={() => onNavigate('pipeline')}>Open pipeline <ArrowUpRight size={15} /></button>
          </div>
          {stages.length ? (
            <div className="exec-stage-list">
              {stages.map(([stage, count], index) => (
                <div className="exec-stage-row" key={stage}>
                  <div className="exec-stage-meta"><span>{titleCase(stage)}</span><strong>{count}</strong></div>
                  <div className="exec-stage-track"><span style={{ width: `${(count / maxStageCount) * 100}%` }} data-tone={index % 4} /></div>
                </div>
              ))}
            </div>
          ) : (
            <div className="exec-empty">
              <div className="exec-empty-icon"><Users size={20} /></div>
              <strong>Your pipeline starts here</strong>
              <p>Add your first lead or import an existing list to see your sales stages populate.</p>
              <button className="exec-link-btn" type="button" onClick={onCreateLead}>Create first lead <ArrowRight size={14} /></button>
            </div>
          )}
          <div className="exec-panel-foot"><span>{leads.length} records included</span><span>Workspace data</span></div>
        </article>

        <article className="exec-panel exec-attention-panel">
          <div className="exec-panel-heading">
            <div><span className="exec-kicker">HUMAN-IN-THE-LOOP</span><h3>Needs your attention</h3><p>Actions that should not proceed without review.</p></div>
            <span className="exec-count-pill">{pendingItems.length}</span>
          </div>
          {pendingItems.length ? (
            <div className="exec-attention-list">
              {pendingItems.map((item) => (
                <div className="exec-attention-item" key={item.id}>
                  <span className="exec-attention-mark"><ShieldCheck size={15} /></span>
                  <div><strong>{item.title}</strong><small>{item.type}</small></div>
                  <span className="exec-review-label">Review</span>
                </div>
              ))}
              <button className="exec-link-btn" type="button" onClick={() => onNavigate('autopilot')}>Review queue <ArrowRight size={14} /></button>
            </div>
          ) : (
            <div className="exec-clear-state"><span><CheckCircle2 size={19} /></span><strong>No pending approvals</strong><p>New approval requests will appear here before controlled actions proceed.</p></div>
          )}
        </article>
      </div>

      <div className="exec-main-grid exec-lower-grid">
        <article className="exec-panel">
          <div className="exec-panel-heading">
            <div><span className="exec-kicker">CUSTOMER RELATIONSHIPS</span><h3>Recently added leads</h3><p>Your latest records, from the connected workspace.</p></div>
            <button className="exec-link-btn" type="button" onClick={() => onNavigate('contacts')}>View all <ArrowRight size={14} /></button>
          </div>
          {recentLeads.length ? (
            <div className="exec-lead-list">
              {recentLeads.map((lead) => (
                <button className="exec-lead-row" type="button" key={lead.id} onClick={() => onOpenLead(lead)}>
                  <span className="exec-avatar">{(lead.name || 'L').split(/\s+/).slice(0, 2).map((part) => part[0]).join('').toUpperCase()}</span>
                  <span className="exec-lead-name"><strong>{lead.name || 'Unnamed lead'}</strong><small>{lead.company || lead.source_channel || 'No company recorded'}</small></span>
                  <span className="exec-lead-stage">{titleCase(lead.stage || 'Unassigned')}</span>
                  <strong className="exec-lead-value">{money(Number(lead.estimated_value || 0))}</strong>
                  <ArrowRight className="exec-lead-arrow" size={15} />
                </button>
              ))}
            </div>
          ) : (
            <div className="exec-empty compact"><strong>No leads yet</strong><p>Once your team captures a lead, it will appear in this list.</p></div>
          )}
        </article>

        <article className="exec-panel">
          <div className="exec-panel-heading">
            <div><span className="exec-kicker">TEAM EXECUTION</span><h3>Upcoming work</h3><p>Open tasks from your workspace.</p></div>
            <button className="exec-link-btn" type="button" onClick={() => onNavigate('tasks')}>Task centre <ArrowRight size={14} /></button>
          </div>
          {openTasks.length ? (
            <div className="exec-task-list">
              {openTasks.map((task, index) => (
                <div className="exec-task-row" key={task.id || index}>
                  <span className="exec-task-icon"><CalendarClock size={15} /></span>
                  <div><strong>{task.title || task.name || 'Untitled task'}</strong><small>{task.due_date || task.due_at || task.status || 'Open task'}</small></div>
                </div>
              ))}
            </div>
          ) : (
            <div className="exec-empty compact"><strong>Nothing scheduled here yet</strong><p>Tasks created by your team will appear in this space.</p></div>
          )}
        </article>
      </div>

      <div className="exec-footer-strip">
        <div><Activity size={16} /><span><strong>Workspace pulse</strong> · Figures update from the connected workspace APIs.</span></div>
        <button type="button" className={`exec-environment ${sandboxMode ? 'sandbox' : ''}`} onClick={() => void onToggleSandbox()}>
          <span /> {sandboxMode ? 'Sandbox environment' : 'Production environment'}
        </button>
      </div>
    </section>
  );
}
