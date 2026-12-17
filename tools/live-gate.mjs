#!/usr/bin/env node
/**
 * live-gate.mjs — بوابة النشر نفسها (عشرة فحوص) على أي دومين، بالقياس اللايف.
 *
 * الفحوص العشرة هي نفسها اللي في tools/publish-check.mjs على ريبو arabiccontracts.com،
 * لكن السكربت ده بياخد الدومين من متغير واحد (--site) وبيشتغل على أي موقع أو مدونة.
 *
 * التشغيل:
 *   node tools/live-gate.mjs --site https://arabiccontracts.com --pages tools/gate-pages-store.txt
 *   node tools/live-gate.mjs --site https://articles.arabiccontracts.com --sitemap
 *   node tools/live-gate.mjs --site https://example.com --sitemap --limit 30 --concurrency 8
 *   node tools/live-gate.mjs --site https://example.com --json /tmp/gate.json
 *
 * الخيارات:
 *   --site <url>        الدومين/الأصل (إلزامي). ده المتغير الوحيد اللي بيتغيّر بين المواقع.
 *   --pages <file>      ملف فيه لينك في كل سطر (بيتخطى اللي مش تابع للدومين).
 *   --sitemap           يجيب الصفحات من /sitemap.xml (وبيتابع ملفات السايت ماب المتفرعة).
 *   --limit <n>         أقصى عدد صفحات بعد الرئيسية.
 *   --concurrency <n>   عدد الطلبات المتوازية (افتراضي 6).
 *   --schema org|any    org = لازم Organization زي المتجر؛ any = أي نوع سكيما معروف (افتراضي any).
 *   --allow-payhip      يستثني لينك Payhip من فحص «مفيش بيع». مخصص لمدونة المتجر
 *                       (pageshelfprintables) لأنها بتاعة متجر Pageshelf ولينك المنتج
 *                       المدفوع فيها مطلوب — قرار ١٧ ديسمبر ٢٠٢٦.
 *   --json <file>       يحفظ النتيجة JSON.
 *
 * الخروج بـ 0 لو كل الصفحات ١٠/١٠، وبـ 1 لو فيه أي فشل.
 */

const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36';

function arg(name, def = null) {
  const i = process.argv.indexOf(`--${name}`);
  if (i === -1) return def;
  const v = process.argv[i + 1];
  return v && !v.startsWith('--') ? v : true;
}

const SITE = String(arg('site', '') || '').replace(/\/+$/, '');
if (!SITE) {
  console.error('لازم --site https://example.com');
  process.exit(2);
}
const ORIGIN = new URL(SITE).origin;
const HOST = new URL(SITE).host;
const CONC = Math.max(1, Math.min(12, Number(arg('concurrency', 6)) || 6));
const LINKS = Math.max(0, Math.min(10, Number(arg('links', 6))));
const LIMIT = Number(arg('limit', 0)) || 0;
const SCHEMA_MODE = String(arg('schema', 'any'));
const ALLOW_PAYHIP = !!arg('allow-payhip', false);
const PAGES_FILE = arg('pages', null);
const USE_SITEMAP = !!arg('sitemap', false);
const JSON_OUT = arg('json', null);

const SELLING_ALL = [
  [/payhip/i, 'Payhip'],
  [/دولار/, 'دولار'],
  [/\$\s?\d/, 'سعر بالدولار'],
  [/اشترِ\s+عبر/, 'اشترِ عبر'],
  [/buy\s*now/i, 'Buy now'],
  [/عبد\s?العزيز/, 'اسم المالك'],
  [/abdelaziz/i, 'اسم المالك (لاتيني)'],
];
const SELLING = ALLOW_PAYHIP ? SELLING_ALL.filter(([, label]) => label !== 'Payhip') : SELLING_ALL;

const KNOWN_TYPES = ['Organization', 'WebSite', 'WebPage', 'Blog', 'BlogPosting', 'Article',
  'NewsArticle', 'CollectionPage', 'BreadcrumbList', 'FAQPage', 'ItemList', 'Product', 'Person'];

const strip = (s) => s.replace(/<[^>]*>/g, ' ').replace(/&[a-z#0-9]+;/gi, ' ').replace(/\s+/g, ' ').trim();
const attr = (tag, name) => {
  const m = tag.match(new RegExp(`${name}\\s*=\\s*["']([^"']*)["']`, 'i'));
  return m ? m[1] : null;
};
const norm = (u) => {
  try {
    const x = new URL(u);
    return `${x.origin}${x.pathname.replace(/\/+$/, '') || '/'}`.toLowerCase();
  } catch { return String(u).replace(/\/+$/, '').toLowerCase(); }
};
const bare = (u) => norm(u).replace(/^https?:\/\//, '');

async function get(url, method = 'GET', tries = 3) {
  const sep = url.includes('?') ? '&' : '?';
  let lastErr = null;
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(`${url}${sep}lg=${Date.now()}`, {
        method,
        redirect: 'follow',
        signal: AbortSignal.timeout(25000),
        headers: { 'user-agent': UA, 'accept-language': 'ar,en;q=0.8' },
      });
      const body = method === 'HEAD' ? '' : await res.text();
      if ([429, 500, 502, 503, 504].includes(res.status) && i < tries - 1) {
        await new Promise((r) => setTimeout(r, 1500 * (i + 1)));
        continue;
      }
      return { status: res.status, body, finalUrl: res.url };
    } catch (e) {
      lastErr = e;
      if (i < tries - 1) await new Promise((r) => setTimeout(r, 1500 * (i + 1)));
    }
  }
  throw lastErr || new Error('fetch failed');
}

function checkPage(html, url) {
  const out = [];
  const push = (name, ok, why = '') => out.push({ name, ok, why });

  // ١ · العنوان والوصف
  const t = html.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
  const title = t ? strip(t[1]) : '';
  const d = html.match(/<meta[^>]+name=["']description["'][^>]*>/i);
  const desc = d ? (attr(d[0], 'content') || '').trim() : '';
  const titleOk = title.length >= 15 && title.length <= 65;
  const descOk = desc.length >= 60 && desc.length <= 170;
  push('العنوان والوصف', titleOk && descOk,
    [!title ? 'مفيش عنوان' : !titleOk ? `العنوان ${title.length} حرفًا` : '',
     !desc ? 'مفيش وصف' : !descOk ? `الوصف ${desc.length} حرفًا` : ''].filter(Boolean).join(' · '));

  // ٢ · قابلية الفهرسة: مش noindex والـcanonical على نفسها
  const rob = html.match(/<meta[^>]+name=["']robots["'][^>]*>/i);
  const robots = rob ? (attr(rob[0], 'content') || '') : '';
  const can = html.match(/<link[^>]+rel=["']canonical["'][^>]*>/i);
  const canonical = can ? (attr(can[0], 'href') || '') : '';
  const indexable = !/noindex/i.test(robots) && !!canonical && bare(canonical) === bare(url);
  push('قابلة للفهرسة', indexable,
    /noindex/i.test(robots) ? `robots=${robots}` : !canonical ? 'مفيش canonical' : bare(canonical) !== bare(url) ? `canonical=${canonical}` : '');

  // ٣ · عنوان H1 واحد
  const h1s = [...html.matchAll(/<h1[^>]*>([\s\S]*?)<\/h1>/gi)].map((m) => strip(m[1])).filter(Boolean);
  push('عنوان H1', h1s.length === 1, h1s.length === 0 ? 'مفيش H1' : h1s.length > 1 ? `${h1s.length} عناوين H1` : '');

  // ٤ · سكيما سليمة
  const blocks = [...html.matchAll(/<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)].map((m) => m[1]);
  let bad = 0;
  const types = new Set();
  for (const b of blocks) {
    try {
      const raw = b.trim().replace(/^\s*<!\[CDATA\[|\]\]>\s*$/g, '');
      const v = JSON.parse(raw);
      const s = JSON.stringify(v);
      for (const ty of KNOWN_TYPES) if (s.includes(`"${ty}"`)) types.add(ty);
    } catch { bad += 1; }
  }
  const schemaOk = blocks.length > 0 && bad === 0 && (SCHEMA_MODE === 'org' ? types.has('Organization') : types.size > 0);
  push('السكيما', schemaOk,
    blocks.length === 0 ? 'مفيش JSON-LD' : bad ? `${bad} بلوك مش JSON صالح` : types.size === 0 ? 'مفيش نوع معروف' : SCHEMA_MODE === 'org' && !types.has('Organization') ? 'مفيش Organization' : '');

  // ٥ · meta viewport
  const vp = html.match(/<meta[^>]+name=["']viewport["'][^>]*>/i);
  push('viewport للموبايل', !!vp && /width\s*=\s*device-width/i.test(attr(vp[0], 'content') || ''),
    vp ? 'محتوى viewport غلط' : 'مفيش viewport');

  // ٦ · مفيش أثر بيع أو سعر أو اسم مالك
  const selling = SELLING.filter(([rx]) => rx.test(html)).map(([, label]) => label);
  push('مفيش بيع/سعر', selling.length === 0, selling.join(' · '));

  // ٧ · الربط الداخلي: ١٠ لينكات داخلية على الأقل، ومنها صفحة تانية غير نفسها
  const hrefs = [...html.matchAll(/href=["']([^"']+)["']/gi)].map((m) => m[1]);
  const internal = hrefs.filter((h) => h.startsWith('/') || h.startsWith(ORIGIN) || h.includes(HOST));
  const others = new Set(internal
    .filter((h) => !h.startsWith('#') && !h.startsWith('mailto:') && !h.startsWith('javascript:'))
    .map((h) => bare(h.startsWith('http') ? h : ORIGIN + (h.startsWith('/') ? h : `/${h}`)))
    .filter((h) => h !== bare(url)));
  push('الربط الداخلي', internal.length >= 10 && others.size >= 1,
    `${internal.length} لينك داخلي · ${others.size} صفحة داخلية`);

  // ٨ · طريقة تواصل ظاهرة
  const contact = /forms\/d\/e|mailto:|wa\.me|whatsapp|اتصل\s*بنا|\/contact/i.test(html);
  push('وسيلة تواصل', contact, contact ? '' : 'مفيش فورم ولا وسيلة تواصل');

  // ٩ · أسئلة شائعة: لو فيه سكيما FAQPage لازم الأسئلة تكون ظاهرة
  const faqSchema = blocks.find((b) => b.includes('FAQPage'));
  if (faqSchema) {
    const qs = [...faqSchema.matchAll(/"name"\s*:\s*"([^"]{10,})"/g)].map((m) => m[1]);
    const visible = qs.filter((q) => html.includes(q)).length;
    push('الأسئلة ظاهرة', qs.length > 0 && visible === qs.length, `${visible}/${qs.length} سؤال ظاهر`);
  } else {
    push('الأسئلة ظاهرة', true, 'مفيش FAQPage');
  }

  return { checks: out, hrefs };
}

function linkTargets(hrefs, url) {
  const files = hrefs.filter((h) => /^\/files\//.test(h) || /\.(pdf|docx?)$/i.test(h)).slice(0, LINKS);
  if (files.length) return files;
  const seen = new Set();
  const out = [];
  for (const h of hrefs) {
    if (!h || h.startsWith('#') || h.startsWith('mailto:') || h.startsWith('javascript:') || h.startsWith('tel:')) continue;
    if (/favicon|\.(ico|png|jpe?g|svg|webp|gif|css|js)(\?|$)/i.test(h)) continue;
    if (/^\/feeds\//i.test(h) || /\/feeds\//i.test(h) || /[?&]m=1/i.test(h) || /\/search(\?|$)/i.test(h)) continue;
    const abs = h.startsWith('http') ? h : ORIGIN + (h.startsWith('/') ? h : `/${h}`);
    if (!abs.includes(HOST)) continue;
    if (bare(abs) === bare(url)) continue;
    if (seen.has(bare(abs))) continue;
    seen.add(bare(abs));
    out.push(abs.startsWith(ORIGIN) ? abs.slice(ORIGIN.length) || '/' : abs);
    if (out.length >= LINKS) break;
  }
  return out;
}

async function run(url) {
  let res;
  try {
    res = await get(url);
  } catch (e) {
    return { url, ok: false, passed: 0, total: 10, checks: [{ name: 'الوصول', ok: false, why: String(e.message).slice(0, 80) }] };
  }
  if (res.status !== 200) {
    return { url, ok: false, passed: 0, total: 10, checks: [{ name: 'HTTP', ok: false, why: `الحالة ${res.status}` }] };
  }
  const { checks, hrefs } = checkPage(res.body, url);

  // ١٠ · اللينكات الأساسية كلها بترجع 200
  const targets = linkTargets(hrefs, url);
  const broken = [];
  for (const t of targets) {
    const abs = t.startsWith('http') ? t : ORIGIN + t;
    try {
      let r = await get(abs, 'HEAD');
      if (r.status === 405 || r.status === 403 || r.status === 501) r = await get(abs);
      if (r.status !== 200 && r.status !== 204) broken.push(`${t} → ${r.status}`);
    } catch { broken.push(`${t} → خطأ شبكة`); }
  }
  checks.push({ name: 'لينكات الصفحة', ok: broken.length === 0, why: broken.join(' · ') || (targets.length ? `${targets.length} لينك` : 'مفيش لينك داخلي يتفحص') });

  const passed = checks.filter((c) => c.ok).length;
  return { url, ok: passed === checks.length, passed, total: checks.length, checks };
}

async function discover() {
  const urls = [SITE + '/'];
  if (PAGES_FILE) {
    const fs = await import('node:fs');
    for (const line of fs.readFileSync(String(PAGES_FILE), 'utf8').split('\n')) {
      const u = line.trim();
      if (!u || u.startsWith('#')) continue;
      if (!u.includes(HOST)) continue;
      if (bare(u) === bare(SITE + '/')) continue;
      urls.push(u);
    }
    return urls;
  }
  if (!USE_SITEMAP) return urls;
  const seen = new Set();
  const queue = [`${SITE}/sitemap.xml`];
  while (queue.length) {
    const sm = queue.shift();
    if (seen.has(sm)) continue;
    seen.add(sm);
    let xml = '';
    try { xml = (await get(sm)).body; } catch { continue; }
    if (!xml || !xml.includes('<loc>')) continue;
    const locs = [...xml.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/g)].map((m) => m[1]);
    for (const l of locs) {
      if (/\.xml(\?|$)/i.test(l)) { if (queue.length < 20) queue.push(l); continue; }
      if (!l.includes(HOST)) continue;
      if (bare(l) === bare(SITE + '/')) continue;
      if (!urls.includes(l)) urls.push(l);
    }
  }
  return urls;
}

async function pool(items, n, fn) {
  const out = new Array(items.length);
  let i = 0;
  const workers = Array.from({ length: Math.min(n, items.length) }, async () => {
    while (i < items.length) {
      const k = i++;
      out[k] = await fn(items[k]);
    }
  });
  await Promise.all(workers);
  return out;
}

const all = await discover();
const list = LIMIT ? all.slice(0, LIMIT + 1) : all;
const results = await pool(list, CONC, run);

let allOk = true;
for (const r of results) {
  if (!r.ok) allOk = false;
  console.log(`${r.url.replace(ORIGIN, '') || '/'} | ${r.ok ? 'نجحت' : 'فشلت'} | ${r.passed}/${r.total}`);
  for (const c of r.checks) if (!c.ok) console.log(`    ✗ ${c.name}: ${c.why}`);
}
const pass = results.filter((r) => r.ok).length;
console.log(`\n${SITE}: ${pass}/${results.length} صفحة ١٠/١٠`);

if (JSON_OUT) {
  const fs = await import('node:fs');
  fs.writeFileSync(String(JSON_OUT), JSON.stringify({
    site: SITE, checked_at: new Date().toISOString(),
    summary: { pages: results.length, passed: pass }, pages: results,
  }, null, 1));
}
process.exit(allOk ? 0 : 1);
