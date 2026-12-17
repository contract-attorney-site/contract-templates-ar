#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 2: build family collection pages, delete their thin members and the
zero-impression law articles, rewrite internal links, regenerate the sitemap,
and write the old->new map for the edge."""
import os, re, csv, json, glob, html, subprocess, collections

ROOT = os.getcwd()
def read(p): return open(p, encoding='utf-8', errors='surrogateescape').read()
def write(p, s): open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)

EMBED = {"members": {"sale-of": ["sale-of-anothers-property.html", "sale-of-bare-ownership-only.html", "sale-of-bare-ownership.html", "sale-of-fungible-goods.html", "sale-of-future-thing.html", "sale-of-goods-by-endorsing-documents.html", "sale-of-patent.html", "sale-of-right-of-drinking-water.html", "sale-of-right-of-way.html", "sale-of-shares-in-company-under-formation.html", "sale-of-state-private-property.html"], "sale-with": ["sale-with-disposal-restriction.html", "sale-with-exchange-valuation.html", "sale-with-mutual-easements.html", "sale-with-substitution-condition.html"], "hr-employee": ["hr-employee-absconding-report.html", "hr-employee-absence-report.html", "hr-employee-commendation-letter.html", "hr-employee-data-request.html", "hr-employee-data-update-form.html", "hr-employee-death-report.html", "hr-employee-file-completion.html", "hr-employee-financial-guarantee-request.html", "hr-employee-general-record.html", "hr-employee-general-register.html", "hr-employee-grievance-letter.html", "hr-employee-housing-handover.html", "hr-employee-id-cards-register.html", "hr-employee-information-request.html", "hr-employee-number-allocation.html", "hr-employee-number-assignment.html", "hr-employee-performance-record.html", "hr-employee-personal-card.html", "hr-employee-proposal-followup-register.html", "hr-employee-reference-letter.html", "hr-employee-status-change.html", "hr-employee-suggestions-form.html", "hr-employee-training-record.html"], "receipt-of": ["receipt-of-agent-expenses-recovery.html", "receipt-of-agent-removal.html", "receipt-of-authorization-for-modifications.html", "receipt-of-building-materials-delivery.html", "receipt-of-client-settlement-with-lawyer.html", "receipt-of-company-dissolution.html", "receipt-of-company-term-extension.html", "receipt-of-design-fees-payment.html", "receipt-of-gift-acceptance-and-delivery.html", "receipt-of-gift-refusal.html", "receipt-of-loan-object-delivery.html", "receipt-of-loaned-item-return.html", "receipt-of-partner-share-after-liquidation.html", "receipt-of-partner-withdrawal.html", "receipt-of-price-in-barter.html", "receipt-of-promise-to-accept-agency.html", "receipt-of-promise-to-terminate-lease.html", "receipt-of-release-of-possessory-mortgage.html", "receipt-of-sold-item.html", "receipt-of-waiver-of-demolition-request.html", "receipt-of-waiver-of-sale-promise-right.html"], "hr-termination": ["hr-termination-absence.html", "hr-termination-business-needs.html", "hr-termination-business-requirements.html", "hr-termination-disciplinary-outcome.html", "hr-termination-documented-disciplinary-action.html", "hr-termination-false-application-data.html", "hr-termination-false-data.html", "hr-termination-fixed-term-expiry.html", "hr-termination-grave-breach.html", "hr-termination-health-unfitness.html", "hr-termination-medical-unfitness.html", "hr-termination-performance-after-warning.html", "hr-termination-poor-performance.html", "hr-termination-probation-failure.html", "hr-termination-retirement-age.html"], "lifetime-allowance": ["lifetime-allowance-as-secured-compensation.html", "lifetime-allowance-for-parents.html", "lifetime-allowance-under-gift-contract.html", "lifetime-allowance-under-loan-contract.html", "lifetime-allowance-under-sale-contract.html"], "joint-venture": ["joint-venture-for-purchasing-goods.html", "joint-venture-for-quarry-exploitation.html", "joint-venture-for-shop-exploitation.html", "joint-venture-partnership.html"], "barter-contract": ["barter-contract-for-disputed-right.html", "barter-contract-for-easement-rights.html", "barter-contract-for-usufruct-rights.html", "barter-contract-without-exchange-rate.html"], "loan-of": ["loan-of-car.html", "loan-of-dwelling.html", "loan-of-fungible-thing.html", "loan-of-vacant-land.html"], "release-of": ["release-of-aircraft-mortgage.html", "release-of-commercial-premises-mortgage.html", "release-of-guarantor.html", "release-of-ship-mortgage.html"], "hr-medical": ["hr-medical-card-replacement.html", "hr-medical-care-covered-employees-sheet.html", "hr-medical-claims-followup.html", "hr-medical-insurance-add-beneficiary.html", "hr-medical-insurance-card-receipt.html", "hr-medical-insurance-members-sheet.html", "hr-medical-referral-lab.html", "hr-medical-treatment-suspension-letter.html"], "congratulations-letter": ["congratulations-letter-company-anniversary.html", "congratulations-letter-eid-al-adha.html", "congratulations-letter-eid-al-fitr.html", "congratulations-letter-graduation.html", "congratulations-letter-national-day.html", "congratulations-letter-new-business.html", "congratulations-letter-new-partnership.html", "congratulations-letter-promotion.html", "congratulations-letter-ramadan.html", "congratulations-letter-return-from-travel.html", "congratulations-letter-success.html", "congratulations-letter-wedding.html"], "hr-handbook": ["hr-handbook-amendment-proposal.html", "hr-handbook-amendment-suggestions.html", "hr-handbook-distribution-and-amendment-log.html", "hr-handbook-distribution-register.html", "hr-handbook-receipt-acknowledgment.html"], "thank-you": ["thank-you-letter-after-interview.html", "thank-you-letter-customer.html", "thank-you-letter-employee-departure.html", "thank-you-letter-employee.html", "thank-you-letter-external-body.html", "thank-you-letter-partner.html", "thank-you-letter-supplier.html", "thank-you-letter-team.html"], "hr-secondment": ["hr-secondment-advance-request.html", "hr-secondment-advance.html", "hr-secondment-assignment-statement.html", "hr-secondment-assignment.html", "hr-secondment-completion-report.html"], "hr-internal-work": ["hr-internal-memo-form.html", "hr-internal-memo.html", "hr-internal-training-program.html", "hr-internal-transfer-form.html", "hr-work-injuries-register.html", "hr-work-injury-investigation.html", "hr-work-injury-report.html", "hr-work-rules-acknowledgment.html", "hr-working-hours-instructions-acknowledgment.html", "hr-working-hours-instructions.html"]}, "law": {"civil-code-131-1948/article-129.html": "civil-code-131-1948/chapter-01.html", "civil-code-131-1948/article-167.html": "civil-code-131-1948/chapter-03.html", "civil-code-131-1948/article-173.html": "civil-code-131-1948/chapter-03.html", "civil-code-131-1948/article-184.html": "civil-code-131-1948/chapter-04.html", "civil-code-131-1948/article-211.html": "civil-code-131-1948/chapter-07.html", "civil-code-131-1948/article-230.html": "civil-code-131-1948/chapter-08.html", "civil-code-131-1948/article-237.html": "civil-code-131-1948/chapter-09.html", "civil-code-131-1948/article-251.html": "civil-code-131-1948/chapter-09.html", "civil-code-131-1948/article-254.html": "civil-code-131-1948/chapter-09.html", "civil-code-131-1948/article-259.html": "civil-code-131-1948/chapter-09.html", "civil-code-131-1948/article-274.html": "civil-code-131-1948/chapter-10.html", "civil-code-131-1948/article-294.html": "civil-code-131-1948/chapter-12.html", "civil-code-131-1948/article-302.html": "civil-code-131-1948/chapter-12.html", "civil-code-131-1948/article-326.html": "civil-code-131-1948/chapter-15.html", "civil-code-131-1948/article-336.html": "civil-code-131-1948/chapter-15.html", "civil-code-131-1948/article-338.html": "civil-code-131-1948/chapter-15.html", "civil-code-131-1948/article-351.html": "civil-code-131-1948/chapter-16.html", "civil-code-131-1948/article-352.html": "civil-code-131-1948/chapter-16.html", "civil-code-131-1948/article-357.html": "civil-code-131-1948/chapter-16.html", "civil-code-131-1948/article-360.html": "civil-code-131-1948/chapter-16.html", "civil-code-131-1948/article-364.html": "civil-code-131-1948/chapter-16.html", "civil-code-131-1948/article-421.html": "civil-code-131-1948/chapter-18.html", "civil-code-131-1948/article-441.html": "civil-code-131-1948/chapter-18.html", "civil-code-131-1948/article-447.html": "civil-code-131-1948/chapter-18.html", "civil-code-131-1948/article-470.html": "civil-code-131-1948/chapter-18.html", "civil-code-131-1948/article-494.html": "civil-code-131-1948/chapter-20.html", "civil-code-131-1948/article-501.html": "civil-code-131-1948/chapter-20.html", "civil-code-131-1948/article-517.html": "civil-code-131-1948/chapter-21.html", "civil-code-131-1948/article-525.html": "civil-code-131-1948/chapter-21.html", "civil-code-131-1948/article-544.html": "civil-code-131-1948/chapter-22.html", "civil-code-131-1948/article-570.html": "civil-code-131-1948/chapter-24.html", "civil-code-131-1948/article-576.html": "civil-code-131-1948/chapter-24.html", "civil-code-131-1948/article-581.html": "civil-code-131-1948/chapter-24.html", "civil-code-131-1948/article-588.html": "civil-code-131-1948/chapter-24.html", "civil-code-131-1948/article-589.html": "civil-code-131-1948/chapter-24.html", "civil-code-131-1948/article-592.html": "civil-code-131-1948/chapter-24.html", "civil-code-131-1948/article-606.html": "civil-code-131-1948/chapter-24.html", "civil-code-131-1948/article-641.html": "civil-code-131-1948/chapter-25.html", "civil-code-131-1948/article-644.html": "civil-code-131-1948/chapter-25.html", "civil-code-131-1948/article-649.html": "civil-code-131-1948/chapter-26.html", "civil-code-131-1948/article-650.html": "civil-code-131-1948/chapter-26.html", "civil-code-131-1948/article-651.html": "civil-code-131-1948/chapter-26.html", "civil-code-131-1948/article-657.html": "civil-code-131-1948/chapter-26.html", "civil-code-131-1948/article-662.html": "civil-code-131-1948/chapter-26.html", "civil-code-131-1948/article-669.html": "civil-code-131-1948/chapter-26.html", "civil-code-131-1948/article-671.html": "civil-code-131-1948/chapter-26.html", "civil-code-131-1948/article-676.html": "civil-code-131-1948/chapter-27.html", "civil-code-131-1948/article-682.html": "civil-code-131-1948/chapter-27.html", "civil-code-131-1948/article-685.html": "civil-code-131-1948/chapter-27.html", "civil-code-131-1948/article-687.html": "civil-code-131-1948/chapter-27.html", "civil-code-131-1948/article-95.html": "civil-code-131-1948/chapter-01.html", "labor-law-14-2025/article-100.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-105.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-106.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-107.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-109.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-11.html": "labor-law-14-2025/chapter-02.html", "labor-law-14-2025/article-111.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-114.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-122.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-142.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-153.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-159.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-170.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-172.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-177.html": "labor-law-14-2025/chapter-07.html", "labor-law-14-2025/article-179.html": "labor-law-14-2025/chapter-07.html", "labor-law-14-2025/article-18.html": "labor-law-14-2025/chapter-03.html", "labor-law-14-2025/article-185.html": "labor-law-14-2025/chapter-07.html", "labor-law-14-2025/article-187.html": "labor-law-14-2025/chapter-07.html", "labor-law-14-2025/article-188.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-19.html": "labor-law-14-2025/chapter-03.html", "labor-law-14-2025/article-190.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-192.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-199.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-202.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-203.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-204.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-206.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-217.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-219.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-223.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-224.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-229.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-231.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-237.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-238.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-239.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-241.html": "labor-law-14-2025/chapter-08.html", "labor-law-14-2025/article-245.html": "labor-law-14-2025/chapter-09.html", "labor-law-14-2025/article-253.html": "labor-law-14-2025/chapter-10.html", "labor-law-14-2025/article-26.html": "labor-law-14-2025/chapter-03.html", "labor-law-14-2025/article-261.html": "labor-law-14-2025/chapter-12.html", "labor-law-14-2025/article-268.html": "labor-law-14-2025/chapter-14.html", "labor-law-14-2025/article-272.html": "labor-law-14-2025/chapter-14.html", "labor-law-14-2025/article-275.html": "labor-law-14-2025/chapter-15.html", "labor-law-14-2025/article-276.html": "labor-law-14-2025/chapter-15.html", "labor-law-14-2025/article-282.html": "labor-law-14-2025/chapter-16.html", "labor-law-14-2025/article-29.html": "labor-law-14-2025/chapter-03.html", "labor-law-14-2025/article-293.html": "labor-law-14-2025/chapter-16.html", "labor-law-14-2025/article-295.html": "labor-law-14-2025/chapter-16.html", "labor-law-14-2025/article-35.html": "labor-law-14-2025/chapter-04.html", "labor-law-14-2025/article-41.html": "labor-law-14-2025/chapter-04.html", "labor-law-14-2025/article-42.html": "labor-law-14-2025/chapter-04.html", "labor-law-14-2025/article-48.html": "labor-law-14-2025/chapter-04.html", "labor-law-14-2025/article-5.html": "labor-law-14-2025/chapter-02.html", "labor-law-14-2025/article-58.html": "labor-law-14-2025/chapter-04.html", "labor-law-14-2025/article-65.html": "labor-law-14-2025/chapter-04.html", "labor-law-14-2025/article-67.html": "labor-law-14-2025/chapter-04.html", "labor-law-14-2025/article-75.html": "labor-law-14-2025/chapter-05.html", "labor-law-14-2025/article-8.html": "labor-law-14-2025/chapter-02.html", "labor-law-14-2025/article-80.html": "labor-law-14-2025/chapter-05.html", "labor-law-14-2025/article-83.html": "labor-law-14-2025/chapter-05.html", "labor-law-14-2025/article-92.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-93.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-94.html": "labor-law-14-2025/chapter-06.html", "labor-law-14-2025/article-96.html": "labor-law-14-2025/chapter-06.html"}}

FAM = [
 ('sale-of', r'^sale-of', 'نماذج عقود البيع — النصوص الكاملة',
  'عقود البيع التي تنقل ملكية شيء محدد إلى المشتري مقابل ثمن، وتشمل البيع الوارد على ملك الغير وعلى حق الرقبة وعلى المنقولات. تجمع هذه الصفحة نصوص النماذج كما نُشرت، كل نموذج في قسمه بعنوانه، ليقارن القارئ بين الصيغ ويختار ما يوافق موضوعه. النماذج إرشادية وتحتاج تعديلًا على بياناتك قبل الاستخدام.'),
 ('sale-with', r'^sale-with', 'عقود البيع بشرط — النصوص الكاملة',
  'صيغ بيع تربط العقد بشرط أو قيد: حظر التصرف، أو شرط العينية، أو إنشاء حقوق ارتفاق، أو المقايضة بمعدل. تجمع الصفحة نصوص النماذج كاملة ليقارن بينها من يحتاج بيعًا مقيدًا بشرط. النصوص منشورة كما هي، وكل نموذج يحدد في بنوده ما يترتب على الشرط.'),
 ('hr-employee', r'^hr-employee', 'نماذج شؤون الموظفين — النصوص الكاملة',
  'نماذج تخص الموظف نفسه: بلاغات الغياب والهروب، وطلبات المعلومات، وخطابات التكريم، وما يشبهها من مراسلات تُحفظ في ملف الموظف. تجمع الصفحة نصوصها كاملة بعناوينها، وكل نموذج معدّ ليملأ ببيانات الواقعة وتاريخها قبل الإرسال.'),
 ('receipt-of', r'^receipt-of', 'نماذج إقرارات الاستلام والرد — النصوص الكاملة',
  'إقرارات تُثبت واقعة: استلام مواد أو مستندات، أو رد ما أنفقه الوكيل، أو الإذن بإجراء تعديلات، أو تنحي الوكيل. تجمع الصفحة نصوصها كاملة، وكل إقرار يحدد ما يُثبت وتاريخه والموقع عليه.'),
 ('hr-termination', r'^hr-termination', 'نماذج إنهاء الخدمة — النصوص الكاملة',
  'خطابات إنهاء الخدمة لأسباب مختلفة: الغياب، أو ظروف واحتياجات العمل، أو إجراء جزائي، أو غيرها. تجمع الصفحة نصوص الخطابات كاملة ليقارن بينها من يحتاج سببًا بعينه، وكل خطاب يذكر الواقعة وتاريخها والأثر المترتب عليها.'),
 ('lifetime-allowance', r'^lifetime-allowance', 'نماذج تقرير المرتب مدى الحياة — النصوص الكاملة',
  'صيغ لتقرير مرتب يُدفع مدى الحياة، سواء بموجب هبة أو قرض أو تعويض مضمون برهن رسمي، أو لوالدين مدى حياتهما. تجمع الصفحة النصوص كاملة، وكل صيغة تبين مصدر الالتزام وضمانه ومدة السريان.'),
 ('joint-venture', r'^joint-venture', 'نماذج عقود الشركة المحاصة — النصوص الكاملة',
  'عقود شركة المحاصة: اتفاق بين شريكين أو أكثر على استغلال مشروع أو سلعة أو محل، مع اقتسام النتيجة. تجمع الصفحة نصوص النماذج كاملة، وكل نموذج يحدد موضوع المحاصة وحصة كل شريك وطريقة التصفية.'),
 ('barter-contract', r'^barter', 'نماذج عقود المقايضة — النصوص الكاملة',
  'عقود مقايضة تُبادل فيها حقوق أو أشياء دون ثمن نقدي: حقوق انتفاع، أو ارتفاق، أو حق متنازع فيه. تجمع الصفحة النصوص كاملة، وكل عقد يبين محل المقايضة وما يترتب على التنازل.'),
 ('loan-of', r'^loan-of', 'نماذج عقود العارية والقرض — النصوص الكاملة',
  'صيغ عارية يُنتفع فيها بالشيء دون مقابل: سيارة، أو مسكن، أو أرض، إضافة إلى قرض الأشياء المثلية. تجمع الصفحة نصوصها كاملة، وكل صيغة تبين الشيء ومدة الانتفاع وما يلتزم به المنتفع عند الرد.'),
 ('release-of', r'^release-of', 'نماذج الإبراء ومحو الرهن — النصوص الكاملة',
  'إقرارات وعقود تُنهي التزامًا: إبراء كفيل من الكفالة، أو محو قيد رهن رسمي على عقار أو طائرة أو سفينة مع التخالص. تجمع الصفحة النصوص كاملة، وكل صيغة تبين الالتزام المنتهي وما يترتب على إنهائه.'),
 ('hr-medical', r'^hr-medical', 'نماذج التأمين الطبي — النصوص الكاملة',
  'نماذج تخص الرعاية الطبية للموظفين: إضافة مستفيد إلى التأمين، وكشوف المشمولين، ومتابعة المطالبات، وبدل فاقد للبطاقة. تجمع الصفحة نصوصها كاملة، وكل نموذج معدّ ليملأ ببيانات الموظف والمستفيد.'),
 ('congratulations-letter', r'^congratulations', 'نماذج خطابات التهنئة — النصوص الكاملة',
  'خطابات تهنئة لمناسبات مختلفة: الأعياد، وذكرى التأسيس، والتخرج، والترقية، وما يشبهها. تجمع الصفحة نصوصها كاملة، وكل خطاب يخاطب الجهة أو الشخص مباشرة ويذكر المناسبة.'),
 ('hr-handbook', r'^hr-handbook', 'نماذج دليل الموارد البشرية — النصوص الكاملة',
  'نماذج مرتبطة بدليل الموارد البشرية ولوائح العمل: مقترحات التعديل، وسجلات التوزيع، وما يوثق إصدار الدليل وتحديثه. تجمع الصفحة نصوصها كاملة، وكل نموذج يبين ما يُسجل ومن يعتمده.'),
 ('thank-you', r'^thank-you', 'نماذج خطابات الشكر — النصوص الكاملة',
  'خطابات شكر تُرسل بعد مقابلة عمل، أو لعميل على ثقته، أو لموظف عند انتهاء خدمته أو على أداء متميز. تجمع الصفحة نصوصها كاملة، وكل خطاب يخاطب الشخص مباشرة ويذكر سبب الشكر.'),
 ('hr-secondment', r'^hr-secondment', 'نماذج الانتداب — النصوص الكاملة',
  'نماذج الانتداب: بيان التكليف بالانتداب، وطلبات صرف السلفة الخاصة به. تجمع الصفحة نصوصها كاملة، وكل نموذج يبين جهة الانتداب ومدته وما يترتب عليه من مستحقات.'),
 ('hr-internal-work', r'^hr-(internal|work)', 'خطابات العمل الداخلية — النصوص الكاملة',
  'مراسلات داخلية بين الإدارات: مذكرات رسمية، ووصف برامج تدريبية، والنقل الداخلي، وما يشبهها من نماذج تُستخدم داخل المنشأة. تجمع الصفحة نصوصها كاملة، وكل نموذج يحدد الجهة المخاطبة والمطلوب منها.'),
]

files = [f for f in glob.glob('*.html')]
def is_stub(f):
    return 'http-equiv="refresh"' in read(f)[:4000]

# article -> chapter map (for the zero-impression law pages)
art2chap = {}
for f in glob.glob('*/chapter-*.html'):
    s = read(f)
    for n in re.findall(r'id="a(\d+)"', s):
        d = f.split('/')[0]
        art2chap['%s/article-%s.html' % (d, n)] = f

shell = read('hr-first-warning-letter.html')
head_end = shell.find('<main class="wrap">')
tail_start = shell.find('</main>')
SHELL_HEAD, SHELL_TAIL = shell[:head_end], shell[tail_start + len('</main>'):]

def fulltext(f):
    s = read(f)
    i = s.find('id="contract-fulltext"')
    if i < 0:
        return ''
    j = s.find('>', i) + 1
    c = [x for x in (s.find('<section', j), s.find('<div class="ac-dl', j)) if x > 0]
    frag = s[j:min(c)] if c else s[j:]
    frag = re.sub(r'(?is)<h2[^>]*id="sec-\d+"[^>]*>\s*نص النموذج\s*</h2>', '', frag)
    return frag.strip()

os.makedirs('collections', exist_ok=True)
removals = []
built = []

for slug, rx, title, intro in FAM:
    members = [f for f in EMBED['members'].get(slug, []) if os.path.exists(f)]
    if not members:
        continue
    members.sort()
    parts = ['<div class="crumbs"><a href="/index.html" class="muted">الرئيسية</a> <span>/</span> '
             '<a href="/catalog.html" class="muted">كل النماذج</a> <span>/</span> %s</div>' % html.escape(title),
             '<h1 class="law-h1">%s (%d نموذجًا)</h1>' % (html.escape(title), len(members)),
             '<p class="law-kicker">%s</p>' % html.escape(intro)]
    for f in members:
        t = re.search(r'<title>(.*?)</title>', read(f), re.S)
        t = re.sub(r'\s*\|\s*محامي عقود\s*$', '', t.group(1)).strip() if t else f
        parts.append('<section class="coll-item"><h2>%s</h2>%s</section>' % (html.escape(t), fulltext(f)))
        removals.append((f, 'collections/%s.html' % slug))
    body = '\n'.join(parts)
    page = '/collections/%s.html' % slug
    head = SHELL_HEAD
    head = re.sub(r'<title>.*?</title>', '<title>%s | محامي عقود</title>' % html.escape(title), head, count=1, flags=re.S)
    desc = ('%s %d نموذجًا بنصوصها الكاملة، مجموعة في صفحة واحدة بأقسام وعناوين. %s'
            % (title, len(members), 'نماذج إرشادية تحتاج تعديلًا على بياناتك.'))[:158]
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), head, count=1)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com' + page + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com' + page + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com/og/arabiccontracts-default-1200x630.jpg' + m.group(2), head, count=1)
    head = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com/og/arabiccontracts-default-1200x630.jpg' + m.group(2), head, count=1)
    write('collections/%s.html' % slug, head + '<main class="wrap">\n' + body + '\n</main>' + SHELL_TAIL)
    built.append((slug, len(members)))

# zero-impression law articles -> their chapter
law_del = []
for f, tgt in EMBED['law'].items():
    if os.path.exists(f):
        law_del.append((f, tgt))
        removals.append((f, tgt))

# delete members + law articles
for f, _ in removals:
    if os.path.exists(f):
        os.remove(f)

# rewrite internal links to the new targets
m = {'/' + a: '/' + b for a, b in removals}
nlinks = 0
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'build/')):
        continue
    s = read(f)
    o = s
    for a, b in m.items():
        s = s.replace('href="%s"' % a, 'href="%s"' % b)
    if s != o:
        write(f, s)
        nlinks += 1

# index page for the collections
idx = ['<div class="crumbs"><a href="/index.html" class="muted">الرئيسية</a> <span>/</span> كل النماذج</div>',
       '<h1 class="law-h1">مجموعات النماذج — النصوص الكاملة</h1>',
       '<p class="law-kicker">صفحات تجمع نصوص كل مجموعة من النماذج في مكان واحد، لقراءتها متصلة ومقارنتها قبل الاختيار.</p>',
       '<ul>']
for slug, n in built:
    idx.append('<li><a href="/collections/%s.html">%s</a> — %d نموذجًا</li>'
               % (slug, html.escape(dict((s, t) for s, _, t, _ in FAM)[slug]), n))
idx.append('</ul>')
head = SHELL_HEAD
head = re.sub(r'<title>.*?</title>', '<title>مجموعات النماذج — النصوص الكاملة | محامي عقود</title>', head, count=1, flags=re.S)
head = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda x: x.group(1) + 'https://arabiccontracts.com/collections/' + x.group(2), head, count=1)
write('collections/index.html', head + '<main class="wrap">\n' + '\n'.join(idx) + '\n</main>' + SHELL_TAIL)

with open('/tmp/removals.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['old_url', 'new_url'])
    for a, b in removals:
        w.writerow(['https://arabiccontracts.com/' + a, 'https://arabiccontracts.com/' + b])


# re-point existing redirects whose target we just deleted
m2 = {'/' + a: '/' + b for a, b in removals}
rp = '.github/internal/guard/redirects.json'
red = json.load(open(rp, encoding='utf-8'))
fr = red['file_redirects']
nrep = 0
for k, v in list(fr.items()):
    if v in m2:
        fr[k] = m2[v]
        nrep += 1
json.dump(red, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, v in fr.items():
    src = k.lstrip('/')
    if not os.path.exists(src):
        continue
    s = read(src)
    if 'http-equiv="refresh"' not in s[:4000]:
        continue
    s2 = re.sub(r'(http-equiv="refresh" content="0;\s*url=)[^"]+', lambda m: m.group(1) + v, s, count=1)
    s2 = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + 'https://arabiccontracts.com' + v + m.group(2), s2, count=1)
    if s2 != s:
        write(src, s2)
print('redirects re-pointed:', nrep)

subprocess.run([__import__('sys').executable, 'tools/sitemap.py'], check=False)
print('collections built:', built)
print('removed:', len(removals), 'law:', len(law_del), 'files relinked:', nlinks)
