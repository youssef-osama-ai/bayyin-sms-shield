class HighlightedSpan {
  final String text;
  final int start;
  final int end;
  final String type;
  final String severity;

  const HighlightedSpan({
    required this.text,
    required this.start,
    required this.end,
    required this.type,
    required this.severity,
  });

  factory HighlightedSpan.fromJson(Map<String, dynamic> json) {
    return HighlightedSpan(
      text: (json['text'] ?? '').toString(),
      start: (json['start'] as num?)?.toInt() ?? 0,
      end: (json['end'] as num?)?.toInt() ?? 0,
      type: (json['type'] ?? 'danger').toString(),
      severity: (json['severity'] ?? 'high').toString(),
    );
  }
}

class LabsBreakdown {
  final double lab1NerRisk;
  final bool impersonationDetected;
  final String? impersonatedEntity;
  final double lab2RegexRisk;
  final List<String> matchedRules;
  final double lab3TfidfProb;
  final List<String> topNgrams;
  final double lab4Word2VecProb;
  final String semanticCategoryAr;
  final double cosineSimilarity;
  final bool isOfflineMode;

  const LabsBreakdown({
    required this.lab1NerRisk,
    required this.impersonationDetected,
    this.impersonatedEntity,
    required this.lab2RegexRisk,
    required this.matchedRules,
    required this.lab3TfidfProb,
    required this.topNgrams,
    required this.lab4Word2VecProb,
    required this.semanticCategoryAr,
    required this.cosineSimilarity,
    this.isOfflineMode = false,
  });

  factory LabsBreakdown.fromJson(Map<String, dynamic> json) {
    final l1 = (json['lab_1_inspector_ner'] as Map<String, dynamic>?) ?? {};
    final l2 = (json['lab_2_regex_shield'] as Map<String, dynamic>?) ?? {};
    final l3 = (json['lab_3_tfidf_ngrams'] as Map<String, dynamic>?) ?? {};
    final l4 = (json['lab_4_word2vec_sgns'] as Map<String, dynamic>?) ?? {};

    return LabsBreakdown(
      lab1NerRisk: (l1['risk_score'] as num?)?.toDouble() ?? 0.0,
      impersonationDetected: l1['impersonation_detected'] == true,
      impersonatedEntity: l1['impersonated_entity']?.toString(),
      lab2RegexRisk: (l2['risk_score'] as num?)?.toDouble() ?? 0.0,
      matchedRules: (l2['matched_rules'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
      lab3TfidfProb: (l3['scam_probability'] as num?)?.toDouble() ?? 0.0,
      topNgrams: (l3['top_suspicious_ngrams'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
      lab4Word2VecProb: (l4['scam_probability'] as num?)?.toDouble() ?? 0.0,
      semanticCategoryAr: (l4['semantic_category_ar'] ?? '').toString(),
      cosineSimilarity: (l4['cosine_similarity'] as num?)?.toDouble() ?? 0.0,
      isOfflineMode: false,
    );
  }
}

class ScamAnalysis {
  final String status; // SAFE | OTP | SUSPICIOUS | SCAM
  final String uiBadgeColor;
  final int riskScore;
  final bool isScam;
  final bool disableLinks;
  final String categoryKey;
  final String categoryAr;
  final String recommendationAr;
  final List<String> reasonsAr;
  final List<HighlightedSpan> highlightedSpans;
  final List<String> urls;
  final List<String> suspiciousUrls;
  final List<String> phones;
  final List<String> amounts;
  final String? otpCode;
  final double? latencyMs;
  final LabsBreakdown labs;

  const ScamAnalysis({
    required this.status,
    required this.uiBadgeColor,
    required this.riskScore,
    required this.isScam,
    required this.disableLinks,
    required this.categoryKey,
    required this.categoryAr,
    required this.recommendationAr,
    required this.reasonsAr,
    required this.highlightedSpans,
    required this.urls,
    required this.suspiciousUrls,
    required this.phones,
    required this.amounts,
    this.otpCode,
    this.latencyMs,
    required this.labs,
  });

  factory ScamAnalysis.fromJson(Map<String, dynamic> json) {
    final extracted = (json['extracted'] as Map<String, dynamic>?) ?? {};
    return ScamAnalysis(
      status: (json['status'] ?? 'SAFE').toString(),
      uiBadgeColor: (json['ui_badge_color'] ?? 'GREEN').toString(),
      riskScore: (json['risk_score'] as num?)?.toInt() ?? 0,
      isScam: json['is_scam'] == true,
      disableLinks: json['disable_links'] == true,
      categoryKey: (json['category_key'] ?? 'safe_message').toString(),
      categoryAr: (json['category_ar'] ?? 'رسالة آمنة').toString(),
      recommendationAr: (json['recommendation_ar'] ?? '').toString(),
      reasonsAr: (json['reasons_ar'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
      highlightedSpans: (json['highlighted_spans'] as List<dynamic>? ?? [])
          .map((e) => HighlightedSpan.fromJson(e as Map<String, dynamic>))
          .toList(),
      urls: (extracted['urls'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
      suspiciousUrls: (extracted['suspicious_urls'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
      phones: (extracted['phones'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
      amounts: (extracted['amounts'] as List<dynamic>? ?? [])
          .map((e) => e.toString())
          .toList(),
      otpCode: extracted['otp_code']?.toString(),
      latencyMs: (json['latency_ms'] as num?)?.toDouble(),
      labs: LabsBreakdown.fromJson(
        (json['labs_breakdown'] as Map<String, dynamic>?) ?? {},
      ),
    );
  }
}

class SmsMessageItem {
  final String id;
  final String sender;
  final String body;
  final DateTime timestamp;
  final ScamAnalysis analysis;
  final bool isBlocked;
  final bool isUserVerifiedSafe;

  const SmsMessageItem({
    required this.id,
    required this.sender,
    required this.body,
    required this.timestamp,
    required this.analysis,
    this.isBlocked = false,
    this.isUserVerifiedSafe = false,
  });

  SmsMessageItem copyWith({
    ScamAnalysis? analysis,
    bool? isBlocked,
    bool? isUserVerifiedSafe,
  }) {
    return SmsMessageItem(
      id: id,
      sender: sender,
      body: body,
      timestamp: timestamp,
      analysis: analysis ?? this.analysis,
      isBlocked: isBlocked ?? this.isBlocked,
      isUserVerifiedSafe: isUserVerifiedSafe ?? this.isUserVerifiedSafe,
    );
  }
}
