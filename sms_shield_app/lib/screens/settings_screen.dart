import 'package:flutter/material.dart';

import '../services/android_sms_bridge.dart';
import '../services/sms_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/bayyin_logo.dart';

/// 10. Settings & Privacy — Direct implementation of Stitch Bayyin Screen 10.
class SettingsScreen extends StatefulWidget {
  final SmsController controller;

  const SettingsScreen({super.key, required this.controller});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  late final TextEditingController _urlCtrl;
  bool _testing = false;

  @override
  void initState() {
    super.initState();
    _urlCtrl = TextEditingController(text: widget.controller.api.baseUrl);
  }

  @override
  void dispose() {
    _urlCtrl.dispose();
    super.dispose();
  }

  Future<void> _saveAndPing() async {
    setState(() => _testing = true);
    await widget.controller.updateServerUrl(_urlCtrl.text);
    if (!mounted) return;
    setState(() => _testing = false);
    final online = widget.controller.api.isServerOnline;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        backgroundColor: AppTheme.primary(context),
        content: Text(
          online
              ? 'تم الاتصال بسيرفر بَيِّن (4-Lab AI) بنجاح وإعادة فحص الرسائل'
              : 'تعذّر الوصول للسيرفر — يعمل بَيِّن الآن بالدرع المحلي (Lab 2)',
          style: TextStyle(
            color: AppTheme.onPrimary(context),
            fontWeight: FontWeight.w600,
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.controller;
    final isDark = c.themeMode == ThemeMode.dark;

    return Scaffold(
      backgroundColor: AppTheme.bg(context),
      body: SafeArea(
        bottom: false,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 14, 20, 110),
          children: [
            // Shared Header
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    const BayyinLogo(size: 28, compact: true),
                    const SizedBox(width: 8),
                    Text(
                      'الإعدادات والخصوصية',
                      style: AppTheme.headlineStyle(context, fontSize: 20),
                    ),
                  ],
                ),
                Directionality(
                  textDirection: TextDirection.ltr,
                  child: Text(
                    'v2.4',
                    style: AppTheme.monoStyle(
                      context,
                      fontSize: 12,
                      color: AppTheme.onSurfaceVariant(context),
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 18),

            // 1. Appearance Toggle (Warm Alabaster vs Matte Obsidian)
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: AppTheme.surfaceLow(context),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'الوضع الليلي (Matte Obsidian)',
                          style: AppTheme.headlineStyle(
                            context,
                            fontSize: 14.5,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          'التبديل بين الورق المعماري الدافئ والأسود المطفأ',
                          style: TextStyle(
                            fontSize: 12,
                            color: AppTheme.onSurfaceVariant(context),
                          ),
                        ),
                      ],
                    ),
                  ),
                  Switch(
                    value: isDark,
                    activeThumbColor: BayyinPalette.darkOnPrimary,
                    activeTrackColor: BayyinPalette.darkPrimary,
                    onChanged: (_) => c.toggleTheme(),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 14),

            // 2. Android Default SMS Replacement Controls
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
                    'تطبيق الرسائل الافتراضي (Android SMS)',
                    style: AppTheme.headlineStyle(context, fontSize: 14.5),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    AndroidSmsBridge.isAndroidNative
                        ? (c.isDefaultSmsApp
                            ? 'بَيِّن مفعّل الآن كبديل SMS افتراضي على هاتفك.'
                            : 'فعّل صلاحيات القراءة أو عيّن بَيِّن كتطبيق SMS افتراضي لفحص رسائلك لحظياً.')
                        : 'وضع المعاينة نشط. عند التثبيت على هاتف أندرويد يعمل بَيِّن كبديل SMS حقيقي.',
                    style: TextStyle(
                      fontSize: 12.5,
                      height: 1.5,
                      color: AppTheme.onSurfaceVariant(context),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Row(
                    children: [
                      Expanded(
                        child: FilledButton(
                          style: FilledButton.styleFrom(
                            backgroundColor: AppTheme.surfaceHigh(context),
                            foregroundColor: AppTheme.onSurface(context),
                            shape: const StadiumBorder(),
                          ),
                          onPressed: AndroidSmsBridge.isAndroidNative
                              ? c.enableRealAndroidSms
                              : null,
                          child: const Text('قراءة SMS الهاتف'),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: FilledButton(
                          style: FilledButton.styleFrom(
                            backgroundColor: AppTheme.primary(context),
                            foregroundColor: AppTheme.onPrimary(context),
                            shape: const StadiumBorder(),
                          ),
                          onPressed: AndroidSmsBridge.isAndroidNative
                              ? c.requestDefaultSmsRole
                              : null,
                          child: const Text('تعيين كافتراضي'),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),

            const SizedBox(height: 14),

            // 3. FastAPI 4-Lab Server Connection
            Container(
              padding: const EdgeInsets.all(18),
              decoration: BoxDecoration(
                color: AppTheme.surfaceLow(context),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        'خادم التحليل اللغوي (FastAPI)',
                        style: AppTheme.headlineStyle(context, fontSize: 14.5),
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 10,
                          vertical: 4,
                        ),
                        decoration: BoxDecoration(
                          color: c.api.isServerOnline
                              ? AppTheme.safeContainer(context)
                              : BayyinPalette.cautionContainer,
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Text(
                          c.api.isServerOnline ? 'متصل' : 'محلي فقط',
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w700,
                            color: c.api.isServerOnline
                                ? AppTheme.onSafeContainer(context)
                                : BayyinPalette.onCautionContainer,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'التطبيق مربوط تلقائياً بسيرفر بَيِّن السحابي (HTTPS 24/7) ويمكنك تغييره لأي خادم محلي.',
                    style: TextStyle(
                      fontSize: 12,
                      color: AppTheme.onSurfaceVariant(context),
                    ),
                  ),
                  const SizedBox(height: 12),
                  TextField(
                    controller: _urlCtrl,
                    textDirection: TextDirection.ltr,
                    decoration: InputDecoration(
                      labelText: 'Server URL',
                      filled: true,
                      fillColor: AppTheme.cardSurface(context),
                    ),
                  ),
                  const SizedBox(height: 10),
                  Wrap(
                    spacing: 8,
                    runSpacing: 6,
                    children: [
                      ActionChip(
                        label: const Text('سيرفر بَيِّن السحابي (Live)',
                            style: TextStyle(fontSize: 11.5)),
                        onPressed: () => _urlCtrl.text =
                            'https://bayyin-nlp-api.quran1.workers.dev',
                      ),
                      ActionChip(
                        label: const Text('Emulator 10.0.2.2',
                            style: TextStyle(fontSize: 11.5)),
                        onPressed: () =>
                            _urlCtrl.text = 'http://10.0.2.2:8000',
                      ),
                      ActionChip(
                        label: const Text('Localhost 127.0.0.1',
                            style: TextStyle(fontSize: 11.5)),
                        onPressed: () =>
                            _urlCtrl.text = 'http://127.0.0.1:8000',
                      ),
                    ],
                  ),
                  const SizedBox(height: 14),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      style: FilledButton.styleFrom(
                        backgroundColor: AppTheme.primary(context),
                        foregroundColor: AppTheme.onPrimary(context),
                        padding: const EdgeInsets.symmetric(vertical: 13),
                        shape: const StadiumBorder(),
                      ),
                      onPressed: _testing ? null : _saveAndPing,
                      child: Text(
                        _testing ? 'جاري التحقق...' : 'حفظ واختبار الاتصال',
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 14),

            // 4. Privacy & Local Engine Summary
            Container(
              padding: const EdgeInsets.all(18),
              decoration: BoxDecoration(
                color: AppTheme.cardSurface(context),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Row(
                children: [
                  const BayyinLogo(size: 36, compact: false),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'بَيِّن — AIE241 NLP Engine',
                          style: AppTheme.headlineStyle(context, fontSize: 14),
                        ),
                        const SizedBox(height: 3),
                        Text(
                          'مدرّب على 83,158 رسالة عربية ومصرية وإنجليزية (Labs 1–4) ومربوط بسيرفر بَيِّن السحابي.',
                          style: TextStyle(
                            fontSize: 12,
                            height: 1.5,
                            color: AppTheme.onSurfaceVariant(context),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
