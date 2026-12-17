#!/usr/bin/env node
/**
 * publish-check.mjs — بوابة صفحات الهبوط قبل أي إرسال خارجي.
 *
 *   node tools/publish-check.mjs                 # الصفحة الرئيسية + العقود الثمانية الأساسية
 *   node tools/publish-check.mjs slug1 slug2     # صفحات محددة
 *   node tools/publish-check.mjs --all           # كل نماذج الكتالوج
 *
 * كل صفحة بتتفحص بعشرة فحوص، وبتنجح بس لو العشرة عدّوا.
 * الفحوص مأخوذة من بوابات الريبو نفسها (check-no-selling · sitemap · check-ads)
 * ومطبّقة على النسخة اللايف، مش على ملفات الريبو.
 *
 * الخروج بـ 0 لو كل الصفحات ١٠/١٠، وبـ 1 لو فيه أي فشل.
 */
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const BASE = 'https://arabiccontracts.com';
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36';

const catalog = JSON.parse(readFileSync(resolve(ROOT, 'catalog-index.json'), 'utf8'));
const slugs = new Set(catalog.map((e) => e[0]));
const priority = JSON.parse(readFileSync(resolve(ROOT, 'catalog-priority.json'), 'utf8')).order;

const SELLING = [
  [/payhip/i, 'Payhip'],
  [/دولار/, 'دولار'],
  [/\$\s?\d/, 'سعر بالدولار'],
  [/اشترِ\s+عبر/, 'اشترِ عبر'],
  [/buy\s*now/i, 'Buy now'],
  [/عبد\s?العزيز/, 'اسم المالك'],
  [/abdelaziz/i, 'اسم المالك (لاتيني)'],
];

const strip = (s) => s.replace(/<[^>]*>/g, ' ').replace(/&[a-z#0-9]+;/gi, ' ').replace(/\s+/g, ' ').trim();
const attr = (tag, name) => {
  const m = tag.match(new RegExp(`${name}\\s*=\\s*["']([^"']*)["']`, 'i'));
  return m ? m[1] : null;
};

async function get(url, method = 'GET') {
  const sep = url.includes('?') ? '&' : '?';
  const res = await fetch(`${url}${sep}pcb=${Date.now()}`, {
    method,
    redirect: 'follow',
    headers: { 'user-agent': UA, 'accept-language': 'ar,en;q=0.8' },
  });
  const body = method === 'HEAD' ? '' : await res.text();
  return { status: res.status, body, finalUrl: res.url };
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
  const canonical = can ? (attr(can[0], 'href') || '').replace(/\/$/, '') : '';
  const self = url.replace(/\/$/, '');
  const indexable = !/noindex/i.test(robots) && canonical === self;
  push('قابلة للفهرسة', indexable,
    /noindex/i.test(robots) ? `robots=${robots}` : canonical !== self ? `canonical=${canonical || 'مفيش'}` : '');

  // ٣ · عنوان H1 واحد
  const h1s = [...html.matchAll(/<h1[^>]*>([\s\S]*?)<\/h1>/gi)].map((m) => strip(m[1])).filter(Boolean);
  push('عنوان H1', h1s.length === 1, h1s.length === 0 ? 'مفيش H1' : h1s.length > 1 ? `${h1s.length} عناوين H1` : '');

  // ٤ · سكيما سليمة + Organization
  const blocks = [...html.matchAll(/<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)].map((m) => m[1]);
  let bad = 0;
  let hasOrg = false;
  for (const b of blocks) {
    try {
      const v = JSON.parse(b.trim());
      if (JSON.stringify(v).includes('"Organization"')) hasOrg = true;
    } catch { bad += 1; }
  }
  push('السكيما', blocks.length > 0 && bad === 0 && hasOrg,
    blocks.length === 0 ? 'مفيش JSON-LD' : bad ? `${bad} بلوك مش JSON صالح` : !hasOrg ? 'مفيش Organization' : '');

  // ٥ · meta viewport
  const vp = html.match(/<meta[^>]+name=["']viewport["'][^>]*>/i);
  push('viewport للموبايل', !!vp && /width\s*=\s*device-width/i.test(attr(vp[0], 'content') || ''),
    vp ? 'محتوى viewport غلط' : 'مفيش viewport');

  // ٦ · مفيش أثر بيع أو سعر أو اسم مالك
  const selling = SELLING.filter(([rx]) => rx.test(html)).map(([, label]) => label);
  push('مفيش بيع/سعر', selling.length === 0, selling.join(' · '));

  // ٧ · الربط الداخلي (على الأقل ١٠ لينكات داخلية، ومنها نموذج واحد على الأقل)
  const hrefs = [...html.matchAll(/href=["']([^"']+)["']/gi)].map((m) => m[1]);
  const internal = hrefs.filter((h) => h.startsWith('/') || h.startsWith(BASE));
  const toModels = new Set(internal
    .map((h) => h.replace(BASE, '').replace(/^\//, '').replace(/\.html$/, '').split('?')[0].split('#')[0])
    .filter((s) => slugs.has(s)));
  push('الربط الداخلي', internal.length >= 10 && toModels.size >= 1,
    `${internal.length} لينك داخلي · ${toModels.size} نموذج`);

  // ٨ · طريقة تواصل أو اشتراك ظاهرة
  const contact = /forms\/d\/e|mailto:|wa\.me|whatsapp/i.test(html);
  push('وسيلة تواصل/اشتراك', contact, contact ? '' : 'مفيش فورم ولا وسيلة تواصل');

  // ٩ · أسئلة شائعة: لو فيه سكيما FAQPage لازم الأسئلة تكون ظاهرة للزائر
  const faqSchema = blocks.find((b) => b.includes('FAQPage'));
  if (faqSchema) {
    const qs = [...faqSchema.matchAll(/"name"\s*:\s*"([^"]{10,})"/g)].map((m) => m[1]);
    const visible = qs.filter((q) => html.includes(q)).length;
    push('الأسئلة ظاهرة', qs.length > 0 && visible === qs.length, `${visible}/${qs.length} سؤال ظاهر`);
  } else {
    push('الأسئلة ظاهرة', true, 'مفيش FAQPage');
  }

  return { checks: out, files: hrefs.filter((h) => /^\/files\//.test(h)).slice(0, 6) };
}

async function run(slug) {
  const url = slug === '' ? `${BASE}/` : `${BASE}/${slug}.html`;
  const label = slug === '' ? 'الصفحة الرئيسية' : slug;
  let res;
  try {
    res = await get(url);
  } catch (e) {
    return { label, url, ok: false, checks: [{ name: 'الوصول', ok: false, why: String(e.message).slice(0, 80) }] };
  }
  if (res.status !== 200) {
    return { label, url, ok: false, checks: [{ name: 'HTTP', ok: false, why: `الحالة ${res.status}` }] };
  }
  const { checks, files } = checkPage(res.body, url);

  // ١٠ · اللينكات الأساسية (التحميل أو الكتالوج) كلها 200
  const targets = files.length ? files : ['/all-templates.html', '/namadhij/'];
  const broken = [];
  for (const t of targets) {
    try {
      const r = await get(BASE + t, 'HEAD');
      if (r.status !== 200) broken.push(`${t} → ${r.status}`);
    } catch { broken.push(`${t} → خطأ شبكة`); }
  }
  checks.push({ name: 'لينكات التحميل/الكتالوج', ok: broken.length === 0, why: broken.join(' · ') || `${targets.length} لينك` });

  const passed = checks.filter((c) => c.ok).length;
  return { label, url, ok: passed === checks.length, passed, total: checks.length, checks };
}

const args = process.argv.slice(2);
let list;
if (args.includes('--all')) list = ['', ...catalog.map((e) => e[0])];
else if (args.length) list = args.map((a) => a.replace(/\.html$/, ''));
else list = ['', ...priority];

const results = [];
for (const slug of list) results.push(await run(slug));

let allOk = true;
for (const r of results) {
  const mark = r.ok ? 'نجحت' : 'فشلت';
  if (!r.ok) allOk = false;
  const score = r.total ? `${r.passed}/${r.total}` : '0/1';
  console.log(`${r.label} | ${mark} | ${score}`);
  for (const c of r.checks) if (!c.ok) console.log(`    ✗ ${c.name}: ${c.why}`);
}
console.log(`\n${results.filter((r) => r.ok).length}/${results.length} صفحة ١٠/١٠`);
process.exit(allOk ? 0 : 1);
