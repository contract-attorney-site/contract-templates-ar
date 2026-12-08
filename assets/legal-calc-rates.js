/* =====================================================================
   الأرقام المركزية للحاسبات القانونية — مكان واحد للتحديث
   ---------------------------------------------------------------------
   كل نسبة أو حد أو شريحة تُستخدم في أي حاسبة على الموقع تُكتب هنا فقط،
   ولا تُكتب داخل صفحات الحاسبات. عند تعديل أي رقم: عدّله هنا، وحدّث
   حقل verified الخاص به، وحدّث تاريخ الملف في meta.updated.
   الصفحات تقرأ من هذا الملف وتعرض الأرقام للمستخدم من نفس المصدر.
   ===================================================================== */
window.LEGAL_RATES = {
  meta: {
    updated: "2026-12-09",
    note: "تاريخ آخر تحديث للأرقام. كل رقم بجانبه تاريخ تحققه من مصدره الرسمي."
  },

  /* ---------------- 1) ضريبة التصرفات العقارية ----------------
     قانون الضريبة على الدخل رقم 91 لسنة 2005، المادة 42
     (المستبدلة بالقانون رقم 151 لسنة 2026، والمنشور بالجريدة الرسمية
     العدد 30 مكرر (أ) في 28 يوليو 2026، والعامل من 29 يوليو 2026)،
     والاستدراك المنشور بالجريدة الرسمية العدد 32 مكرر في 8 أغسطس 2026
     الذي صحح رقم المادة من 43 إلى 42. */
  propertyTax: {
    rate: 0.025,                 // 2.5% من إجمالي قيمة التصرف
    rateVerified: "2026-12-09",
    currentFrom: "2026-07-29",   // بداية العمل بنص 2026
    paymentDays: 60,             // مهلة السداد في النص الحالي
    paymentDaysBefore: 30,       // مهلة السداد في النص السابق (التصرفات حتى 28 يوليو 2026)
    paymentDaysVerified: "2026-12-09",
    source: {
      law: "https://eta.gov.eg/sites/default/files/2026-08/law.no_.151.of_.2026.pdf",
      retraction: "https://eta.gov.eg/sites/default/files/2026-08/law.no_.149.150.151.of_.2026.retractation.pdf",
      guidance: "https://portal.eta.gov.eg/sites/default/files/2026-10/dlyl_alasylt_alshayt_-_mnzwmt_altsrfat_alqaryt_alasdar_alawl.pdf"
    }
  },

  /* ---------------- 2) زيادة الإيجار القديم ----------------
     قانون رقم 164 لسنة 2025 بشأن بعض الأحكام المتعلقة بقوانين إيجار
     الأماكن، المنشور بالجريدة الرسمية العدد 31 مكرر في 4 أغسطس 2025،
     والعامل من 5 أغسطس 2025. المواد 4 و5 و6. */
  rent2025: {
    annualIncrease: 0.15,        // المادة 6: زيادة سنوية دورية 15%
    annualIncreaseVerified: "2026-12-09",
    residential: {               // المادة 4
      distinguished: { multiplier: 20, floor: 1000 },
      medium:        { multiplier: 10, floor: 400 },
      economic:      { multiplier: 10, floor: 250 }
    },
    residentialVerified: "2026-12-09",
    nonResidentialMultiplier: 5, // المادة 5: الأشخاص الطبيعية لغير غرض السكنى
    nonResidentialVerified: "2026-12-09",
    transitionalMonthly: 250,    // المادة 4: أجرة مؤقتة حتى تنتهي لجان الحصر
    transitionalVerified: "2026-12-09",
    effectiveFrom: "2025-08-05",
    endYears: { residential: 7, nonResidential: 5 }, // المادة 2
    endYearsVerified: "2026-12-09",
    source: {
      law: "http://www.alamiria.com/Sec/TashTxt?id=WAxK4jFHfTk%3D",
      gazette: "https://projects.sharkia.gov.eg/legislations/file/171"
    }
  },
  /* ---------------- 3) عمولة السمسرة العقارية ----------------
     لا توجد نسبة عمولة مفروضة قانونًا: المادتان 192 و193 من قانون التجارة
     رقم 17 لسنة 1999 (الجريدة الرسمية العدد 19 مكرر، 17 مايو 1999) تتركان
     الأجر للاتفاق ثم العرف ثم تقدير القاضي. الرقم الوحيد الملزم هنا هو سقف
     السداد النقدي في المادة 12 مكرر (ب) من قانون 120 لسنة 1982 المعدل
     بالقانون 21 لسنة 2022 (الجريدة الرسمية العدد 14 مكرر (ج)، 11 أبريل 2022). */
  brokerage: {
    cashCap: 10000,              // جنيه: حظر الدفع النقدي فوق هذا المبلغ
    cashCapVerified: "2026-12-09",
    statutoryRate: null,         // لا توجد نسبة قانونية: يكتبها المستخدم من عقده
    statutoryRateVerified: "2026-12-09",
    source: {
      tradeLaw192: "https://fahmqanon.com/laws/17-1999/192",
      tradeLaw193: "https://fahmqanon.com/laws/17-1999/193",
      tradeLaw194: "https://fahmqanon.com/laws/17-1999/194",
      tradeLaw196: "https://fahmqanon.com/laws/17-1999/196",
      law120Art12Bis: "https://fahmqanon.com/laws/120-1982/12-mkr-%D8%A8"
    }
  }
};
