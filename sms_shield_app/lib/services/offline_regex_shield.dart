import '../models/sms_models.dart';

/// [Lab 2 — Regular Expressions Offline Shield]
/// Mirrors the Python `lab2_regex_shield.py` + `lab1_inspector_ner.py` rules
/// directly on-device so the user stays protected even when offline!
class OfflineRegexShield {
  static final RegExp _urlRe = RegExp(
    r'(?:https?://\S+|(?:bit\.ly|tinyurl\.com|cutt\.ly|shorturl\.at|rb\.gy)/\S+|\b[a-zA-Z0-9-]+\.(?:xyz|top|site|club|online|info|click)/\S*)',
    caseSensitive: false,
  );
  static final RegExp _phoneRe = RegExp(r'(?<!\d)(?:\+?20)?0?1[0125]\d{8}(?!\d)');
  static final RegExp _moneyRe = RegExp(
    r'(?:\b\d[\d,\.]*\s*(?:جنيه|جنية|جنييه|الف|ألف|مليون|دولار|EGP|USD|\$)|\b(?:ربع|نص|نصف)\s+مليون\s+جنيه)',
    caseSensitive: false,
  );
  static final RegExp _otpCueRe = RegExp(
    r'(?:رمز\s*(?:التحقق|الامان|الأمان)|كود\s*(?:التفعيل|التحقق|التأكيد)|verification\s*code|\bOTP\b)',
    caseSensitive: false,
  );
  static final RegExp _otpCodeRe = RegExp(r'(?<!\d)\d{4,8}(?!\d)');

  static const _trustedDomains = [
    'google.com',
    'colab.research.google.com',
    'gu.edu.eg',
    'nbe.com.eg',
    'cibeg.com',
    'banquemisr.com',
    'instapay.eg',
    'vodafone.com.eg',
    'youtube.com',
  ];

  static final List<(String, String, double, RegExp)> _rules = [
    (
      'fake_prize_trigger',
      'ادعاء بالفوز بجائزة أو مسابقة مالية',
      0.40,
      RegExp(
        r'(?:مبرو+[كق]\s*(?:كسبت?|فزت|ربحت?)|تهانينا.{0,20}(?:كسبت?|فزت|ربحت?)|تم\s*اختيار\s*رقمك|مسابق[ةه]\s*الحلم|(?:كسبت?|ربحت?)\s*(?:جائز[ةه]|جايز[ةه]|مكاف[اأ]ة|هدي[ةه]|ايفون|آيفون|\d+))',
        caseSensitive: false,
      ),
    ),
    (
      'sensitive_data_request',
      'طلب بيانات بنكية أو شخصية حساسة (رقم الكارت / CVV / OTP / رقم قومي)',
      0.48,
      RegExp(
        r'(?:رقم\s*(?:الكارت|البطاق[ةه]|الحساب)|بيانات\s*(?:الكارت|البطاق[ةه])|cvv|pin\s*المحفظ[ةه]|الرقم\s*السري|الرقم\s*القومي|صور[ةه]\s*البطاق[ةه]|(?:ابعت|ارسل|شارك|قولنا)\s*(?:كود|رمز))',
        caseSensitive: false,
      ),
    ),
    (
      'urgency_threat',
      'أسلوب ضغط واستعجال أو تهديد بإيقاف الحساب/البطاقة',
      0.34,
      RegExp(
        r'(?:تم\s*(?:ايقاف|إيقاف|تعليق|تجميد)\s*(?:بطاقتك|حسابك|محفظتك)|سيتم\s*(?:تجميد|ايقاف|إيقاف|اغلاق|إغلاق|فصل)|تحديث\s*البيانات|حدث\s*بياناتك)',
        caseSensitive: false,
      ),
    ),
    (
      'wallet_mistake_scam',
      'حيلة التحويل بالخطأ على المحفظة الإلكترونية وطلب الإرجاع',
      0.46,
      RegExp(
        r'(?:حولت(?:لك|هم).{0,25}بالغلط|تحويل.{0,25}بالغلط|رجعهم\s*عل[ىي]|ابعتهم(?:لي)?\s*تاني|حولهم(?:لي)?\s*(?:سريع|تاني))',
        caseSensitive: false,
      ),
    ),
    (
      'upfront_fee_scam',
      'طلب دفع رسوم أو تحويل رصيد لاستلام جائزة أو شحنة',
      0.36,
      RegExp(
        r'(?:رسوم\s*(?:اداري[ةه]|إداري[ةه]|تخليص|جمارك|تسجيل)|ابعت\s*رصيد|حول\s*رسوم)',
        caseSensitive: false,
      ),
    ),
    (
      'fake_job_easy_money',
      'وعد بربح سريع أو شغل من البيت بمقابل مبالغ فيه',
      0.35,
      RegExp(
        r'(?:دخل\s*يومي|ربح\s*(?:مضمون|فوري)|ضاعف\s*فلوسك|لايكات\s*عل[ىي]\s*(?:تيك\s*توك|يوتيوب))',
        caseSensitive: false,
      ),
    ),
  ];

  static final RegExp _officialOrgs = RegExp(
    r'(?:البنك\s*الأهلي|البنك\s*الاهلي|بنك\s*مصر|CIB|فودافون\s*كاش|فودفون\s*كاش|إنستاباي|انستاباي|البريد\s*المصري)',
    caseSensitive: false,
  );
  static final RegExp _officialVoice = RegExp(
    r'(?:عميل|عزيزي|تنبيه|إشعار|اشعار|تم\s*(?:إيقاف|ايقاف|تعليق|تجميد|استلام)|شحنتك|بطاقتك|حسابك)',
    caseSensitive: false,
  );

  static ScamAnalysis analyze({required String body, String sender = ''}) {
    final urls = <String>[];
    final suspiciousUrls = <String>[];
    final phones = <String>[];
    final amounts = <String>[];
    final spans = <HighlightedSpan>[];
    final matchedRules = <String>[];
    final reasons = <String>[];

    double risk = 0.0;

    // Lab 2: URL extraction
    for (final m in _urlRe.allMatches(body)) {
      final u = m.group(0)!;
      urls.add(u);
      final isTrusted = _trustedDomains.any((d) => u.toLowerCase().contains(d));
      if (!isTrusted) {
        suspiciousUrls.add(u);
        spans.add(HighlightedSpan(
          text: u,
          start: m.start,
          end: m.end,
          type: 'suspicious_url',
          severity: 'high',
        ));
      }
    }

    // Lab 2: Egyptian Mobile Number extraction
    for (final m in _phoneRe.allMatches(body)) {
      final p = m.group(0)!;
      phones.add(p);
      spans.add(HighlightedSpan(
        text: p,
        start: m.start,
        end: m.end,
        type: 'egyptian_phone',
        severity: 'medium',
      ));
    }

    // Lab 2: Money extraction
    for (final m in _moneyRe.allMatches(body)) {
      amounts.add(m.group(0)!);
    }

    // Lab 2: Scam phrase patterns
    for (final (id, reason, weight, re) in _rules) {
      final matches = re.allMatches(body).toList();
      if (matches.isNotEmpty) {
        matchedRules.add(id);
        reasons.add(reason);
        risk += weight;
        for (final m in matches) {
          spans.add(HighlightedSpan(
            text: m.group(0)!,
            start: m.start,
            end: m.end,
            type: id,
            severity: 'high',
          ));
        }
      }
    }

    if (suspiciousUrls.isNotEmpty) {
      risk += 0.34;
      reasons.add('يحتوي على رابط مشبوه أو مختصر (${suspiciousUrls.first})');
    }
    if (phones.isNotEmpty && (matchedRules.isNotEmpty || amounts.isNotEmpty)) {
      risk += 0.16;
      reasons.add('يطلب التواصل أو التحويل عبر رقم موبايل شخصي (${phones.first})');
    }

    // Lab 1: Impersonation Check (Personal Mobile claiming to be Official Org)
    final senderIsPersonal = _phoneRe.hasMatch(sender.trim());
    final orgMatch = _officialOrgs.firstMatch(body);
    bool impersonation = false;
    String? impersonatedEntity;
    double l1Risk = 0.0;
    if (senderIsPersonal && orgMatch != null && _officialVoice.hasMatch(body)) {
      impersonation = true;
      impersonatedEntity = orgMatch.group(0);
      l1Risk = 65.0;
      risk += 0.45;
      reasons.insert(
        0,
        'انتحال شخصية: المُرسِل رقم شخصي ($sender) ويتحدث بصفة جهة رسمية ($impersonatedEntity)',
      );
    }

    // OTP Detection
    String? otpCode;
    final hasOtpCue = _otpCueRe.hasMatch(body);
    if (hasOtpCue && suspiciousUrls.isEmpty && !matchedRules.contains('sensitive_data_request')) {
      final noPhones = body.replaceAll(_phoneRe, '');
      otpCode = _otpCodeRe.firstMatch(noPhones)?.group(0);
      if (otpCode != null && !impersonation && matchedRules.isEmpty) {
        risk = 0.03;
      }
    }

    final int score = (risk.clamp(0.0, 1.0) * 100).round();

    String status;
    String badgeColor;
    String recommendation;
    bool disableLinks;
    String categoryAr;
    String categoryKey;

    if (score >= 75) {
      status = 'SCAM';
      badgeColor = 'RED';
      recommendation = 'احذر! لا تضغط على أي رابط ولا تشارك أي بيانات. يُنصح بحظر المُرسِل فوراً.';
      disableLinks = true;
      categoryKey = _inferCategoryKey(matchedRules, impersonatedEntity, suspiciousUrls);
      categoryAr = _inferCategoryAr(categoryKey);
    } else if (score >= 40) {
      status = 'SUSPICIOUS';
      badgeColor = 'AMBER';
      recommendation = 'انتبه: الرسالة تحتوي على مؤشرات مشبوهة (وضع الحماية الأوفلاين).';
      disableLinks = true;
      categoryKey = _inferCategoryKey(matchedRules, impersonatedEntity, suspiciousUrls);
      categoryAr = _inferCategoryAr(categoryKey);
    } else if (otpCode != null) {
      status = 'OTP';
      badgeColor = 'BLUE';
      recommendation = 'كود تفعيل آمن ($otpCode) — لا تشاركه مع أي شخص.';
      disableLinks = false;
      categoryKey = 'safe_otp';
      categoryAr = 'كود تفعيل / رمز تحقق (OTP)';
    } else {
      status = 'SAFE';
      badgeColor = 'GREEN';
      recommendation = 'رسالة آمنة لا تحتوي على مؤشرات نصب.';
      disableLinks = false;
      categoryKey = 'safe_message';
      categoryAr = 'رسالة آمنة';
    }

    return ScamAnalysis(
      status: status,
      uiBadgeColor: badgeColor,
      riskScore: score,
      isScam: status == 'SCAM',
      disableLinks: disableLinks,
      categoryKey: categoryKey,
      categoryAr: categoryAr,
      recommendationAr: recommendation,
      reasonsAr: reasons,
      highlightedSpans: (status == 'SCAM' || status == 'SUSPICIOUS') ? spans : [],
      urls: urls,
      suspiciousUrls: suspiciousUrls,
      phones: phones,
      amounts: amounts,
      otpCode: status == 'OTP' ? otpCode : null,
      latencyMs: 1.5,
      labs: LabsBreakdown(
        lab1NerRisk: l1Risk,
        impersonationDetected: impersonation,
        impersonatedEntity: impersonatedEntity,
        lab2RegexRisk: (risk.clamp(0.0, 1.0) * 100),
        matchedRules: matchedRules,
        lab3TfidfProb: 0,
        topNgrams: const [],
        lab4Word2VecProb: 0,
        semanticCategoryAr: categoryAr,
        cosineSimilarity: 0,
        isOfflineMode: true,
      ),
    );
  }

  static String _inferCategoryKey(
    List<String> rules,
    String? org,
    List<String> suspUrls,
  ) {
    if (rules.contains('wallet_mistake_scam')) return 'wallet_fraud';
    if (rules.contains('fake_prize_trigger')) return 'fake_prize';
    if (rules.contains('fake_job_easy_money')) return 'fake_job_investment';
    if (org != null && (org.contains('بنك') || org.contains('CIB'))) {
      return 'bank_impersonation';
    }
    if (suspUrls.isNotEmpty) return 'phishing_delivery';
    return 'fake_prize';
  }

  static String _inferCategoryAr(String key) {
    switch (key) {
      case 'fake_prize':
        return 'جوائز ومسابقات وهمية';
      case 'bank_impersonation':
        return 'انتحال بنكي وتحديث بيانات';
      case 'wallet_fraud':
        return 'احتيال محافظ إلكترونية (فودافون كاش / إنستاباي)';
      case 'phishing_delivery':
        return 'روابط تصيد وشحن / خدمات وهمية';
      case 'fake_job_investment':
        return 'وظائف واستثمار وهمي';
      default:
        return 'احتيال ونصب';
    }
  }
}
