/**
 * VALUEOS — Core Site Interactivity
 */
(function () {
  // 1. Mobile Navigation Toggle
  const toggleBtn = document.querySelector('[data-mobile-toggle]');
  const navLinks = document.querySelector('[data-nav-links]');
  if (toggleBtn && navLinks) {
    toggleBtn.addEventListener('click', () => {
      const isOpen = navLinks.classList.toggle('open');
      toggleBtn.setAttribute('aria-expanded', String(isOpen));
    });
  }

  // 2. Scroll Reveal Observer
  const reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && reveals.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );
    reveals.forEach((el) => observer.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add('is-visible'));
  }

  // 3. Interactive Hero Loop Nodes (index.html)
  const loopNodes = document.querySelectorAll('[data-loop-step]');
  const loopDetail = document.querySelector('[data-loop-detail]');
  const stepDescriptions = {
    '01': '01 DISCOVER — ValueOS ingests your existing exports and auto-mounts context-relevant MCP servers to pinpoint measurable margin or cost leakage.',
    '02': '02 BASELINE — Before any change is made, you and your team agree on the exact baseline window, formula, and exclusions.',
    '03': '03 PRIORITISE — Opportunities are ranked by expected value, data confidence, owner effort, risk, and time-to-impact.',
    '04': '04 IMPLEMENT — A named owner executes an approved operational intervention with human sign-off at every step.',
    '05': '05 VERIFY — Post-intervention outcomes are compared like-for-like against the baseline to produce an auditable proof record.'
  };

  if (loopNodes.length && loopDetail) {
    loopNodes.forEach((node) => {
      node.addEventListener('click', () => {
        loopNodes.forEach((n) => n.classList.remove('active'));
        node.classList.add('active');
        const key = node.getAttribute('data-loop-step');
        if (stepDescriptions[key]) {
          loopDetail.textContent = stepDescriptions[key];
        }
      });
    });
  }

  // 4. Interactive Industry Auto-Adapter (index.html)
  const industryButtons = document.querySelectorAll('[data-industry]');
  const industryFields = document.getElementById('adapter-fields');
  const industryStages = document.getElementById('adapter-stages');
  const industryFlows = document.getElementById('adapter-flows');
  const industrySummary = document.getElementById('adapter-summary');

  const INDUSTRY_DATA = {
    dealership: {
      summary: 'Tailored for local car & bike dealerships: tracks vehicle inquiries, test drives, trade-ins, and instant WhatsApp follow-ups.',
      fields: ['Vehicle Model & Variant', 'VIN / Stock Number', 'Test-Drive Date & Time', 'Trade-In / Loan Status', 'Budget Range'],
      stages: ['WhatsApp Inquiry', 'Qualified Lead', 'Test Drive Booked', 'Quote Sent', 'Closed Won'],
      flows: [
        'Replies to new WhatsApp inquiries in under 30 seconds and checks budget & preferred model',
        'Sends automated test-drive reminders and alerts the sales rep when a customer confirms',
        'Flags stalled quotes after 48 hours and drafts a polite follow-up for owner approval'
      ]
    },
    realestate: {
      summary: 'Tailored for property agencies & brokers: matches buyer budgets to listings, schedules site visits, and prevents leads from going cold.',
      fields: ['Preferred Locality', 'Property Type (2BHK / Villa / Plot)', 'Budget Band', 'Site Visit Slot', 'Loan Pre-Approval'],
      stages: ['Inbound Inquiry', 'Requirement Checked', 'Site Visit Scheduled', 'Negotiation', 'Deal Closed'],
      flows: [
        'Asks inbound WhatsApp leads for preferred area, budget, and move-in timeline automatically',
        'Books site visits onto the agent calendar and shares property brochures instantly',
        'Pings the broker in plain English with stalled buyer follow-ups ready for one-click approval'
      ]
    },
    clinic: {
      summary: 'Tailored for service clinics & coaching institutes: handles appointment booking, visit reminders, and post-visit follow-ups safely.',
      fields: ['Service / Consultation Type', 'Preferred Doctor or Mentor', 'Appointment Slot', 'First-Time vs Repeat', 'Follow-Up Due Date'],
      stages: ['Inquiry Received', 'Slot Confirmed', 'Visit Completed', 'Care / Batch Plan', 'Follow-Up'],
      flows: [
        'Answers common timing, fee, and location questions on WhatsApp and books open slots',
        'Sends gentle appointment reminders to cut down no-shows without manual front-desk calls',
        'Requests feedback reviews after completed visits and reminds staff of due follow-ups'
      ]
    },
    manufacturing: {
      summary: 'Tailored for small & mid-sized manufacturers: tracks custom job quotes, material costs, scrap rates, and unbilled changes.',
      fields: ['Job / Batch ID', 'Material Grade & Quantity', 'Estimated vs Actual Cost', 'Scrap / Rework Notes', 'Delivery Deadline'],
      stages: ['Quote Issued', 'Order Confirmed', 'In Production', 'Quality Check', 'Delivered & Billed'],
      flows: [
        'Spots jobs where actual steel or material use is running higher than the original quote',
        'Flags unbilled customer design changes before dispatch so extra work is not lost',
        'Tracks before-and-after savings against an agreed baseline so gains are clearly proven'
      ]
    }
  };

  function renderIndustry(key) {
    const data = INDUSTRY_DATA[key];
    if (!data || !industryFields || !industryStages || !industryFlows) return;

    if (industrySummary) industrySummary.textContent = data.summary;

    industryFields.innerHTML = data.fields
      .map((f) => `<span class="tag-item">${escapeHtml(f)}</span>`)
      .join('');

    industryStages.innerHTML = data.stages
      .map((s, idx) =>
        `<span class="stage-pill">${escapeHtml(s)}</span>` +
        (idx < data.stages.length - 1 ? '<span class="stage-arrow" aria-hidden="true">&rarr;</span>' : '')
      )
      .join('');

    industryFlows.innerHTML = data.flows
      .map((item) => `<li>${escapeHtml(item)}</li>`)
      .join('');
  }

  if (industryButtons.length && industryFields) {
    renderIndustry('dealership');
    industryButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        industryButtons.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        renderIndustry(btn.getAttribute('data-industry'));
      });
    });
  }

  // 5. Generic Tab Switcher
  document.querySelectorAll('[data-tab-group]').forEach((group) => {
    const buttons = group.querySelectorAll('[data-tab-target]');
    const panels = group.querySelectorAll('[data-tab-panel]');
    buttons.forEach((btn) => {
      btn.addEventListener('click', () => {
        const target = btn.getAttribute('data-tab-target');
        buttons.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        panels.forEach((p) => {
          p.hidden = p.getAttribute('data-tab-panel') !== target;
        });
      });
    });
  });

  // 5. Design Partner / Pilot Request Form (about.html)
  const pilotForm = document.querySelector('#pilot-form');
  const pilotStatus = document.querySelector('#pilot-status');
  if (pilotForm && pilotStatus) {
    pilotForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const formData = new FormData(pilotForm);
      const entry = {
        name: String(formData.get('name') || '').trim(),
        company: String(formData.get('company') || '').trim(),
        role: String(formData.get('role') || '').trim(),
        packageChoice: String(formData.get('package') || '').trim(),
        workflow: String(formData.get('workflow') || '').trim(),
        submittedAt: new Date().toISOString()
      };

      try {
        const existing = JSON.parse(localStorage.getItem('valueos_pilot_requests') || '[]');
        existing.push(entry);
        localStorage.setItem('valueos_pilot_requests', JSON.stringify(existing));
      } catch (_) {
        // Ignore storage restrictions
      }

      pilotStatus.hidden = false;
      pilotStatus.innerHTML =
        `<strong>Pilot request logged for ${escapeHtml(entry.company || 'your team')}${entry.packageChoice ? ` (${escapeHtml(entry.packageChoice)})` : ''}.</strong> ` +
        `Thank you, ${escapeHtml(entry.name || 'partner')}. Our founders (Ashwin G & Karthick V) review design-partner requests directly.`;
      pilotForm.reset();
    });
  }

  function escapeHtml(str) {
    return str.replace(/[&<>"']/g, (c) => ({
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;'
    }[c]));
  }
})();
