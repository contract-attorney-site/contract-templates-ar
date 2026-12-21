# برنامج تنظيف المحتوى قليل القيمة — خطة الدفعات

**قرار المالك ٢١ ديسمبر ٢٠٢٦:** تنفيذ بلا انتظار، دفعات ≥ ٢٥ صفحة، النص من بنود العقد نفسه، تسجيل قبل/بعد لكل صفحة.

## حالة البنود الخمسة

| # | البند | الحالة | التفصيل |
|---|---|---|---|
| ١ | `catalog.html` «٥ دولار» + مسار شراء | **مش موجود** | فحص الملف في الريبو وفي الحيّ: صفر «دولار»، صفر `$`+رقم، صفر `payhip/gumroad/stripe/checkout/cart/buy`. اللي موجود «طلب شراء» (اسم نموذج) و«مجانًا وبلا اشتراكات» — كلام مجاني. محتاج رابط/سكرين من الفحص. |
| ٢ | ٤ لينكات ميتة في `books/coloring` | **خلص** | `sitemap-coloring.xml` كان فيه ٤ لينكات: الفهرس 404 و٣ صفحات 301 على `/books/`. الملف اتشال + السطر اتشال من `robots.txt` الرئيسي والفرعي. الحيّ: robots صفر «coloring»، والملف 404. |
| ٣ | الـ١٧ صفحة الرقيقة | **قايمة مقاسة** | أقل الصفحات المربوطة من الرئيسية/الفهرس بعدّ الكلمات الفعلي (بدون سكربتات/ستايل): services-request ٢٨٧ · egyptian-legal-sources ٥١٣ · which-contract ٦٢٠ · hr-payroll-calculator-tool ٦٧٥ · nda ٩٤١ · lease-contracts ٩٩٤ · egyptian-laws ١٠٤٨ · jobs ١٠٦٨ · calc-rent-increase ١١١٢ · calc-property-tax ١٢٦٥ · calc-installments ١٢٧٢ · explained/commercial-lease ١٢٨١ · calc-brokerage-commission ١٢٨٦ · free-legal-books ١٣٤٨ · articles/business-sale-contract-essentials ١٣٦٢ · clauses/arbitration ١٤٤٨ · articles/agency-and-power-of-attorney-basics ١٤٦٥. |
| ٤ | البلوكات المشتركة | **مقاسة** | على ١١١٠ صفحة عقد: تنبيه المرجع ١١٠٨ · FAQ ١٠٨١ · قوة قاهرة ٣٧١ · سرية ٢٦٤ · تمهيد ٢٥٦ · تعريفات ١١٢. |
| ٥ | الـ٤٣ صفحة تجميعية → ٨ فهارس | **لم تبدأ** | محتاجة قايمة الصفحات الـ٤٣. |

## قاعدة التنفيذ
- دفعة = ٢٥ صفحة، تنشر وتتحقق قبل اللي بعدها.
- النص الجديد من بنود العقد نفسه (عناوين البنود + محتواها)، مش كوبي عام.
- سجل لكل صفحة: الكلمات قبل/بعد + البوابة + تحقق حيّ.


## المرجع الرسمي: `low-value-pages-2026-12-21.csv` (٩٣٠ صفحة)

الملف هو الأساس، مش قياسي. الأعمدة: `url · section · body_words · unique_words · shared_text_share · thin_lt300 · near_duplicate · aggregation · boilerplate_ge35 · thin_and_linked`.

**أرقام الملف:**
- **٤٣ صفحة تجميعية** (`aggregation=1`): `/all-templates` · `/articles/` · ٧ فصول من القانون المدني · `/clauses/` · `/collections/` · `/de/all-templates` · `/egyptian-legal-forms` · `/en/all-templates` · `/explained/` · `/legal/` + ٤ فروع · ١٤ تصنيف `/namadhij/` · ١٠ نماذج جذرية (customer-visit-report · fault-report · hiring-approval · maintenance-request · reference-check-form · training-nomination · trip-report · vacancy-announcement · vehicle-periodic-maintenance · development-plan).
- **١٧ صفحة رقيقة ومربوطة** (`thin_and_linked=1`): all-pages · all-templates · /articles/ · /clauses/ · /explained/ · explained/commercial-lease · hr-payroll-calculator-tool · ٩ تصنيفات namadhij (admin-minutes-tech · companies-trade · custody-notices · employee-file · insurance-travel-training · mortgage-guarantee · sale-gifts · services-consulting · wills-estates) · which-contract.
- **٤٨٠ صفحة نصها المشترك ≥ ٣٥٪** (الجذر ٢٩٣ · explained ١٤١ · en ٣٨ · collections ٦ · legal ٢) · **١٣٨ صفحة قريبة من التكرار** · **٥٨٩ صفحة تحت ٣٠٠ كلمة** · متوسط نسبة النص المشترك **٠٫٣٣**.

## دفعة ١ (مقترحة، ٢٥ صفحة)
١٧ صفحة `thin_and_linked` + ٨ تصنيفات `/namadhij/` المتبقية (rental · powers-of-attorney · requests-certificates · wages-leave) — كل صفحة تتقرا أولاً، والكوبي يتكتب من محتواها الفعلي (قايمة النماذج بأسمائها وأعدادها) مش من قالب واحد.
**اتجرب واتشال:** أول محاولة ولّدت بلوك موحّد «إيه اللي في التصنيف» بالقايمة والأعداد — طلع نص شبه متطابق على ٩ صفحات (نفس المشكلة اللي بنصلحها) وفيه أسماء لينكات مش نماذج. **اترجع بالكامل** (`git checkout`) ومتنشرش.

## دفعة ١ — صفحات فهرسة (٢١ ديسمبر ٢٠٢٦)
القياس: كلمات النص الوصفي فقط (خارج القوائم واللينكات) — هو ما يقيسه الملف.

| الصفحة | قبل | بعد | مصدر النص |
|---|---|---|---|
| all-pages.html | 30 | 175 | أقسام الصفحة السبعة وأعدادها من عناوينها |
| articles/index.html | 86 | 213 | مواضيع مقالات منشورة فعلًا (SLA، خدمات محاسبية، حراسة، تصميم مواقع) |
| all-templates.html | 154 | 269 | مجموعات التصنيف وأعدادها من عناوينها |

لا نص متطابق بين الثلاث؛ كل واحد مبني على محتوى صفحته. لم يُلمس أي بند عقد.
ملاحظة معلقة للمالك: h1 في all-templates.html يقول «أبجديًا» والجسم مرتب بالتصنيف — تناقض قائم قبل التعديل، لم أغيّر العنوان.

## دفعة ٢أ — كوبي حول العقد لثلاث صفحات غير عقود (٢١ ديسمبر ٢٠٢٦)
| الصفحة | البلوكات | قبل | بعد |
|---|---|---|---|
| which-contract.html | ٢ (قسم «كيف تختار بين نموذجين قريبين» + ٤ أسئلة حقيقية بدل العامين) | ٦٢٠ | ٩٢٩ |
| hr-payroll-calculator-tool.html | ٢ (٤ أسئلة عن الأداة بدل السؤال الآلي + «أخطاء شائعة في حساب الرواتب») | ٦٧٥ | ٨٤٧ |
| explained/commercial-lease.html | ٣ (مدخل الجدول + «النموذج الكامل» + ٤ أسئلة) | ١٢٨١ | ١٣٦٢ |
مفيش بند عقد اتلمس · الجداول زي ما هي · الجيتات الـ١٤ خضراء.

## دفعة ٣ — ١٥ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٤٧ بلوك (٣ لكل صفحة + سؤال آلي مستبدل في sale · subcontracting): مقدمة مخصصة بدل الموحدة · «النموذج الكامل» مخصصة · بلوك «إيه اللي بيتغير حسب حالتك» · استبدال سؤال «هل النموذج منشور كاملًا؟».
الصفحات: sale · individual-employment · subcontracting · furniture-lease · building-management · food-truck-sale · sales-rep-commission · investment · home-care · hotel-management · security-systems · fitout-contract · company-incorporation · stable-unit-lease · delay-compensation.
صفر فشل · الجداول والعقود ما اتلمستش · الجيتات الـ١٤ خضراء.

## دفعة ٤ — ١٥ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٤٩ بلوك من ٤٩: internal-audit-services · photo-video · delivery-rider · office-lease · car-rental · government-transactions · angel-investor · sponsorship · warehouse-lease · equipment-rental · safe-agreement · manpower-recruitment · freight-logistics · interest-free-loan · founders-agreement.
مقدمة مخصصة · «النموذج الكامل» · «إيه اللي بيتغير حسب حالتك» بعد «أخطاء شائعة» · استبدال السؤال الآلي في ٤ صفحات. صفر فشل · الجيتات خضراء.

## دفعة ٥ — ١٥ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٥٣ بلوك من ٥٣: graphic-design-branding · car-workshop · real-estate-brokerage-contract · seed-round · notary-lease · maintenance · service-level · shelf-space · website-design · murabaha · cafe-management · used-car-sale · digital-campaigns · private-tutoring · data-processing.
صفر فشل · الجداول والعقود ما اتلمستش · الجيتات الـ١٤ خضراء.

## دفعة ٦ — ٢٥ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٦٠ بلوك من ٦٠: residential-lease · mutual-termination · vacant-land-sale · manpower-supply · restaurant-management · software-development · freelance · construction-supervision · contracting · event-supplies · travel-agency · yacht-charter · residential-compound · parking-operation · commercial-complex-management · engineering-consultancy · elevator-maintenance · usufruct-investment · transport-vehicle-lease · real-estate-partnership · software-license · employee-secondment · distribution · food-truck · partnership.
صفر فشل · الجيتات الـ١٤ خضراء.

## دفعة ٧ — ٢٥ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٦٤ بلوك من ٦٤ (مقدمة مخصصة + «النموذج الكامل» + السؤال الآلي حيث وُجد). البنود مذكورة بأسمائها لا بأرقامها.
صفر فشل · صفر نص موحّد متبقٍ · الجيتات الـ١٤ خضراء.

## دفعة ٨ — ٢٢ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٥٧ بلوك من ٥٧ (٩ صفحات ×٢ · ١٣ صفحة ×٣). صفر فشل · الجيتات الـ١٤ خضراء.

## دفعة ٩ — ٢٥ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٦٢ بلوك من ٦٤: ٢٤ صفحة اتنفذت بالكامل. **تعارض واحد:** `explained/commercial-lease.html` بلوكاته في الدفعة ٩ بتستهدف المقدمة الموحدة القديمة، وهي اتبدلت بالفعل في دفعة ٢أ بنص مخصص أحدث على اللايف — فمفيش استبدال تاني (مفيش تكرار ولا نص قديم مرجوع). محتاج قرار: نسيب نسخة دفعة ٢أ (الحيّة) ولا نستبدلها بنسخة دفعة ٩.

## دفعة ١٠ — ٢٥ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٥٥ بلوك من ٥٥ (٢٠ صفحة ×٢ · ٥ صفحات ×٣). صفر فشل · الجيتات الـ١٤ خضراء.

## دفعة ١١ — ٣٤ صفحة /explained/ (٢١ ديسمبر ٢٠٢٦)
٨٠ بلوك من ٨٠ بعد إصلاح يدوي لصفحة واحدة: `remote-work-request.html` (بلوكها الأول «مكان المقدمة الموحدة» والموحدة مش موجودة في الصفحة، فاتحط بعد عنوان «البنود التي يجب التفاوض عليها»).
سطر التوجيه «**يستبدل لحد:**» اتشال من كل بلوك قبل النشر (مش جزء من النص).
سجل الاستثناءات: `.github/internal/EXCLUSIONS-custom-copy.md`. الجيتات الـ١٤ خضراء.

## دفعة ١٢ — ٢٠ صفحة /explained/ (آخر العائلة · ٢١ ديسمبر ٢٠٢٦)
٢٠ بلوك من ٢٠: استبدال السؤال الآلي في كل صفحة بسؤال حقيقي من جدولها.
`gov-financial-claim.html` ملهاش قسم «أسئلة متكررة» (صفحة مقالية)، فالسؤال اتحط بعد قسم «الخصم من المستحقات بدل ال...».
صفر فشل · صفر تكرار · الجيتات الـ١٤ خضراء.

## دفعة ١٣ — ٢٥ صفحة «إمتى تحتاج رأيًا قانونيًا» (٢١ ديسمبر ٢٠٢٦)
٢٥ بلوك من ٢٥: النص الموحّد (١٠٣ كلمات على ٩٩ صفحة) اتبدل بنص مخصص لكل ورقة، والعنوان زي ما هو.
صفر فشل · صفر تكرار · الجيتات الـ١٤ خضراء.

## دفعة ١٤ — ٢٥ صفحة «إمتى تحتاج رأيًا قانونيًا» (٢١ ديسمبر ٢٠٢٦)
٢٥ بلوك من ٢٥. صفر فشل · الجيتات الـ١٤ خضراء.

## دفعة ١٥ — ٢٥ صفحة «إمتى تحتاج رأيًا قانونيًا» (٢١ ديسمبر ٢٠٢٦)
٢٥ بلوك من ٢٥. صفر فشل · الجيتات الـ١٤ خضراء. (المتبقي في البلوك: ٢٤ صفحة = دفعة ١٦)

## دفعة ١٦ — ٢٤ صفحة «إمتى تحتاج رأيًا قانونيًا» (ختام البلوك · ٢١ ديسمبر ٢٠٢٦)
٢٤ بلوك من ٢٤. البلوك ده اتقفل بالكامل: ٩٩ صفحة، كل واحدة بنصها المخصص.
صفر فشل · الجيتات الـ١٤ خضراء.

## دفعة ٢ب — ٧ صفحات عقود (٢١ ديسمبر ٢٠٢٦)
٢٤ بلوك من ٢٤: residential-lease (٣) · commercial-lease (٣) · contracting-contract (٤) · building-materials-supply-contract (٤) · property-sale-contract (٣) · distribution-agreement (٤) · land-lease (٣).
كل بلوك بره جسم العقد: «إمتى تستخدمه» موسّع · «إيه اللي بيتغير حسب حالتك» جديد · «أخطاء شائعة» موسّع · «أسئلة متكررة» من بنود العقد.
**تحقق آلي:** جسم العقد (من «بنود العقد» لحد «ملاحق العقد») **مطابق بايت ببايت** للأصل في السبع صفحات، وعدد البنود زي ما هو (٢٣/٢١/٢٣/٢١/٢٢/١٥/٢١).
