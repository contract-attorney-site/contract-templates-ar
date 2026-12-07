import re, os
GROUPS = {
 'إجازات': ['annual-leave-request','sick-leave-request','unpaid-leave-request','occasion-leave-request','hajj-leave-request','exam-leave-request','leave-extension-request','remote-work-request','return-to-work-declaration'],
 'إنذارات وتحقيق': ['written-warning','final-warning-letter','verbal-warning-record','disciplinary-penalty-decision','investigation-summon','employee-investigation-minutes','lateness-notice','violation-notice'],
 'شهادات ورواتب': ['experience-certificate','salary-certificate','salary-receipt-acknowledgment','salary-deduction-request','salary-adjustment-request','end-of-service-settlement','clearance-certificate','payment-receipt'],
 'توظيف': ['job-offer-letter','hiring-approval','job-application-form','vacancy-announcement','candidates-shortlist','interview-evaluation','reference-check-form','job-description-acknowledgment'],
 'أداء وتطوير': ['performance-appraisal','probation-evaluation','monthly-performance-report','development-plan','employee-goals-form','promotion-decision','transfer-decision','training-nomination'],
 'حضور ومهام': ['attendance-sheet','overtime-registration','work-exit-permit','shift-handover-form','project-timesheet','work-commencement-form','work-abandonment-notice','handover-form','task-assignment'],
 'إقرارات وتعهدات': ['confidentiality-acknowledgment','non-compete-declaration','internet-fair-use-acknowledgment','safety-tools-receipt','custody-receipt','custody-inventory-sheet','work-rules-acknowledgment','data-accuracy-acknowledgment','no-conflict-of-interest-declaration','gift-hospitality-disclosure','written-undertaking','documents-return-undertaking','document-receipt-acknowledgment','card-receipt-acknowledgment','authorization-letter','internal-delegation-form','document-collection-authorization','data-update-form'],
 'مشتريات': ['purchase-request','purchase-order','request-for-quotation','quotation','quotation-comparison','supplier-return-request','goods-receipt-note','goods-damage-notice'],
 'مستندات مالية': ['invoice','simplified-invoice','invoice-credit-note','payment-receipt','customer-account-statement','expense-tally-form','cash-handover-form','cash-trust-receipt'],
 'إيجار وعقارات': ['rent-increase-notice','rent-payment-acknowledgment','tenant-lease-termination-notice','lease-application','lease-renewal-request','unit-viewing-report','leased-unit-handover-report','unit-vacate-handover-report','unit-key-receipt-acknowledgment'],
 'صيانة ومركبات': ['maintenance-request','fault-report','inspection-report','risk-assessment','vehicle-receipt-form','vehicle-periodic-maintenance','fuel-consumption-form','trip-report'],
 'اجتماعات ونماذج عامة': ['meeting-minutes','committee-meeting-minutes','customer-visit-report','hall-booking-form','event-preparation-request','service-subscription-request','subscription-cancellation-request','complaint-form','bid-opening-minutes','tender-confidentiality-acknowledgment'],
}
def title_of(sl):
    s = open(sl + '.html', encoding='utf-8').read()
    h = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    return re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', h.group(1))).strip() if h else sl
added = skipped = 0
for topic, slugs in GROUPS.items():
    for sl in slugs:
        p = sl + '.html'
        if not os.path.exists(p):
            print('missing', sl); continue
        s = open(p, encoding='utf-8').read()
        if 'class="related"' in s:
            skipped += 1; continue
        pool = [x for x in slugs if x != sl and os.path.exists(x + '.html')][:5]
        if len(pool) < 3:
            skipped += 1; continue
        items = ''.join('<li><a href="/%s.html">%s</a></li>' % (x, title_of(x)) for x in pool)
        blk = '<section class="related"><h2>نماذج مرتبطة</h2><ul class="clauses">%s</ul></section>\n' % items
        if '</main>' in s:
            i = s.rfind('</main>'); s = s[:i] + blk + s[i:]
        else:
            i = s.rfind('<footer'); s = s[:i] + blk + s[i:]
        open(p, 'w', encoding='utf-8').write(s)
        added += 1
print('added:', added, 'skipped:', skipped)
