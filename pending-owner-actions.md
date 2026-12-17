# إجراءات محتاجة المالك

قايمة واحدة بكل حاجة محتاجة خطوة من المالك. كل بند فيه: المسار، المطلوب، الخطوات، والحالة.

---

## ١) حذف صفحة `fixed-term-employment-contract-egypt.html` مع تحويل 301

**الحالة:** متوقف — الحذف اتنفّذ واترجع. الصفحة **لايف** دلوقتي ومفيش ٤٠٤.

**ليه متوقف:** `redirects.json` في الريبو ملف مرجعي. التحويل الحقيقي بيتنفّذ بقاعدة على Cloudflare. لو حذفنا الصفحة قبل القاعدة، اللينك بيرجع ٤٠٤ (اتأكدنا: `https://arabiccontracts.com/fixed-term-employment-contract-egypt.html` رجّع صفحة «الصفحة غير موجودة» بعد الحذف).

**المطلوب من المالك (٣ خطوات على Cloudflare):**
1. Cloudflare Dashboard → اختر الدومين `arabiccontracts.com` → **Rules → Redirect Rules → Create rule**.
2. الاسم: `fixed-term-egypt-to-employment` · الشرط: `URI Path` **equals** `/fixed-term-employment-contract-egypt.html` · الإجراء: **Static redirect** → `/employment-contracts.html` · **Status code: 301** · علّم **Preserve query string**.
3. Save، وبعدها اتأكد: `curl -I https://arabiccontracts.com/fixed-term-employment-contract-egypt.html` لازم يرجع `301` و`location: /employment-contracts.html`.

**بعد ما القاعدة تشتغل:** قول للوكيل، وهو ينفّذ الحذف فورًا. الكوميت الجاهز اللي فيه كل حاجة (حذف الصفحة + شيلها من السايت ماب + شيل اللينكات الداخلية + تسجيل التحويل في `redirects.json` + الإبقاء على ملف الوورد): **`dba1f65`**. ملف الوورد `files/fixed-term-employment-contract-egypt.docx` مش بيتلمس في أي حالة.

---

## ٢) قراءة بيانات Search Console لصفحة `fixed-term-employment-contract-egypt`

**الحالة:** مفيش وصول. مفيش تكامل Search Console متاح للوكيل.

**المطلوب:** المالك من لوحة Search Console → Performance → فلتر الصفحة `fixed-term-employment-contract-egypt.html` → آخر ٣ شهور: عدد الظهور والنقرات. أو يمنح وصول (Delegated owner) للحساب اللي بيشتغل عليه الوكيل.

---

## ٣) فرق مصطلح قانوني — `fixed-term-employment-contract-egypt`

**الحالة:** الصفحة فيها «زيادة الأجر»، وملف الوورد فيها «زيادة الراتب». المصطلحين مختلفين في قانون العمل المصري (الأجر/الراتب). القرار للمالك: أي نسخة تبقى، ولا الصفحة تتشال خالص. الحذف متوقف على البند (١) كمان.

---

## ٤) صفحات ملفاتها مفيهوش عناوين بنود (٧٦ صفحة)

**الحالة:** مسجّلة. المولّد مش بيقدر يبنيها آليًا. الفحص اليدوي شغّال. القايمة الكاملة في `pages-owner-decision.md` اللي اتبعتت للمالك.

---

## ٥) عيب تركيب قديم في صفحتين

`shelf-space-lease.html` و`temporary-employment.html`: `div` قسم النص بيقفل قبل آخر بند. العيب قديم (موجود قبل شغل توليد البنود) ومسجّل في `tools/html-close-allowlist.txt` عشان البوابة تعدّي. **محتاج قرار:** يتصلح ولا يفضل مسجّل؟

---

## ٦) فرق صياغة وتشكيل معروف (مش خطأ)

القاعدة المطبّقة في `tools/check-clauses.py`: التشكيل واختلاف الهمزات والألف المقصورة والتاء المربوطة والنقطتين مقابل الشرطة = **فرق صياغة مقبول**، مش خطأ. أي كلمة أو بند ناقص = خطأ.

**صفحات اتسجلت «فرق صياغة معروف»:**
- `certificate-of-appreciation` · `certificate-employee-thanks` · `certificate-event-participation` · `certificate-performance-excellence` · `certificate-retiree-honor` · `certificate-training-completion` — الملف «تاريخ التحرير» والصفحة «حُررت في»، والملف «تمنح» والصفحة «تُمنح».
- `congratulations-letter-new-position` — فرق في سطر عنوان النموذج.
- `hr-course-report` · `hr-documents-followup-register` · `hr-offer-benefits-statement` · `hr-forms` · `hr-forms-all` — فروق عناوين/فهارس، مش بنود.

---

## ٧) صفحات نصها ناقص فعلًا (١٧ صفحة)

`tools/check-clauses.py` بيرصد ١٧ صفحة فيها سطور من ملف الوورد مش موجودة في الصفحة. النوع الغالب: **بلوك التوقيع والتاريخ** ناقص من الصفحة (مثال `egy-financial-lease-end-release.html`: كلمة «توقيع» مش موجودة في الصفحة ولا مرة، وملفها فيه «توقيع الموثق أو الشاهدين» و«التاريخ»).

**محتاج قرار:** نولّدهم من الملفات (زي الـ٧٣ اللي اتعملوا) ولا نسيبهم؟
