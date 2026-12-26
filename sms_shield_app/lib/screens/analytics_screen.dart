import 'package:flutter/material.dart';

import '../services/sms_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/bayyin_logo.dart';

/// 08. Security Analytics Dashboard — Direct implementation of Stitch Bayyin Screen 08.
class AnalyticsScreen extends StatelessWidget {
  final SmsController controller;

  const AnalyticsScreen({super.key, required this.controller});

  @override
  Widget build(BuildContext context) {
    final totalThreats = controller.scamCount + controller.suspiciousCount;
    final cats = controller.scamCategoryBreakdown;
    final recentThreats = controller.messages
        .where((m) =>
            !m.isUserVerifiedSafe &&
            (m.analysis.status == 'SCAM' || m.analysis.status == 'SUSPICIOUS'))
        .take(4)
        .toList();

    return Scaffold(
      backgroundColor: AppTheme.bg(context),
      body: SafeArea(
        bottom: false,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 14, 20, 110),
          children: [
            // Bayyin Shared Header
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    const BayyinLogo(size: 28, compact: true),
                    const SizedBox(width: 8),
                    Text(
                      'تحليلات الأمان',
                      style: AppTheme.headlineStyle(context, fontSize: 20),
                    ),
                  ],
                ),
                InkWell(
                  onTap: controller.toggleTheme,
                  borderRadius: BorderRadius.circular(999),
                  child: Container(
                    width: 36,
                    height: 36,
                    decoration: BoxDecoration(
                      color: AppTheme.surfaceContainer(context),
                      shape: BoxShape.circle,
                    ),
                    child: Icon(
                      Icons.contrast_rounded,
                      size: 18,
                      color: AppTheme.onSurface(context),
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 18),

            // 1. KPI Grid (Exact Stitch Screen 08)
            Row(
              children: [
                Expanded(
                  child: Container(
                    padding: const EdgeInsets.all(18),
                    decoration: BoxDecoration(
                      color: AppTheme.cardSurface(context),
                      borderRadius: BorderRadius.circular(24),
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black.withValues(
                            alpha: AppTheme.isDark(context) ? 0.28 : 0.04,
                          ),
                          blurRadius: 12,
                          offset: const Offset(0, 3),
                        ),
                      ],
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'تهديدات تم إحباطها',
                          style: TextStyle(
                            fontSize: 12,
                            color: AppTheme.onSurfaceVariant(context),
                          ),
                        ),
                        const SizedBox(height: 6),
                        Directionality(
                          textDirection: TextDirection.ltr,
                          child: Text(
                            '$totalThreats',
                            style: AppTheme.monoStyle(
                              context,
                              fontSize: 30,
                              fontWeight: FontWeight.w700,
                              color: BayyinPalette.accent,
                            ),
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          'من إجمالي ${controller.messages.length} رسالة',
                          style: TextStyle(
                            fontSize: 11.5,
                            color: AppTheme.onSurfaceVariant(context),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Container(
                    padding: const EdgeInsets.all(18),
                    decoration: BoxDecoration(
                      color: AppTheme.cardSurface(context),
                      borderRadius: BorderRadius.circular(24),
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black.withValues(
                            alpha: AppTheme.isDark(context) ? 0.28 : 0.04,
                          ),
                          blurRadius: 12,
                          offset: const Offset(0, 3),
                        ),
                      ],
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'دقة الرصد اللغوي',
                          style: TextStyle(
                            fontSize: 12,
                            color: AppTheme.onSurfaceVariant(context),
                          ),
                        ),
                        const SizedBox(height: 6),
                        Directionality(
                          textDirection: TextDirection.ltr,
                          child: Text(
                            '99.4%',
                            style: AppTheme.monoStyle(
                              context,
                              fontSize: 30,
                              fontWeight: FontWeight.w700,
                              color: AppTheme.isDark(context)
                                  ? BayyinPalette.darkTertiary
                                  : BayyinPalette.safe,
                            ),
                          ),
                        ),
                        const SizedBox(height: 4),
                        Row(
                          children: [
                            Text(
                              'محرك ',
                              style: TextStyle(
                                fontSize: 11.5,
                                color: AppTheme.onSurfaceVariant(context),
                              ),
                            ),
                            Directionality(
                              textDirection: TextDirection.ltr,
                              child: Text(
                                '83K AR-NLP',
                                style: AppTheme.monoStyle(
                                  context,
                                  fontSize: 11,
                                  color: AppTheme.onSurfaceVariant(context),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),

            const SizedBox(height: 16),

            // 2. Threat Categories Breakdown (Exact Stitch Screen 08)
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: AppTheme.surfaceLow(context),
                borderRadius: BorderRadius.circular(24),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        'تصنيف التهديدات المرصودة',
                        style: AppTheme.headlineStyle(context, fontSize: 15),
                      ),
                      Directionality(
                        textDirection: TextDirection.ltr,
                        child: Text(
                          '$totalThreats TOTAL',
                          style: AppTheme.monoStyle(
                            context,
                            fontSize: 11.5,
                            color: AppTheme.onSurfaceVariant(context),
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  if (cats.isEmpty)
                    Text(
                      'لا توجد تهديدات مرصودة حالياً.',
                      style: TextStyle(
                        fontSize: 13,
                        color: AppTheme.onSurfaceVariant(context),
                      ),
                    )
                  else
                    ...cats.entries.toList().asMap().entries.map((entry) {
                      final idx = entry.key;
                      final kv = entry.value;
                      final pct = totalThreats == 0
                          ? 0
                          : ((kv.value / totalThreats) * 100).round();
                      final barColor = idx == 0
                          ? BayyinPalette.accent
                          : (idx == 1
                              ? BayyinPalette.caution
                              : AppTheme.primary(context));

                      return Padding(
                        padding: const EdgeInsets.only(bottom: 14),
                        child: Column(
                          children: [
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Expanded(
                                  child: Text(
                                    kv.key,
                                    style: const TextStyle(fontSize: 13.5),
                                  ),
                                ),
                                Directionality(
                                  textDirection: TextDirection.ltr,
                                  child: Text(
                                    '${kv.value} ($pct%)',
                                    style: AppTheme.monoStyle(
                                      context,
                                      fontSize: 12,
                                      color: barColor,
                                    ),
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 6),
                            ClipRRect(
                              borderRadius: BorderRadius.circular(999),
                              child: LinearProgressIndicator(
                                value: (pct / 100.0).clamp(0.05, 1.0),
                                minHeight: 7,
                                backgroundColor: AppTheme.surfaceHigh(context),
                                valueColor: AlwaysStoppedAnimation(barColor),
                              ),
                            ),
                          ],
                        ),
                      );
                    }),
                ],
              ),
            ),

            const SizedBox(height: 18),

            // 3. Recent Shielded Activity
            Text(
              'أحدث عمليات الحماية',
              style: AppTheme.headlineStyle(context, fontSize: 15),
            ),
            const SizedBox(height: 10),
            ...recentThreats.map(
              (m) => Container(
                margin: const EdgeInsets.only(bottom: 10),
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: AppTheme.surfaceLow(context),
                  borderRadius: BorderRadius.circular(18),
                ),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'عزل رسالة ${m.sender}',
                            style: AppTheme.headlineStyle(
                              context,
                              fontSize: 14,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            '${m.analysis.categoryAr} • خطورة ${m.analysis.riskScore}%',
                            style: TextStyle(
                              fontSize: 12,
                              color: AppTheme.onSurfaceVariant(context),
                            ),
                          ),
                        ],
                      ),
                    ),
                    Directionality(
                      textDirection: TextDirection.ltr,
                      child: Text(
                        '${m.timestamp.hour.toString().padLeft(2, '0')}:${m.timestamp.minute.toString().padLeft(2, '0')}',
                        style: AppTheme.monoStyle(
                          context,
                          fontSize: 12,
                          color: AppTheme.onSurfaceVariant(context),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
