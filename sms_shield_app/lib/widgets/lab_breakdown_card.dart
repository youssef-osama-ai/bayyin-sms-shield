import 'package:flutter/material.dart';
import '../models/sms_models.dart';
import '../theme/app_theme.dart';

/// Expandable AI Explanation Card showing all 4 AIE241 Labs (Lab 1–4)
/// styled with Bayyin's tonal surface hierarchy and JetBrains Mono telemetry.
class LabBreakdownCard extends StatelessWidget {
  final LabsBreakdown labs;
  final double? latencyMs;

  const LabBreakdownCard({
    super.key,
    required this.labs,
    this.latencyMs,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: AppTheme.surfaceLow(context),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Theme(
        data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
        child: ExpansionTile(
          tilePadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
          childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
          leading: Container(
            width: 38,
            height: 38,
            decoration: BoxDecoration(
              color: AppTheme.surfaceHigh(context),
              shape: BoxShape.circle,
            ),
            child: Icon(
              Icons.psychology_alt_outlined,
              color: AppTheme.onSurface(context),
              size: 20,
            ),
          ),
          title: Text(
            'التحليل اللغوي الكامل (Labs 1–4)',
            style: AppTheme.headlineStyle(
              context,
              fontSize: 14,
              fontWeight: FontWeight.w700,
            ),
          ),
          subtitle: Text(
            labs.isOfflineMode
                ? 'وضع محلي — يعمل بدرع Lab 1 & Lab 2 على الهاتف'
                : 'سيرفر الذكاء الاصطناعي نشط${latencyMs != null ? ' • ${latencyMs!.toStringAsFixed(0)}ms' : ''}',
            style: TextStyle(
              fontSize: 12,
              color: AppTheme.onSurfaceVariant(context),
            ),
          ),
          children: [
            _LabRow(
              tag: 'LAB 1',
              title: 'التحقق من الكيانات والانتحال (NER)',
              score: labs.lab1NerRisk,
              detail: labs.impersonationDetected
                  ? 'رصد انتحال: ${labs.impersonatedEntity ?? "مؤسسة رسمية"}'
                  : 'لا يوجد تضارب بين هوية المرسل والنص',
            ),
            const SizedBox(height: 10),
            _LabRow(
              tag: 'LAB 2',
              title: 'التعبيرات النمطية وعزل الروابط (Regex)',
              score: labs.lab2RegexRisk,
              detail: labs.matchedRules.isEmpty
                  ? 'لم يتم رصد مؤشرات نمطية مشبوهة'
                  : 'المؤشرات: ${labs.matchedRules.join(" · ")}',
            ),
            const SizedBox(height: 10),
            _LabRow(
              tag: 'LAB 3',
              title: 'المصنف الإحصائي (Word + Char TF-IDF)',
              score: labs.lab3TfidfProb,
              disabled: labs.isOfflineMode,
              detail: labs.isOfflineMode
                  ? 'يتطلب الاتصال بسيرفر FastAPI'
                  : (labs.topNgrams.isEmpty
                      ? 'لا توجد عبارات تصيّد بارزة'
                      : 'العبارات المؤثرة: ${labs.topNgrams.take(4).join(" · ")}'),
            ),
            const SizedBox(height: 10),
            _LabRow(
              tag: 'LAB 4',
              title: 'الفهم الدلالي (Word2Vec SGNS 64-dim)',
              score: labs.lab4Word2VecProb,
              disabled: labs.isOfflineMode,
              detail: labs.isOfflineMode
                  ? 'يتطلب الاتصال بسيرفر FastAPI'
                  : 'الفئة الدلالية: ${labs.semanticCategoryAr} (تشابه ${(labs.cosineSimilarity * 100).toStringAsFixed(0)}%)',
            ),
          ],
        ),
      ),
    );
  }
}

class _LabRow extends StatelessWidget {
  final String tag;
  final String title;
  final double score;
  final String detail;
  final bool disabled;

  const _LabRow({
    required this.tag,
    required this.title,
    required this.score,
    required this.detail,
    this.disabled = false,
  });

  @override
  Widget build(BuildContext context) {
    final pct = score.clamp(0.0, 100.0);
    final barColor = disabled
        ? AppTheme.onSurfaceVariant(context)
        : (pct >= 70
            ? BayyinPalette.accent
            : (pct >= 40 ? BayyinPalette.caution : BayyinPalette.safe));

    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppTheme.cardSurface(context),
        borderRadius: BorderRadius.circular(14),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(
                  color: AppTheme.surfaceContainer(context),
                  borderRadius: BorderRadius.circular(999),
                ),
                child: Directionality(
                  textDirection: TextDirection.ltr,
                  child: Text(
                    tag,
                    style: AppTheme.monoStyle(
                      context,
                      fontSize: 10.5,
                      fontWeight: FontWeight.w600,
                      color: AppTheme.onSurface(context),
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(
                    fontSize: 12.5,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
              Directionality(
                textDirection: TextDirection.ltr,
                child: Text(
                  disabled ? 'LOCAL' : '${pct.toStringAsFixed(0)}%',
                  style: AppTheme.monoStyle(
                    context,
                    fontSize: 12.5,
                    fontWeight: FontWeight.w700,
                    color: barColor,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(999),
            child: LinearProgressIndicator(
              value: disabled ? 0 : (pct / 100.0),
              minHeight: 5,
              backgroundColor: AppTheme.surfaceHigh(context),
              valueColor: AlwaysStoppedAnimation<Color>(barColor),
            ),
          ),
          const SizedBox(height: 6),
          Text(
            detail,
            style: TextStyle(
              fontSize: 11.5,
              color: AppTheme.onSurfaceVariant(context),
            ),
          ),
        ],
      ),
    );
  }
}
