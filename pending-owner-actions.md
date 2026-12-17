# إجراءات محتاجة المالك

سطر واحد لكل بند. اللي اتحل اتشال.

1. **قاعدة Cloudflare للتحويل:** الصفحة القديمة `fixed-term-employment-contract-egypt.html` بقت تحويل للمرحلة `/employment-contracts.html`. عشان التحويل يبقى 301 حقيقي، محتاج قاعدة على Cloudflare: Rules → Redirect Rules → إذا `URI Path` يساوي `/fixed-term-employment-contract-egypt.html` → Static `/employment-contracts.html` → 301.
2. **وصول Search Console:** مفيش وصول عندي لبيانات الظهور والنقرات. محتاج وصول أو قراءة من المالك لأي صفحة بنقرر نحذفها.
3. **٧٦ صفحة ملفها مفيهوش عناوين بنود:** الفحص اليدوي خلص — ٦٤ مطابق و١٢ فرق صياغة. محتاج قرار: تتسجل مقبولة ولا تتعمل يدوي؟
4. **عيب تركيب قديم في صفحتين:** `shelf-space-lease.html` و`temporary-employment.html` — قسم النص بيقفل قبل آخر بند. مسجلين في `tools/html-close-allowlist.txt`. يتصلحوا ولا يفضلوا مسجلين؟
