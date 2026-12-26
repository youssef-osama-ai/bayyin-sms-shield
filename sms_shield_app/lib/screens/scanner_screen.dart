import 'package:flutter/material.dart';

import '../models/sms_models.dart';
import '../services/sms_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/bayyin_logo.dart';
import '../widgets/highlighted_sms_text.dart';
import '../widgets/lab_breakdown_card.dart';
import '../widgets/status_badge.dart';

/// 07. Instant Message Scanner — Direct implementation of Stitch Bayyin Screen 07.
class ScannerScreen extends StatefulWidget {
  final SmsController controller;

  const ScannerScreen({super.key, required this.controller});

  @override
  State<ScannerScreen> createState() => _ScannerScreenState();
}

class _ScannerScreenState extends State<ScannerScreen> {
  final _senderCtrl = TextEditingController(text: '01099887766');
  final _bodyCtrl = TextEditingController(
    text:
        'تم إيقاف حسابك في محفظة فودافون مؤقتاً، اضغط على bit.ly/vf-cash-eg لتأكيد الهوية.',
  );
  ScamAnalysis? _result;
  bool _scanning = false;

  static const _samples = [
    (
      label: 'رسالة بنكية',
      sender: '01122334455',
      body:
          'عميل البنك الأهلي العزيز: تم إيقاف بطاقتك البنكية مؤقتاً. حدث بياناتك فوراً عبر cib-verify-eg.top/login وأدخل CVV',
    ),
    (
      label: 'وظيفة وهمية',
      sender: '01099887766',
      body:
          'فرصة عمل من المنزل براتب 3500 جنيه يومياً! لايكات تيك توك وتواصل واتساب على 01055443322 أو bit.ly/job-eg',
    ),
    (
      label: 'جائزة مالية',
      sender: '01099887766',
      body:
          'مبروق كسب 50000 جنيه من فودفون كاش! أرسل كود الـ OTP أو اضغط bit.ly/eg-win99 لاستلام الجائزة.',
    ),
    (
      label: 'رسالة آمنة',
      sender: '01012345678',
      body: 'ألف مبروك يا يوسف على التخرج والنجاح، عقبال الدكتوراه يا صاحبي!',
    ),
  ];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) => _scanNow());
  }

  Future<void> _scanNow() async {
    final text = _bodyCtrl.text.trim();
    if (text.isEmpty) return;
    setState(() => _scanning = true);
    final res = await widget.controller.api.analyzeSms(
      sender: _senderCtrl.text.trim(),
      body: text,
    );
    if (!mounted) return;
    setState(() {
      _result = res;
      _scanning = false;
    });
  }

  @override
  void dispose() {
    _senderCtrl.dispose();
    _bodyCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final res = _result;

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
                      'الفحص الفوري',
                      style: AppTheme.headlineStyle(context, fontSize: 20),
                    ),
                  ],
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
            const SizedBox(height: 12),

            Text(
              'الصق نص أي رسالة مشبوهة أو رابطاً وصل إليك عبر واتساب أو SMS لتحليله فوراً.',
              style: TextStyle(
                fontSize: 13.5,
                height: 1.55,
                color: AppTheme.onSurfaceVariant(context),
              ),
            ),
            const SizedBox(height: 16),

            // Sender Input
            Text(
              'رقم المرسل أو المعرف (اختياري)',
              style: TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w600,
                color: AppTheme.onSurface(context),
              ),
            ),
            const SizedBox(height: 6),
            TextField(
              controller: _senderCtrl,
              textDirection: TextDirection.ltr,
              decoration: InputDecoration(
                hintText: 'مثال: +201001234567 أو CIB',
                filled: true,
                fillColor: AppTheme.cardSurface(context),
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 12,
                ),
              ),
            ),
            const SizedBox(height: 14),

            // Message Paste Area
            Text(
              'نص الرسالة أو الرابط',
              style: TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.w600,
                color: AppTheme.onSurface(context),
              ),
            ),
            const SizedBox(height: 6),
            TextField(
              controller: _bodyCtrl,
              maxLines: 4,
              decoration: InputDecoration(
                hintText: 'الصق الرسالة هنا...',
                filled: true,
                fillColor: AppTheme.cardSurface(context),
              ),
            ),
            const SizedBox(height: 12),

            // Quick Sample Chips (Exact Stitch Screen 07!)
            SizedBox(
              height: 36,
              child: ListView.separated(
                scrollDirection: Axis.horizontal,
                itemCount: _samples.length,
                separatorBuilder: (_, _) => const SizedBox(width: 8),
                itemBuilder: (context, idx) {
                  final s = _samples[idx];
                  return InkWell(
                    onTap: () {
                      _senderCtrl.text = s.sender;
                      _bodyCtrl.text = s.body;
                      _scanNow();
                    },
                    borderRadius: BorderRadius.circular(999),
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 14,
                        vertical: 7,
                      ),
                      decoration: BoxDecoration(
                        color: AppTheme.surfaceContainer(context),
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Text(
                        s.label,
                        style: TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w600,
                          color: AppTheme.onSurfaceVariant(context),
                        ),
                      ),
                    ),
                  );
                },
              ),
            ),
            const SizedBox(height: 16),

            // Primary Obsidian Pill CTA
            SizedBox(
              width: double.infinity,
              child: FilledButton.icon(
                style: FilledButton.styleFrom(
                  backgroundColor: AppTheme.primary(context),
                  foregroundColor: AppTheme.onPrimary(context),
                  padding: const EdgeInsets.symmetric(vertical: 15),
                  shape: const StadiumBorder(),
                ),
                onPressed: _scanning ? null : _scanNow,
                icon: _scanning
                    ? SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          color: AppTheme.onPrimary(context),
                        ),
                      )
                    : const Icon(Icons.document_scanner_outlined, size: 19),
                label: Text(
                  _scanning ? 'جاري الفحص...' : 'فحص الرسالة الآن',
                  style: const TextStyle(
                    fontWeight: FontWeight.w700,
                    fontSize: 14.5,
                  ),
                ),
              ),
            ),

            // Instant Verdict Preview Card (Matches Stitch Screen 07!)
            if (res != null) ...[
              const SizedBox(height: 20),
              AnimatedOpacity(
                opacity: _scanning ? 0.5 : 1.0,
                duration: const Duration(milliseconds: 160),
                child: Container(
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
                          StatusBadge(status: res.status),
                          Directionality(
                            textDirection: TextDirection.ltr,
                            child: Text(
                              '${res.riskScore}%',
                              style: AppTheme.monoStyle(
                                context,
                                fontSize: 22,
                                fontWeight: FontWeight.w700,
                                color: AppTheme.statusColor(context, res.status),
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Text(
                        res.categoryAr,
                        style: AppTheme.headlineStyle(context, fontSize: 15),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        res.recommendationAr,
                        style: TextStyle(
                          fontSize: 13.5,
                          height: 1.55,
                          color: AppTheme.onSurface(context),
                        ),
                      ),
                      const SizedBox(height: 14),
                      Container(
                        width: double.infinity,
                        padding: const EdgeInsets.all(14),
                        decoration: BoxDecoration(
                          color: AppTheme.cardSurface(context),
                          borderRadius: BorderRadius.circular(14),
                        ),
                        child: HighlightedSmsText(
                          body: _bodyCtrl.text,
                          spans: res.highlightedSpans,
                          disableLinks: res.disableLinks,
                          suspiciousUrls: res.suspiciousUrls,
                        ),
                      ),
                      const SizedBox(height: 14),
                      Divider(
                        height: 1,
                        color: AppTheme.outlineVariant(context)
                            .withValues(alpha: 0.4),
                      ),
                      const SizedBox(height: 10),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Row(
                            children: [
                              Text(
                                'زمن التحليل: ',
                                style: TextStyle(
                                  fontSize: 12,
                                  color: AppTheme.onSurfaceVariant(context),
                                ),
                              ),
                              Directionality(
                                textDirection: TextDirection.ltr,
                                child: Text(
                                  '${(res.latencyMs ?? 12).toStringAsFixed(0)}ms',
                                  style: AppTheme.monoStyle(
                                    context,
                                    fontSize: 12,
                                    color: AppTheme.onSurfaceVariant(context),
                                  ),
                                ),
                              ),
                            ],
                          ),
                          Text(
                            res.disableLinks ? 'لا تفتح الرابط' : 'نطاق سليم',
                            style: TextStyle(
                              fontSize: 12.5,
                              fontWeight: FontWeight.w700,
                              color: AppTheme.statusColor(context, res.status),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),
              LabBreakdownCard(labs: res.labs, latencyMs: res.latencyMs),
            ],
          ],
        ),
      ),
    );
  }
}
