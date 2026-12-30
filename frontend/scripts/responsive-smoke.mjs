import { chromium } from 'playwright';

const errors = [];
const browser = await chromium.launch({ headless: true });
const results = [];

async function runViewport(path, width, height, { anonymous = false } = {}) {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  const notFoundResources = [];
  const leadRows = [];
  page.on('response', (response) => {
    if (response.status() === 404) notFoundResources.push(response.url());
    const authPath = new URL(response.url()).pathname;
    if (response.status() === 401 && !['/api/v1/auth/me', '/api/v1/auth/refresh'].includes(authPath)) {
      errors.push(`unauthorized@${path}@${width}: ${response.url()}`);
    }
  });
  page.on('console', (message) => {
    // The sign-in page intentionally receives 401 from /auth/me and /auth/refresh
    // when no session cookie exists; browser reports these as resource errors.
    if (message.type() === 'error' && !message.text().includes('401 (Unauthorized)')) {
      errors.push(`console@${path}@${width}: ${message.text()}`);
    }
  });
  page.on('pageerror', (error) => errors.push(`pageerror@${path}@${width}: ${error.message}`));

  await page.route('**/api/v1/**', async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    const pathname = url.pathname;
    const method = request.method();
    let body = {};
    let status = 200;

    if ((pathname.endsWith('/auth/me') || pathname.endsWith('/auth/refresh')) && (anonymous || path.startsWith('/signin/'))) {
      status = 401;
      body = { detail: 'Not authenticated' };
    } else if (pathname.endsWith('/billing/pricing')) {
      body = { tiers: [
        { name: 'Basic', price: 599, highlights: ['Core CRM'] },
        { name: 'Growth', price: 999, highlights: ['Growing teams'] },
        { name: 'Professional', price: 1999, highlights: ['Workflow'] },
        { name: 'Business', price: 2999, highlights: ['Multi-team'] },
        { name: 'Enterprise', price: 0, highlights: ['Custom quote'] },
      ] };
    } else if (pathname.endsWith('/public/blueprint-preview')) {
      body = {
        sector_label: 'Solar EPC',
        stages: ['New enquiry', 'Site visit', 'Proposal', 'Approved'],
        fields: ['Project size', 'Roof area', 'Grid status'],
        client_bot: { bot_name: 'Solar Concierge', bot_role: 'Solar EPC qualification' },
        image_url: '/images/niche-solar.jpg',
        visual_image: '/images/niche-solar.jpg',
      };
    } else if (pathname.endsWith('/blueprints/active')) {
      body = {
        sector_label: 'Solar EPC',
        sector_key: 'solar',
        stages: ['New enquiry', 'Site visit', 'Proposal', 'Approved'],
        fields: ['Project size', 'Roof area', 'Grid status'],
      };
    } else if (pathname.endsWith('/deals')) {
      body = { items: [], total: 0, limit: 60, offset: 0, has_more: false };
    } else if (pathname.endsWith('/leads') && method === 'POST') {
      const input = request.postDataJSON() || {};
      body = {
        id: 'lead_browser_qa',
        name: input.name,
        email: input.email,
        phone: input.phone,
        company: input.company,
        stage: input.stage,
        estimated_value: input.estimated_value,
        currency: input.currency,
        source_channel: input.source_channel,
        pii_masked: false,
      };
      leadRows.unshift(body);
      status = 201;
    } else if (pathname.endsWith('/leads')) {
      body = leadRows;
    } else if (pathname.endsWith('/approvals') || pathname.endsWith('/audit-logs')) {
      body = { items: [], limit: 50, next_cursor: null, has_more: false };
    } else if (pathname.endsWith('/enterprise/workflows')) {
      body = [];
    } else if (pathname.endsWith('/meta')) {
      body = { product_name: 'Profibuis', agents: [] };
    } else if (pathname.endsWith('/teri/chat')) {
      body = { reply: 'Sample task completed. Review the output before taking action.' };
    } else if (pathname.endsWith('/onboarding/status')) {
      body = { sector_locked: false, sector_config: null };
    } else if (pathname.endsWith('/brand')) {
      body = { name: 'Profibuis', tagline: 'Industry-aware CRM', domain: 'profibuis.com' };
    } else {
      body = {};
    }

    if (method === 'GET' || method === 'HEAD') {
      await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) });
    } else {
      await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) });
    }
  });

  await page.goto(`http://127.0.0.1:4173${path}`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(300);
  if (path.startsWith('/signin/')) {
    await page.getByLabel('Work email').waitFor();
    await page.getByRole('textbox', { name: 'Password' }).waitFor();
    await page.getByRole('button', { name: /sign in to profibuis/i }).waitFor();
  }
  if (path === '/') {
    await page.locator('#modules').waitFor();
    const moduleCount = await page.locator('#modules article[class*="moduleCard"]').count();
    if (moduleCount !== 18) errors.push(`public-modules: expected 18 module cards, found ${moduleCount}`);
  }
  if (path.startsWith('/dashboard/') && anonymous && !page.url().includes('/signin/')) {
    errors.push('auth-redirect: anonymous dashboard access did not redirect to /signin/.');
  }

  if (path.startsWith('/dashboard/') && !anonymous) {
    try {
      await page.getByRole('button', { name: 'Create a new lead' }).click();
      await page.getByPlaceholder('Full name').fill('Browser QA Lead');
      await page.getByPlaceholder('Company name').fill('Profibuis QA');
      await page.getByPlaceholder('name@company.com').fill('qa@profibuis.com');
      await page.getByRole('button', { name: 'Save lead' }).click();
      await page.getByRole('row').filter({ hasText: 'Browser QA Lead' }).waitFor();
      const globalSearch = page.getByLabel('Search leads');
      await globalSearch.fill('Browser QA');
      await globalSearch.press('Enter');
      await page.getByRole('row').filter({ hasText: 'Browser QA Lead' }).waitFor();
      await page.getByRole('button', { name: 'Hide Teri assistant' }).click();
      await page.getByRole('button', { name: 'Show Teri assistant' }).waitFor();
      await page.getByRole('button', { name: 'Show Teri assistant' }).click();
      await page.getByRole('button', { name: 'Hide Teri assistant' }).waitFor();
    } catch (error) {
      errors.push(`workspace-interaction@${width}: ${error.message}`);
    }
  }

  const dimensions = await page.evaluate(() => {
    const offenders = Array.from(document.querySelectorAll('body *')).map((element) => {
      const rect = element.getBoundingClientRect();
      return {
        tag: element.tagName.toLowerCase(),
        className: typeof element.className === 'string' ? element.className.slice(0, 90) : '',
        right: Math.round(rect.right),
        left: Math.round(rect.left),
        width: Math.round(rect.width),
        scrollWidth: element.scrollWidth,
        clientWidth: element.clientWidth,
      };
    }).filter((item) => item.width > 0 && (item.right > window.innerWidth + 1 || item.left < -1))
      .sort((a, b) => b.right - a.right).slice(0, 12);
    return {
      width: window.innerWidth,
      height: window.innerHeight,
      documentWidth: document.documentElement.scrollWidth,
      bodyWidth: document.body.scrollWidth,
      documentHeight: document.documentElement.scrollHeight,
      overflowElements: offenders,
    };
  });
  const overflow = dimensions.documentWidth > width + 1 || dimensions.bodyWidth > width + 1;
  results.push({ path, viewport: `${width}x${height}`, ...dimensions, horizontalOverflow: overflow, notFoundResources });
  if (overflow) errors.push(`overflow@${path}@${width}: document=${dimensions.documentWidth}, body=${dimensions.bodyWidth}`);
  if (notFoundResources.length) errors.push(`404@${path}@${width}: ${notFoundResources.join(', ')}`);
  await page.close();
}

try {
  await runViewport('/', 1440, 900);
  await runViewport('/', 380, 844);
  await runViewport('/dashboard/', 1440, 900);
  await runViewport('/dashboard/', 380, 844);
  await runViewport('/signin/', 1440, 900);
  await runViewport('/signin/', 380, 844);
  await runViewport('/dashboard/', 1440, 900, { anonymous: true });
} finally {
  await browser.close();
}

console.log('RESPONSIVE_BROWSER_RESULTS=' + JSON.stringify(results));
if (errors.length) {
  console.error('RESPONSIVE_BROWSER_ERRORS=' + JSON.stringify(errors, null, 2));
  process.exit(1);
}
