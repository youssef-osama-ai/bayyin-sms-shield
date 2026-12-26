import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../models/sms_models.dart';
import '../services/sms_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/highlighted_sms_text.dart';
import '../widgets/lab_breakdown_card.dart';
import '../widgets/risk_gauge.dart';
import '../widgets/status_badge.dart';

/// 04. Protected Conversation & 05. Scam Detection Result (Stitch Bayyin Design)
class MessageDetailScreen extends StatefulWidget {
  final String messageId;
  final SmsController controller;

  const MessageDetailScreen({
    super.key,
    required this.messageId,
    required this.controller,
  });

  @override
  State<MessageDetailScreen> createState() => _MessageDetailScreenState();
}

class _MessageDetailScreenState extends State<MessageDetailScreen> {
  final _replyCtrl = TextEditingController();
  bool _unlockReplyOnScam = false;

  SmsMessageItem? get _item {
    for (final m in widget.controller.messages) {
      if (m.id == widget.messageId) return m;
    }
    return null;
  }

  String _formatOtpSpaced(String otp) =>
      otp.length == 6 ? '${otp.substring(0, 3)} ${otp.substring(3)}' : otp;

  @override
  void dispose() {
    _replyCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: widget.controller,
      builder: (context, _) {
        final item = _item;
        if (item == null) {
          return Scaffold(
            appBar: AppBar(title: const Text('تفاصيل الرسالة')),
            body: const Center(child: Text('الرسالة غير موجودة')),
          );
        }

        final analysis = item.analysis;
        final effectiveStatus =
            item.isUserVerifiedSafe ? 'SAFE' : analysis.status;
        final isDanger =
            effectiveStatus == 'SCAM' || effectiveStatus == 'SUSPICIOUS';
        final containerBg = AppTheme.statusContainerColor(context, effectiveStatus);
        final containerFg =
            AppTheme.statusOnContainerColor(context, effectiveStatus);

        return Scaffold(
          backgroundColor: AppTheme.bg(context),
          body: SafeArea(
            child: Column(
              children: [
                // Contextual Bayyin Header (Matches Stitch Screen 04)
                Container(
                  padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
                  decoration: BoxDecoration(
                    color: AppTheme.bg(context),
                    border: Border(
                      bottom: BorderSide(
                        color: AppTheme.outlineVariant(context)
                            .withValues(alpha: 0.35),
                      ),
                    ),
                  ),
                  child: Row(
                    children: [
                      InkWell(
                        onTap: () => Navigator.pop(context),
                        borderRadius: BorderRadius.circular(999),
                        child: Container(
                          width: 38,
                          height: 38,
                          decoration: BoxDecoration(
                            color: AppTheme.surfaceContainer(context),
                            shape: BoxShape.circle,
                          ),
                          child: Icon(
                            Icons.arrow_back_rounded,
                            size: 19,
                            color: AppTheme.onSurface(context),
                          ),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Container(
                        width: 40,
                        height: 40,
                        decoration: BoxDecoration(
                          color: containerBg,
                          shape: BoxShape.circle,
                        ),
                        child: Icon(
                          AppTheme.iconForStatus(effectiveStatus),
                          size: 20,
                          color: containerFg,
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                Flexible(
                                  child: Text(
                                    item.sender,
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: AppTheme.headlineStyle(
                                      context,
                                      fontSize: 15,
                                      fontWeight: FontWeight.w600,
                                    ),
                                  ),
                                ),
                                if (effectiveStatus == 'OTP') ...[
                                  const SizedBox(width: 4),
                                  const Icon(
                                    Icons.verified_rounded,
                                    size: 16,
                                    color: BayyinPalette.safe,
                                  ),
                                ],
                              ],
                            ),
                            Text(
                              item.isBlocked
                                  ? 'مرسل محظور'
                                  : analysis.categoryAr,
                              style: TextStyle(
                                fontSize: 11.5,
                                color: AppTheme.onSurfaceVariant(context),
                              ),
                            ),
                          ],
                        ),
                      ),
                      InkWell(
                        onTap: widget.controller.toggleTheme,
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
                ),

                // Body
                Expanded(
                  child: ListView(
                    padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
                    children: [
                      // 1. Calm Surgical Verdict / Trust Card
                      if (isDanger)
                        Container(
                          padding: const EdgeInsets.all(18),
                          decoration: BoxDecoration(
                            color: AppTheme.cardSurface(context),
                            borderRadius: BorderRadius.circular(24),
                            boxShadow: [
                              BoxShadow(
                                color: Colors.black.withValues(
                                  alpha: AppTheme.isDark(context) ? 0.3 : 0.05,
                                ),
                                blurRadius: 16,
                                offset: const Offset(0, 4),
                              ),
                            ],
                          ),
                          child: Row(
                            children: [
                              RiskGauge(
                                riskScore: analysis.riskScore,
                                status: effectiveStatus,
                                size: 92,
                              ),
                              const SizedBox(width: 16),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    StatusBadge(status: effectiveStatus),
                                    const SizedBox(height: 8),
                                    Text(
                                      effectiveStatus == 'SCAM'
                                          ? 'تم رصد محاولة احتيال مالي'
                                          : 'رسالة تحتوي على مؤشرات مشبوهة',
                                      style: AppTheme.headlineStyle(
                                        context,
                                        fontSize: 15,
                                      ),
                                    ),
                                    const SizedBox(height: 4),
                                    Text(
                                      analysis.recommendationAr,
                                      style: TextStyle(
                                        fontSize: 12.5,
                                        height: 1.5,
                                        color: AppTheme.onSurfaceVariant(context),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        )
                      else
                        Container(
                          padding: const EdgeInsets.all(14),
                          decoration: BoxDecoration(
                            color: AppTheme.safeContainer(context)
                                .withValues(alpha: 0.7),
                            borderRadius: BorderRadius.circular(18),
                          ),
                          child: Row(
                            children: [
                              Icon(
                                Icons.verified_user_outlined,
                                color: AppTheme.onSafeContainer(context),
                                size: 20,
                              ),
                              const SizedBox(width: 10),
                              Expanded(
                                child: Text(
                                  'هذه المحادثة محمية. يتحقق بَيِّن من صحة النطاقات والرموز تلقائياً قبل العرض.',
                                  style: TextStyle(
                                    fontSize: 12.5,
                                    color: AppTheme.onSafeContainer(context),
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),

                      const SizedBox(height: 16),

                      // 2. Message Bubble with Highlighted Evidence & Embedded Safe OTP Box
                      Container(
                        padding: const EdgeInsets.all(18),
                        decoration: BoxDecoration(
                          color: AppTheme.cardSurface(context),
                          borderRadius: const BorderRadius.only(
                            topLeft: Radius.circular(24),
                            topRight: Radius.circular(8),
                            bottomLeft: Radius.circular(24),
                            bottomRight: Radius.circular(24),
                          ),
                          boxShadow: [
                            BoxShadow(
                              color: Colors.black.withValues(
                                alpha: AppTheme.isDark(context) ? 0.25 : 0.04,
                              ),
                              blurRadius: 12,
                              offset: const Offset(0, 3),
                            ),
                          ],
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            HighlightedSmsText(
                              body: item.body,
                              spans: item.isUserVerifiedSafe
                                  ? const []
                                  : analysis.highlightedSpans,
                              disableLinks: !item.isUserVerifiedSafe &&
                                  analysis.disableLinks,
                              suspiciousUrls: analysis.suspiciousUrls,
                            ),

                            // Embedded Safe OTP Copy Box (Exact Stitch Screen 04!)
                            if (effectiveStatus == 'OTP' &&
                                analysis.otpCode != null) ...[
                              const SizedBox(height: 16),
                              Container(
                                padding: const EdgeInsets.all(14),
                                decoration: BoxDecoration(
                                  color: AppTheme.surfaceLow(context),
                                  borderRadius: BorderRadius.circular(16),
                                ),
                                child: Row(
                                  mainAxisAlignment:
                                      MainAxisAlignment.spaceBetween,
                                  children: [
                                    Column(
                                      crossAxisAlignment:
                                          CrossAxisAlignment.start,
                                      children: [
                                        Text(
                                          'رمز تحقق آمن',
                                          style: TextStyle(
                                            fontSize: 12,
                                            color: AppTheme.onSurfaceVariant(
                                              context,
                                            ),
                                          ),
                                        ),
                                        const SizedBox(height: 2),
                                        Directionality(
                                          textDirection: TextDirection.ltr,
                                          child: Text(
                                            _formatOtpSpaced(analysis.otpCode!),
                                            style: AppTheme.monoStyle(
                                              context,
                                              fontSize: 22,
                                              fontWeight: FontWeight.w700,
                                            ),
                                          ),
                                        ),
                                      ],
                                    ),
                                    FilledButton.icon(
                                      style: FilledButton.styleFrom(
                                        backgroundColor:
                                            AppTheme.primary(context),
                                        foregroundColor:
                                            AppTheme.onPrimary(context),
                                        shape: const StadiumBorder(),
                                      ),
                                      onPressed: () {
                                        Clipboard.setData(
                                          ClipboardData(
                                            text: analysis.otpCode!,
                                          ),
                                        );
                                        ScaffoldMessenger.of(context)
                                            .showSnackBar(
                                          SnackBar(
                                            backgroundColor:
                                                AppTheme.primary(context),
                                            content: Text(
                                              'تم نسخ الرمز بأمان: ${analysis.otpCode}',
                                              style: TextStyle(
                                                color:
                                                    AppTheme.onPrimary(context),
                                              ),
                                            ),
                                          ),
                                        );
                                      },
                                      icon: const Icon(
                                        Icons.content_copy_rounded,
                                        size: 16,
                                      ),
                                      label: const Text('نسخ الرمز بأمان'),
                                    ),
                                  ],
                                ),
                              ),
                            ],

                            const SizedBox(height: 12),
                            Divider(
                              height: 1,
                              color: AppTheme.outlineVariant(context)
                                  .withValues(alpha: 0.3),
                            ),
                            const SizedBox(height: 10),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Row(
                                  children: [
                                    Icon(
                                      isDanger
                                          ? Icons.gpp_bad_outlined
                                          : Icons.check_circle_outline_rounded,
                                      size: 15,
                                      color: AppTheme.statusColor(
                                        context,
                                        effectiveStatus,
                                      ),
                                    ),
                                    const SizedBox(width: 5),
                                    Text(
                                      isDanger
                                          ? 'الروابط معطّلة للحماية'
                                          : 'خالي من الروابط المشبوهة',
                                      style: TextStyle(
                                        fontSize: 12,
                                        fontWeight: FontWeight.w600,
                                        color: AppTheme.statusColor(
                                          context,
                                          effectiveStatus,
                                        ),
                                      ),
                                    ),
                                  ],
                                ),
                                Directionality(
                                  textDirection: TextDirection.ltr,
                                  child: Text(
                                    '${item.timestamp.hour.toString().padLeft(2, '0')}:${item.timestamp.minute.toString().padLeft(2, '0')}',
                                    style: AppTheme.monoStyle(
                                      context,
                                      fontSize: 11.5,
                                      color: AppTheme.onSurfaceVariant(context),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),

                      const SizedBox(height: 14),

                      // 3. Factual AI Reasons Card
                      if (analysis.reasonsAr.isNotEmpty &&
                          !item.isUserVerifiedSafe) ...[
                        Container(
                          padding: const EdgeInsets.all(18),
                          decoration: BoxDecoration(
                            color: AppTheme.surfaceLow(context),
                            borderRadius: BorderRadius.circular(20),
                          ),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                'أسباب التقييم الأمني',
                                style: AppTheme.headlineStyle(
                                  context,
                                  fontSize: 14.5,
                                ),
                              ),
                              const SizedBox(height: 10),
                              ...analysis.reasonsAr.map(
                                (r) => Padding(
                                  padding: const EdgeInsets.only(bottom: 8),
                                  child: Row(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      Container(
                                        margin: const EdgeInsets.only(top: 7),
                                        width: 6,
                                        height: 6,
                                        decoration: BoxDecoration(
                                          color: AppTheme.statusColor(
                                            context,
                                            effectiveStatus,
                                          ),
                                          shape: BoxShape.circle,
                                        ),
                                      ),
                                      const SizedBox(width: 10),
                                      Expanded(
                                        child: Text(
                                          r,
                                          style: const TextStyle(
                                            fontSize: 13.5,
                                            height: 1.5,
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
                        const SizedBox(height: 14),
                      ],

                      // 4. Expandable 4-Lab Forensic AI Breakdown
                      LabBreakdownCard(
                        labs: analysis.labs,
                        latencyMs: analysis.latencyMs,
                      ),

                      const SizedBox(height: 18),

                      // 5. Bayyin Pill Action Buttons (Destructive Crimson + Secondary Tonal)
                      Row(
                        children: [
                          Expanded(
                            child: FilledButton(
                              style: FilledButton.styleFrom(
                                backgroundColor: item.isBlocked
                                    ? AppTheme.surfaceHigh(context)
                                    : BayyinPalette.danger,
                                foregroundColor: item.isBlocked
                                    ? AppTheme.onSurface(context)
                                    : Colors.white,
                                padding:
                                    const EdgeInsets.symmetric(vertical: 13),
                                shape: const StadiumBorder(),
                              ),
                              onPressed: () async {
                                await widget.controller
                                    .toggleBlockSender(item.sender);
                              },
                              child: Text(
                                item.isBlocked ? 'إلغاء حظر المرسل' : 'حظر المرسل',
                                style: const TextStyle(
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: FilledButton(
                              style: FilledButton.styleFrom(
                                backgroundColor: AppTheme.surfaceHigh(context),
                                foregroundColor: AppTheme.onSurface(context),
                                padding:
                                    const EdgeInsets.symmetric(vertical: 13),
                                shape: const StadiumBorder(),
                              ),
                              onPressed: () async {
                                final label = isDanger ? 'SAFE' : 'SCAM';
                                await widget.controller
                                    .reportFeedback(item, label);
                                if (!context.mounted) return;
                                ScaffoldMessenger.of(context).showSnackBar(
                                  SnackBar(
                                    backgroundColor: AppTheme.primary(context),
                                    content: Text(
                                      label == 'SAFE'
                                          ? 'تم تعليم الرسالة كآمنة'
                                          : 'تم الإبلاغ عن المحاولة لتحسين النموذج',
                                      style: TextStyle(
                                        color: AppTheme.onPrimary(context),
                                      ),
                                    ),
                                  ),
                                );
                              },
                              child: Text(
                                isDanger ? 'رسالة آمنة' : 'إبلاغ عن احتيال',
                                style: const TextStyle(
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),

                // Bottom Footer (Protected Lock on SCAM, or SMS Reply)
                Container(
                  padding: const EdgeInsets.fromLTRB(16, 10, 16, 14),
                  color: AppTheme.surfaceLow(context),
                  child: isDanger && !_unlockReplyOnScam
                      ? Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              'تم إيقاف الرد لحمايتك من التصيّد',
                              style: TextStyle(
                                fontSize: 12.5,
                                color: AppTheme.onSurfaceVariant(context),
                              ),
                            ),
                            TextButton(
                              onPressed: () =>
                                  setState(() => _unlockReplyOnScam = true),
                              child: Text(
                                'فتح الرد',
                                style: TextStyle(
                                  color: AppTheme.onSurface(context),
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                          ],
                        )
                      : Row(
                          children: [
                            Expanded(
                              child: TextField(
                                controller: _replyCtrl,
                                decoration: InputDecoration(
                                  hintText: 'اكتب رسالة SMS...',
                                  filled: true,
                                  fillColor: AppTheme.cardSurface(context),
                                  contentPadding: const EdgeInsets.symmetric(
                                    horizontal: 16,
                                    vertical: 10,
                                  ),
                                  border: OutlineInputBorder(
                                    borderRadius: BorderRadius.circular(999),
                                    borderSide: BorderSide.none,
                                  ),
                                ),
                              ),
                            ),
                            const SizedBox(width: 8),
                            InkWell(
                              onTap: () async {
                                final txt = _replyCtrl.text.trim();
                                if (txt.isEmpty) return;
                                final sent = await widget.controller.bridge
                                    .sendSms(address: item.sender, body: txt);
                                _replyCtrl.clear();
                                if (!context.mounted) return;
                                ScaffoldMessenger.of(context).showSnackBar(
                                  SnackBar(
                                    content: Text(
                                      sent
                                          ? 'تم إرسال الرسالة بنجاح'
                                          : 'وضع المعاينة: يتطلب هاتف أندرويد بصلاحية SEND_SMS',
                                    ),
                                  ),
                                );
                              },
                              borderRadius: BorderRadius.circular(999),
                              child: Container(
                                width: 42,
                                height: 42,
                                decoration: BoxDecoration(
                                  color: AppTheme.primary(context),
                                  shape: BoxShape.circle,
                                ),
                                child: Icon(
                                  Icons.send_rounded,
                                  size: 18,
                                  color: AppTheme.onPrimary(context),
                                ),
                              ),
                            ),
                          ],
                        ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
