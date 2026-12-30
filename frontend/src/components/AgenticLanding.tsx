'use client';

import React, { useState } from 'react';
import { Activity, BarChart3, Bot, Briefcase, Building2, CalendarDays, CheckCircle2, Columns3, History, LayoutDashboard, LineChart, Megaphone, Palette, Search, Settings2, ShieldCheck, Sparkles, Target, Users, Workflow } from 'lucide-react';
import Link from 'next/link';
import { Navbar } from '@/components/Navbar';
import { apiFetch, formatMoney } from '@/lib/api';
import styles from './AgenticLanding.module.css';

const QUICK_PICKS = ['Solar EPC','Dental Clinic','Car Dealership','Real Estate'];
const AGENTS = [
  {name:'Teri™ Co-Pilot',role:'Your operating companion',task:'Summarize today’s priorities for a small sales team.',detail:'Turns workspace context into clear next actions.'},
  {name:'Concierge',role:'Customer conversations',task:'Draft a courteous test-drive confirmation for a new customer.',detail:'Prepares helpful replies and qualification questions.'},
  {name:'Ledger',role:'Billing and approvals',task:'Explain a GST invoice total and what needs approval.',detail:'Uses server-calculated totals and approval gates.'},
  {name:'Scout',role:'Lead discovery',task:'Explain what makes a prospect a good fit for a B2B solar company.',detail:'Organizes prospect signals and evidence.'},
  {name:'Aegis Guard',role:'Security and privacy',task:'Explain why a sales representative sees a masked phone number.',detail:'Supports privacy controls and auditable access.'},
];
const WORKSPACE_MODULES = [
  {name:'Command Centre',detail:'Daily priorities, pipeline signals and work that needs attention.',icon:LayoutDashboard,group:'Workspace'},
  {name:'AI Autopilot',detail:'Prepare governed objectives and action plans for your team.',icon:Sparkles,group:'Workspace'},
  {name:'Lead Discovery',detail:'Organize prospect research and source-attributed evidence.',icon:Search,group:'Revenue CRM'},
  {name:'Lead Intelligence',detail:'Review qualification signals and next-step context.',icon:Target,group:'Revenue CRM'},
  {name:'Leads & Contacts',detail:'Manage customer records with controlled contact visibility.',icon:Users,group:'Revenue CRM'},
  {name:'Companies',detail:'Keep account details and related customer activity together.',icon:Building2,group:'Revenue CRM'},
  {name:'Sales Pipeline',detail:'Track deal stages, values and movement across the team.',icon:Columns3,group:'Revenue CRM'},
  {name:'Opportunities',detail:'Follow commercial cases, forecasts and evidence.',icon:Briefcase,group:'Revenue CRM'},
  {name:'Approvals Gate',detail:'Review sensitive drafts and decisions before release.',icon:ShieldCheck,group:'Operations'},
  {name:'Campaigns & QR',detail:'Prepare customer campaigns and downloadable QR materials.',icon:Megaphone,group:'Operations'},
  {name:'Workflow Studio',detail:'Coordinate repeatable team workflows and governed actions.',icon:Workflow,group:'Operations'},
  {name:'AI Agents',detail:'Explore specialist agents and the tasks they support.',icon:Bot,group:'Operations'},
  {name:'Tasks & Calendar',detail:'Organize follow-ups, assignments and booking links.',icon:CalendarDays,group:'Operations'},
  {name:'Business Intelligence',detail:'Review operational signals and decision-support summaries.',icon:Activity,group:'Insights & Admin'},
  {name:'Analytics & Reports',detail:'Explore workspace performance and available reports.',icon:BarChart3,group:'Insights & Admin'},
  {name:'Audit Trail',detail:'Trace important changes and sensitive access events.',icon:History,group:'Insights & Admin'},
  {name:'Sector Blueprint',detail:'Adapt CRM stages and fields to the way your business works.',icon:Palette,group:'Insights & Admin'},
  {name:'Integrations & Settings',detail:'Manage available connections and workspace controls.',icon:Settings2,group:'Insights & Admin'},
];

const FALLBACK_PLANS = [
  {name:'Basic',price:599,description:'Small teams getting organized'},
  {name:'Growth',price:999,description:'Growing teams and follow-ups'},
  {name:'Professional',price:1999,description:'More people and guided workflows'},
  {name:'Business',price:2999,description:'Multi-team operations'},
  {name:'Enterprise',price:0,description:'Custom scope and deployment'},
];

export function AgenticLanding() {
  const [business, setBusiness] = useState('Solar EPC');
  const [blueprint, setBlueprint] = useState<any>(null);
  const [morphLoading, setMorphLoading] = useState(false);
  const [morphError, setMorphError] = useState('');
  const [activeAgent, setActiveAgent] = useState(0);
  const [sampleReply, setSampleReply] = useState('');
  const [sampleLoading, setSampleLoading] = useState(false);
  const [plans, setPlans] = useState<Array<{name:string;price:number;description:string}>>(FALLBACK_PLANS);

  React.useEffect(() => {
    let active = true;
    apiFetch<any>('/api/v1/billing/pricing?currency=INR')
      .then((result) => {
        if (active && Array.isArray(result?.tiers)) {
          setPlans(result.tiers.map((tier:any) => ({
            name:tier.name,
            price:Number(tier.price || 0),
            description:tier.highlights?.[0] || 'Workspace plan',
          })));
        }
      })
      .catch(() => undefined);
    return () => { active = false; };
  }, []);

  const runMorph = async (value = business) => {
    if (!value.trim()) return;
    setMorphLoading(true);
    setMorphError('');
    try {
      const result = await apiFetch<any>('/api/v1/public/blueprint-preview', {
        method:'POST',
        body:JSON.stringify({business_input:value.trim(),apply_to_workspace:false}),
      });
      setBlueprint(result);
    } catch (error) {
      setMorphError(error instanceof Error ? error.message : 'Blueprint preview is temporarily unavailable.');
      setBlueprint(null);
    } finally {
      setMorphLoading(false);
    }
  };

  React.useEffect(() => {
    void runMorph('Solar EPC');
  }, []);

  const tryAgentTask = async (index = activeAgent) => {
    setActiveAgent(index);
    setSampleLoading(true);
    setSampleReply('');
    try {
      const result = await apiFetch<any>('/api/v1/teri/chat', {
        method:'POST',
        body:JSON.stringify({message:AGENTS[index].task,mode:'public'}),
      });
      setSampleReply(result?.reply || result?.answer || 'The assistant returned no preview.');
    } catch (error) {
      setSampleReply(error instanceof Error ? error.message : 'This sample task is unavailable right now.');
    } finally {
      setSampleLoading(false);
    }
  };

  return (
    <main className={styles.page}>
      <Navbar />
      <section className={styles.hero} id="product">
        <div className={styles.heroGlow}/>
        <div className={styles.heroInner}>
          <div className={styles.heroCopy}>
            <span className={styles.eyebrow}><i/> THE INDUSTRY-ADAPTABLE CRM WORKSPACE</span>
            <h1>Every customer relationship, from first signal to signed deal — in one intelligent workspace.</h1>
            <p className={styles.heroSub}>Profibuis adapts to the way your business works, organizes your pipeline, prepares customer follow-ups and keeps your team in control of important decisions.</p>
            <div className={styles.heroActions}>
              <Link href="/signin/" className={styles.primaryCta}>Sign in to your workspace <span>↗</span></Link>
              <a href="#modules" className={styles.secondaryCta}>Explore all modules <span>↓</span></a>
            </div>
            <div className={styles.heroTrust}><span>18 connected modules</span><span>Industry-aware workflows</span><span>Human review for important actions</span></div>
          </div>
          <div className={styles.heroVisual}>
            <div className={styles.visualTop}><span>WORKSPACE PREVIEW</span><span className={styles.liveBadge}><i/> INDUSTRY-ADAPTABLE</span></div>
            <div className={styles.visualBoard}>
              <div className={styles.boardHead}><div><small>ACTIVE INDUSTRY</small><strong>{blueprint?.sector_label || 'Solar EPC'}</strong></div><div className={styles.boardMark}>P</div></div>
              <div className={styles.miniStages}>
                {(blueprint?.stages || ['New enquiry','Site visit','Quote sent','Approved']).slice(0,4).map((stage:string,index:number)=><div key={stage}><i>{index+1}</i><span>{stage}</span></div>)}
              </div>
              <div className={styles.previewImage}>
                <img
                  src={blueprint?.image_url || blueprint?.visual_image || '/images/niche-solar.jpg'}
                  alt={blueprint ? blueprint.sector_label + ' industry visual' : 'Solar business preview'}
                  onError={(event)=>{const image=event.currentTarget;image.onerror=null;image.src=blueprint?.visual_image || '/images/niche-solar.jpg';image.onerror=()=>{image.onerror=null;image.src='/images/hero-executive.jpg';};}}
                />
                <div className={styles.imageCaption}><span>SECTOR VISUAL</span><b>{blueprint?.client_bot?.bot_name || 'Concierge'}</b></div>
              </div>
              <div className={styles.previewFooter}><span><i/> Blueprint ready to preview</span><span>{blueprint?.morph_seconds ? Number(blueprint.morph_seconds).toFixed(1) + 's model preview' : 'Live preview'}</span></div>
            </div>
            <div className={styles.floatingNote}><b>Human in control</b><span>Draft → Review → Approve</span></div>
          </div>
        </div>
      </section>

      <section className={styles.morphSection} aria-labelledby="morph-title">
        <div className={styles.sectionIntro}>
          <span className={styles.eyebrow}>YOUR INDUSTRY. YOUR CRM.</span>
          <h2 id="morph-title">Morph a workspace around the way you work.</h2>
          <p>Enter your business. Preview its stages, fields, concierge persona and visual identity before applying anything.</p>
        </div>
        <div className={styles.morphPanel}>
          <div className={styles.morphInputRow}>
            <div className={styles.morphInputWrap}><span>⌕</span><input value={business} onChange={(event)=>setBusiness(event.target.value)} onKeyDown={(event)=>{if(event.key==='Enter')void runMorph();}} placeholder="What kind of business do you run?"/></div>
            <button className={styles.primaryCta} onClick={()=>void runMorph()} disabled={morphLoading}>{morphLoading ? 'Morphing…' : 'Morph my workspace'} <span>↗</span></button>
          </div>
          <div className={styles.quickPicks}>{QUICK_PICKS.map((item)=><button key={item} className={business===item ? styles.quickActive : ''} onClick={()=>{setBusiness(item);void runMorph(item);}}>{item}</button>)}</div>
          {morphError && <div className={styles.errorLine}>{morphError}</div>}
          {blueprint && <div className={styles.morphResult}>
            <div><small>PIPELINE STAGES</small><div className={styles.tags}>{(blueprint.stages || []).map((item:string)=><span key={item}>{item}</span>)}</div></div>
            <div><small>TRACKED FIELDS</small><div className={styles.tags}>{(blueprint.fields || []).slice(0,5).map((item:string)=><span key={item}>{item}</span>)}</div></div>
            <div className={styles.persona}><small>AI PERSONA</small><b>{blueprint.client_bot?.bot_name || 'Concierge'}</b><span>{blueprint.client_bot?.bot_role || 'Industry-aware customer assistant'}</span></div>
          </div>}
        </div>
      </section>

      <section className={styles.agentSection} id="agents">
        <div className={styles.sectionIntro}>
          <span className={styles.eyebrow}>SPECIALISTS, WORKING TOGETHER</span>
          <h2>Meet the agents that move work forward.</h2>
          <p>Each agent has a clear role. Try a sample task to see the assistant response directly.</p>
        </div>
        <div className={styles.agentGrid}>
          {AGENTS.map((agent,index)=><button key={agent.name} className={activeAgent===index ? styles.agentActive : styles.agentCard} onClick={()=>{setActiveAgent(index);setSampleReply('');}}>
            <span className={styles.agentNumber}>0{index+1}</span><span className={styles.agentOrb}>{agent.name.slice(0,1)}</span><b>{agent.name}</b><small>{agent.role}</small><p>{agent.detail}</p><span className={styles.agentTry}>Select sample task ↗</span>
          </button>)}
        </div>
        <div className={styles.samplePanel}>
          <div><small>SAMPLE TASK · {AGENTS[activeAgent].name.toUpperCase()}</small><p>{AGENTS[activeAgent].task}</p></div>
          <button className={styles.primaryCta} disabled={sampleLoading} onClick={()=>void tryAgentTask(activeAgent)}>{sampleLoading ? 'Working…' : 'Try Sample Task'} <span>↗</span></button>
          {sampleReply && <div className={styles.sampleReply}>{sampleReply}</div>}
        </div>
      </section>

      <section className={styles.workflowSection} id="workflows">
        <div className={styles.sectionIntro}>
          <span className={styles.eyebrow}>CONTROLLED AUTOMATION</span>
          <h2>Automation that keeps you in the loop.</h2>
          <p>Agents prepare the work. Your team decides what can be approved and released.</p>
        </div>
        <div className={styles.workflowSteps}>
          <div><span>01</span><b>Capture</b><p>New enquiries arrive in the workspace.</p></div>
          <div><span>02</span><b>Understand</b><p>Industry rules shape fields, stages and next steps.</p></div>
          <div><span>03</span><b>Prepare</b><p>Agents draft replies and organize the relevant context.</p></div>
          <div><span>04</span><b>Approve</b><p>People review, edit, approve or reject important actions.</p></div>
        </div>
      </section>

      <section className={styles.moduleSection} id="modules" aria-labelledby="modules-title">
        <div className={styles.sectionIntro}>
          <span className={styles.eyebrow}>ONE CONNECTED WORKSPACE</span>
          <h2 id="modules-title">The tools your customer team uses, working together.</h2>
          <p>Move from customer capture to follow-up, pipeline, approvals and reporting without jumping between disconnected tools.</p>
        </div>
        <div className={styles.moduleGrid}>
          {WORKSPACE_MODULES.map((module,index)=>{
            const Icon = module.icon;
            return <article className={styles.moduleCard} key={module.name}>
              <div className={styles.moduleCardTop}><span className={styles.moduleIcon}><Icon size={18} strokeWidth={1.8}/></span><span className={styles.moduleIndex}>{String(index+1).padStart(2,'0')}</span></div>
              <b>{module.name}</b>
              <p>{module.detail}</p>
              <span className={styles.moduleGroup}>{module.group}</span>
            </article>;
          })}
        </div>
        <div className={styles.moduleFooter}>
          <span><CheckCircle2 size={15}/> One workspace · Role-aware access · Human approval gates</span>
          <Link href="/dashboard/" className={styles.primaryCta}>Explore the workspace <span>↗</span></Link>
        </div>
      </section>

      <section className={styles.pricingSection} id="pricing">
        <div className={styles.sectionIntro}>
          <span className={styles.eyebrow}>SIMPLE WORKSPACE PLANS</span>
          <h2>Start with the team you have today.</h2>
          <p>Current published INR prices are loaded from the billing catalogue. Enterprise is scoped by quote.</p>
        </div>
        <div className={styles.priceGrid}>
          {plans.map((plan:any)=><article key={plan.name} className={styles.priceCard}><b>{plan.name}</b><strong>{plan.name==='Enterprise' ? 'Custom' : formatMoney(Number(plan.price || 0),'INR')}<small>{plan.name==='Enterprise' ? '' : '/ month'}</small></strong><p>{plan.description}</p><Link href={plan.name==='Enterprise' ? 'mailto:support@profibuis.com?subject=Profibuis%20Enterprise' : '/signin/'} className={styles.priceLink}>{plan.name==='Enterprise' ? 'Talk to our team' : 'Sign in to continue'} ↗</Link></article>)}
        </div>
      </section>

      <section className={styles.finalCta} id="how-it-works">
        <span className={styles.eyebrow}>ONE WORKSPACE. CLEAR RESPONSIBILITY.</span>
        <h2>Let agents prepare the work. Keep people in control.</h2>
        <p>Explore the workspace with your own industry blueprint and approval flow.</p>
        <Link href="/signin/" className={styles.primaryCta}>Enter your workspace <span>↗</span></Link>
      </section>
      <footer className={styles.footer}><Link href="/" className={styles.footerBrand}>Profibuis</Link><span>Industry-aware CRM · Human-approved automation</span><div><Link href="/terms">Terms</Link><Link href="/privacy">Privacy</Link><Link href="/status">Platform status</Link></div></footer>
    </main>
  );
}
