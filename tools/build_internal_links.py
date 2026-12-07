import re, os, json

# ---- contracts grouped by topic (each group >= 4 so every page gets 3-6 siblings) ----
CLUSTERS = {
 'إيجار عقاري': ['commercial-lease', 'residential-lease', 'furnished-property-lease', 'land-lease', 'sublease-contract'],
 'بيع ونقل ملكية': ['property-sale-contract', 'vacant-land-sale-contract', 'offplan-unit-sale-contract',
                     'property-gift-contract', 'property-partition-contract', 'asset-sale-agreement'],
 'إدارة وتشغيل عقارات': ['property-management-contract', 'commercial-complex-management-contract',
                          'residential-compound-management-contract', 'parking-operation-contract',
                          'roof-utilization-contract', 'usufruct-investment-contract'],
 'بناء وإشراف هندسي': ['contracting-contract', 'subcontracting-contract', 'construction-supervision-contract',
                        'renovation-supervision-contract', 'mep-supervision-contract', 'building-renovation-contract'],
 'صيانة وتشغيل': ['maintenance-contract', 'elevator-maintenance-contract', 'operation-maintenance-contract',
                   'building-safety-inspection-contract', 'hosting-maintenance-contract', 'cleaning-services-contract'],
 'خدمات مهنية': ['consulting-agreement', 'engineering-consultancy-contract', 'property-valuation-contract',
                  'accounting-services-contract', 'legal-fees-contract', 'services-agreement'],
 'تسويق وعلامات': ['marketing-services', 'influencer-marketing-contract', 'social-media-management',
                    'trademark-license-contract', 'franchise-agreement'],
 'توريد وتجارة': ['supply-agreement', 'heavy-equipment-supply-contract', 'building-materials-supply-contract',
                   'distribution-agreement', 'manufacturing-contract', 'commercial-agency-agreement'],
 'عمل وتوظيف': ['full-time', 'free-work', 'non-compete-agreement', 'recruitment-services-agreement',
                 'mutual-termination-agreement'],
 'تقنية وبيانات': ['software-development-contract', 'saas-subscription-agreement', 'data-protection-agreement',
                    'nda-mutual', 'hosting-maintenance-contract'],
 'شركات وشراكات': ['partnership-contract', 'agency-contract', 'commercial-agency-agreement', 'franchise-agreement',
                    'asset-sale-agreement', 'commercial-arbitration-agreement'],
 'تمويل ووساطة عقارية': ['private-property-finance-contract', 'real-estate-brokerage-contract',
                          'property-valuation-contract', 'usufruct-investment-contract'],
 'أمن وخدمات مرافق': ['security-services-contract', 'cleaning-services-contract', 'maintenance-contract', 'services-agreement'],
 'تأجير معدات': ['equipment-rental-contract', 'heavy-equipment-supply-contract', 'building-materials-supply-contract',
                  'supply-agreement'],
}

# ---- form / letter pages -> the full contract they operate under ----
FORM_GROUPS = {
 'full-time': [
   'absence-justification', 'annual-leave-request', 'sick-leave-request', 'unpaid-leave-request',
   'occasion-leave-request', 'hajj-leave-request', 'exam-leave-request', 'leave-extension-request',
   'remote-work-request', 'return-to-work-declaration', 'resignation-request', 'clearance-certificate',
   'experience-certificate', 'salary-certificate', 'salary-receipt-acknowledgment', 'salary-deduction-request',
   'salary-adjustment-request', 'advance-payment-request', 'end-of-service-settlement', 'written-warning',
   'final-warning-letter', 'verbal-warning-record', 'disciplinary-penalty-decision', 'investigation-summon',
   'employee-investigation-minutes', 'performance-appraisal', 'probation-evaluation', 'monthly-performance-report',
   'development-plan', 'employee-goals-form', 'promotion-decision', 'transfer-decision', 'task-assignment',
   'overtime-registration', 'attendance-sheet', 'lateness-notice', 'violation-notice', 'work-exit-permit',
   'work-abandonment-notice', 'handover-form', 'job-offer-letter', 'hiring-approval', 'job-application-form',
   'vacancy-announcement', 'candidates-shortlist', 'interview-evaluation', 'reference-check-form',
   'job-description-acknowledgment', 'work-rules-acknowledgment', 'confidentiality-acknowledgment',
   'non-compete-declaration', 'internet-fair-use-acknowledgment', 'safety-tools-receipt', 'custody-receipt',
   'custody-inventory-sheet', 'work-commencement-form', 'work-accident-report', 'contract-termination-notice',
   'training-nomination', 'no-conflict-of-interest-declaration', 'data-accuracy-acknowledgment',
   'gift-hospitality-disclosure', 'card-receipt-acknowledgment', 'document-receipt-acknowledgment',
   'documents-return-undertaking', 'document-collection-authorization', 'authorization-letter',
   'internal-delegation-form', 'written-undertaking', 'data-update-form', 'complaint-form', 'project-timesheet',
   'shift-handover-form',
 ],
 'residential-lease': [
   'rent-increase-notice', 'rent-payment-acknowledgment', 'tenant-lease-termination-notice', 'lease-application',
   'lease-renewal-request', 'unit-viewing-report', 'leased-unit-handover-report', 'unit-vacate-handover-report',
   'unit-key-receipt-acknowledgment',
 ],
 'supply-agreement': [
   'purchase-request', 'purchase-order', 'request-for-quotation', 'quotation', 'quotation-comparison',
   'supplier-return-request', 'goods-receipt-note', 'goods-damage-notice', 'tender-confidentiality-acknowledgment',
   'bid-opening-minutes',
 ],
 'accounting-services-contract': [
   'invoice', 'simplified-invoice', 'invoice-credit-note', 'payment-receipt', 'customer-account-statement',
   'expense-tally-form', 'cash-handover-form', 'cash-trust-receipt',
 ],
 'maintenance-contract': [
   'maintenance-request', 'fault-report', 'inspection-report', 'risk-assessment', 'vehicle-receipt-form',
   'vehicle-periodic-maintenance', 'fuel-consumption-form', 'trip-report',
 ],
 'services-agreement': [
   'meeting-minutes', 'committee-meeting-minutes', 'customer-visit-report', 'hall-booking-form',
   'event-preparation-request', 'service-subscription-request', 'subscription-cancellation-request',
   'student-registration-form', 'student-transfer-request', 'student-absence-report', 'medical-procedure-consent',
   'patient-file', 'prescription-dispensing-form', 'pharmacy-inventory-sheet', 'weekly-inventory-count',
   'pet-custody-acknowledgment', 'parent-behavior-acknowledgment',
 ],
}

def title_of(slug):
    p = slug + '.html'
    if not os.path.exists(p):
        return None
    s = open(p, encoding='utf-8').read()
    h = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', h.group(1))).strip() if h else slug

# ---------- 1) contract pages: a "نماذج مرتبطة" block with 3-6 same-topic models ----------
contract_owner = {}
for topic, slugs in CLUSTERS.items():
    for sl in slugs:
        contract_owner.setdefault(sl, topic)

related_added = 0
report = []
for sl, topic in sorted(contract_owner.items()):
    p = sl + '.html'
    if not os.path.exists(p):
        report.append(('MISSING', sl))
        continue
    s = open(p, encoding='utf-8').read()
    if 'class="related"' in s:
        report.append(('already', sl))
        continue
    pool = [x for x in CLUSTERS[topic] if x != sl and os.path.exists(x + '.html')]
    if len(pool) < 3:
        report.append(('too-few', sl))
        continue
    pool = pool[:5]
    items = ''.join('<li><a href="/%s.html">%s</a></li>' % (x, title_of(x)) for x in pool)
    blk = ('<section class="related"><h2>نماذج مرتبطة</h2><ul class="clauses">%s</ul></section>\n' % items)
    if '</main>' in s:
        i = s.rfind('</main>')
        s = s[:i] + blk + s[i:]
    else:
        i = s.rfind('<footer')
        s = s[:i] + blk + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    related_added += 1

# ---------- 2) form pages: a link to the full contract they operate under ----------
form_added = 0
for contract, forms in FORM_GROUPS.items():
    ctitle = title_of(contract)
    for sl in forms:
        p = sl + '.html'
        if not os.path.exists(p):
            report.append(('MISSING-FORM', sl))
            continue
        s = open(p, encoding='utf-8').read()
        if 'class="linked-contract"' in s:
            continue
        box = ('<p class="linked-contract">هذا النموذج يُستخدم مع <a href="/%s.html">%s</a>.</p>\n'
               % (contract, ctitle))
        if '</main>' in s:
            i = s.rfind('</main>')
            s = s[:i] + box + s[i:]
        else:
            i = s.rfind('<footer')
            s = s[:i] + box + s[i:]
        open(p, 'w', encoding='utf-8').write(s)
        form_added += 1

print('contract pages that got a related block:', related_added)
print('form pages that got a contract link:', form_added)
from collections import Counter
print('skips:', Counter(r[0] for r in report))
for r in report:
    if r[0] != 'already':
        print('  ', r)
