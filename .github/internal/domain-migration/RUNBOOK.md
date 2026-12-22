# تبديل النطاقات — ٢٢ ديسمبر ٢٠٢٦

**الأمر:** `lawyer.arabiccontracts.com` (الخدمات) → `arabiccontracts.com` · المتجر → `store.arabiccontracts.com`.

## الخريطتان (جاهزتان، متحققتان)
| الملف | الأسطر | من → إلى |
|---|---|---|
| `301-lawyer-to-root.csv` | ٧٤ | `https://lawyer.arabiccontracts.com/X` → `https://arabiccontracts.com/X` |
| `301-store-to-sub.csv` | ٢١١٥ | `https://arabiccontracts.com/X` → `https://store.arabiccontracts.com/X` |

- تقاطع المسارات بين الموقعين = **مسار واحد فقط: `/`** — فمفيش تعارض: كل مسارات المتجر (٢١١٥) مختلفة عن مسارات موقع الخدمات (٧٤).
- `/` مستثنى من خريطة المتجر عن قصد: بعد التبديل الجذر بيخدم موقع الخدمات.
- المصادر كلها فريدة، والوجهات مطلقة بـhttps.

## الترتيب الإلزامي (كل خطوة قابلة للرجوع)
1. **DNS (Dynadot):** إضافة `CNAME store → contract-attorney-site.github.io`. **متلمسش** سجلات الجذر (A) في الخطوة دي.
2. **GitHub Pages:** `contract-templates-ar` cname = `store.arabiccontracts.com`. اختبر `store.arabiccontracts.com` = 200 وبيعرض المتجر.
   ⚠️ في اللحظة دي الجذر بيقف (المتجر ساب الجذر ولسه موقع الخدمات ما استلموش) — **نافذة دقايق**.
3. **GitHub Pages:** `contract-attorney-net` cname = `arabiccontracts.com`. اختبر الجذر = 200 وبيعرض موقع الخدمات.
4. **Cloudflare Redirect Rule:** `lawyer.arabiccontracts.com/*` → `https://arabiccontracts.com/$1` (301، preserve path+query). ده الـ301 الحقيقي للنطاق القديم.
5. **Cloudflare Bulk Redirects:** استيراد `301-store-to-sub.csv` كقائمة (٢١١٥ صف، source/target/301). ده الـ301 الحقيقي لمسارات المتجر.
6. **Canonical + sitemap + لينكات داخلية** في الريبوهين على النطاقات الجديدة، وتقديم sitemaps جديدة.
7. **اختبار:** ٢٠ لينك عشوائي من كل خريطة (301 → 200 على الوجهة الصح) + صفر لينك داخلي مكسور + صفر تحويل دائري.

## الرجوع (Rollback)
- خطوة ١–٣: رجّع cname الريبوهين زي ما كان (`arabiccontracts.com` للمتجر · `lawyer.arabiccontracts.com` للخدمات) وامسح CNAME store. الجذر بيرجع للمتجر في دقايق.
- خطوة ٤–٥: عطّل القاعدة/القائمة من Cloudflare — التحويلات بتقف فورًا.

## ما لا يُعمل من هنا
- GitHub Pages **مبيولّدش 301** (استضافة ساكنة). الـ301 الحقيقي بيتعمل على Cloudflare فقط — زي ما هو مسجّل في `IMPROVEMENTS-LOG.md` بند ٤٧٧٧.
