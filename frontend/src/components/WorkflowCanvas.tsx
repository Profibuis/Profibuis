'use client';

import React, { useEffect, useState } from 'react';
import { GitBranch, Play, Plus, Save, Sparkles, Trash2 } from 'lucide-react';
import { apiFetch } from '@/lib/api';

interface WorkflowNode {
  id: string;
  type: 'trigger' | 'condition' | 'ai_agent' | 'delay' | 'approval_gate' | 'webhook';
  label: string;
  engine: string;
  config: string;
  x?: number;
  y?: number;
}

const NODE_COLORS: Record<string, string> = {
  trigger: '#4F46E5',
  condition: '#0284C7',
  ai_agent: '#059669',
  delay: '#D97706',
  approval_gate: '#E11D48',
  webhook: '#7C3AED',
};

export function WorkflowCanvas({
  workflows,
  xrayLogs,
  onRefresh,
  onBanner,
}: {
  workflows: any[];
  xrayLogs: any[];
  onRefresh: () => void;
  onBanner: (msg: string) => void;
}) {
  const [selectedId, setSelectedId] = useState<string>('');
  const [nodes, setNodes] = useState<WorkflowNode[]>([]);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [nlPrompt, setNlPrompt] = useState(
    'When a high-fit inquiry arrives on WhatsApp, check opt-out shield, score BANT, wait 24h if no booking, then request owner approval.'
  );
  const [generating, setGenerating] = useState(false);

  const activeWf = workflows.find((w) => w.id === selectedId) || workflows[0];

  useEffect(() => {
    if (activeWf) {
      setSelectedId(activeWf.id);
      const loaded: WorkflowNode[] = Array.isArray(activeWf.nodes) && activeWf.nodes.length
        ? activeWf.nodes
        : (activeWf.steps || []).map((s: any, idx: number) => ({
            id: `n${idx + 1}`,
            type: idx === 0 ? 'trigger' : 'ai_agent',
            label: s.action || 'Autonomous Step',
            engine: s.agent || 'Sales Concierge',
            config: idx === 0 ? activeWf.trigger_event || 'lead.inbound' : `step=${idx + 1}`,
          }));
      setNodes(loaded);
      setSelectedNodeId(loaded[0]?.id || null);
    }
  }, [activeWf?.id, workflows.length]);

  const selectedNode = nodes.find((n) => n.id === selectedNodeId) || null;

  function addNode(type: WorkflowNode['type']) {
    const id = `n${Date.now().toString().slice(-4)}`;
    const defaults: Record<WorkflowNode['type'], { label: string; engine: string; config: string }> = {
      trigger: { label: 'Event Trigger', engine: 'Pulse Dispatcher', config: 'lead.inbound' },
      condition: { label: 'Evaluate BANT & Takeover', engine: 'Aegis Shield', config: 'bant >= 75' },
      ai_agent: { label: 'Generate Catalog Reply', engine: 'Sales Concierge', config: 'verify_price=true' },
      delay: { label: 'Wait SLA Window', engine: 'Lifecycle Retain', config: 'delay=24h' },
      approval_gate: { label: 'Human Approval Checkpoint', engine: 'Revenue Command', config: 'require_owner=true' },
      webhook: { label: 'Dispatch Webhook', engine: 'Data Bridge', config: 'event.dispatch' },
    };
    const next = [...nodes, { id, type, ...defaults[type] }];
    setNodes(next);
    setSelectedNodeId(id);
  }

  async function handleSaveGraph() {
    if (!activeWf) return;
    const edges = nodes.slice(0, -1).map((n, i) => ({ from: n.id, to: nodes[i + 1].id }));
    await apiFetch(`/api/v1/os/workflows/${activeWf.id}/graph`, {
      method: 'PUT',
      body: JSON.stringify({ nodes, edges }),
    });
    onBanner(`Saved visual workflow graph (${nodes.length} nodes).`);
    onRefresh();
  }

  async function handleRunWorkflow() {
    if (!activeWf) return;
    const res = await apiFetch(`/api/v1/enterprise/workflows/${activeWf.id}/run`, { method: 'POST' });
    onBanner(`Workflow "${activeWf.name}" executed cleanly (Run #${res.run_count}).`);
    onRefresh();
  }

  async function handleGenerateNl() {
    if (!nlPrompt.trim()) return;
    setGenerating(true);
    try {
      const created = await apiFetch('/api/v1/os/workflows/generate', {
        method: 'POST',
        body: JSON.stringify({ prompt: nlPrompt }),
      });
      onBanner(`Generated visual workflow "${created.name}".`);
      await onRefresh();
      setSelectedId(created.id);
    } finally {
      setGenerating(false);
    }
  }

  return (
    <div style={{ display: 'grid', gap: 18 }}>
      {/* Natural-Language Workflow Generator */}
      <div className="card">
        <div className="eyebrow"><Sparkles size={13} /> Natural-Language Visual Workflow Generator</div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <input
            aria-label="Describe workflow automation in plain English"
            className="input"
            style={{ flex: '1 1 360px' }}
            value={nlPrompt}
            onChange={(e) => setNlPrompt(e.target.value)}
            placeholder="Describe triggers, conditions, AI actions, delays, and approval gates..."
          />
          <button type="button" className="btn btn-primary btn-sm" onClick={handleGenerateNl} disabled={generating}>
            <GitBranch size={14} /> {generating ? 'Generating...' : 'Generate Visual Flow'}
          </button>
        </div>
      </div>

      {/* Interactive Node Canvas + Inspector */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 14 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
            <strong style={{ fontSize: 15 }}>Workflow Canvas:</strong>
            <select
              aria-label="Select workflow"
              className="select"
              style={{ width: 'auto', minWidth: 240 }}
              value={activeWf?.id || ''}
              onChange={(e) => setSelectedId(e.target.value)}
            >
              {workflows.map((w) => (
                <option key={w.id} value={w.id}>
                  {w.name} (Runs: {w.run_count})
                </option>
              ))}
            </select>
          </div>

          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <button type="button" className="btn btn-secondary btn-sm" onClick={handleSaveGraph}>
              <Save size={13} /> Save Graph
            </button>
            <button type="button" className="btn btn-primary btn-sm" onClick={handleRunWorkflow}>
              <Play size={13} /> Execute Flow
            </button>
          </div>
        </div>

        {/* Add Node Palette */}
        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 12 }}>
          {(
            [
              ['trigger', 'Trigger'],
              ['condition', 'Condition'],
              ['ai_agent', 'AI Engine'],
              ['delay', 'Delay'],
              ['approval_gate', 'Approval Gate'],
              ['webhook', 'Webhook'],
            ] as const
          ).map(([t, label]) => (
            <button key={t} type="button" className="btn btn-secondary btn-sm" onClick={() => addNode(t)}>
              <Plus size={12} /> {label}
            </button>
          ))}
        </div>

        {/* Visual Dotted Canvas */}
        <div className="wf-canvas">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 'max-content', padding: '12px 4px' }}>
            {nodes.map((node, idx) => {
              const color = NODE_COLORS[node.type] || '#4F46E5';
              const isSelected = node.id === selectedNodeId;
              return (
                <React.Fragment key={node.id}>
                  <button
                    type="button"
                    onClick={() => setSelectedNodeId(node.id)}
                    style={{
                      textAlign: 'left',
                      minWidth: 200,
                      maxWidth: 220,
                      background: 'var(--bg-surface)',
                      border: `1.5px solid ${isSelected ? color : 'var(--border-hairline)'}`,
                      borderLeft: `4px solid ${color}`,
                      borderRadius: 12,
                      padding: '12px 14px',
                      cursor: 'pointer',
                      boxShadow: isSelected ? 'var(--shadow-md)' : 'var(--shadow-ambient)',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                      <span className="mono" style={{ fontSize: 10, fontWeight: 700, textTransform: 'uppercase', color }}>
                        {node.type.replace('_', ' ')}
                      </span>
                      <span className="mono" style={{ fontSize: 10, color: 'var(--ink-muted)' }}>#{idx + 1}</span>
                    </div>
                    <div style={{ fontSize: 13, fontWeight: 700, color: 'var(--ink-primary)', marginBottom: 3 }}>
                      {node.label}
                    </div>
                    <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>{node.engine}</div>
                  </button>
                  {idx < nodes.length - 1 && (
                    <svg width="28" height="16" viewBox="0 0 28 16" fill="none" style={{ flexShrink: 0 }}>
                      <path d="M2 8h22m-5-5l5 5-5 5" stroke="var(--ink-muted)" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  )}
                </React.Fragment>
              );
            })}
          </div>
        </div>

        {/* Selected Node Config Editor & Live Execution Trace */}
        <div className="grid-2" style={{ marginTop: 16, alignItems: 'start' }}>
          <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
            <div className="eyebrow">Node Inspector</div>
            {selectedNode ? (
              <div style={{ display: 'grid', gap: 10 }}>
                <input
                  className="input"
                  value={selectedNode.label}
                  onChange={(e) =>
                    setNodes(nodes.map((n) => (n.id === selectedNode.id ? { ...n, label: e.target.value } : n)))
                  }
                  placeholder="Node title"
                />
                <input
                  className="input mono"
                  value={selectedNode.config}
                  onChange={(e) =>
                    setNodes(nodes.map((n) => (n.id === selectedNode.id ? { ...n, config: e.target.value } : n)))
                  }
                  placeholder="Rule / configuration expression"
                />
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: 12, color: 'var(--ink-muted)' }}>Engine: <strong>{selectedNode.engine}</strong></span>
                  {nodes.length > 1 && (
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      onClick={() => {
                        const filtered = nodes.filter((n) => n.id !== selectedNode.id);
                        setNodes(filtered);
                        setSelectedNodeId(filtered[0]?.id || null);
                      }}
                    >
                      <Trash2 size={12} /> Remove Node
                    </button>
                  )}
                </div>
              </div>
            ) : (
              <p style={{ fontSize: 13, margin: 0 }}>Click any node on the canvas to configure its parameters.</p>
            )}
          </div>

          <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
            <div className="eyebrow">Recent Workflow Execution Logs</div>
            <div style={{ display: 'grid', gap: 8, maxHeight: 170, overflowY: 'auto' }}>
              {xrayLogs.slice(0, 4).map((l) => (
                <div key={l.id} className="evidence-box" style={{ background: 'var(--bg-surface)', padding: '8px 11px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11.5 }}>
                    <strong>{l.action_name}</strong>
                    <span className="mono">{l.latency_ms}ms</span>
                  </div>
                  <div style={{ fontSize: 12, color: 'var(--ink-secondary)', marginTop: 2 }}>{l.output_summary}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
