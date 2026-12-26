import 'dart:async';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../models/sms_models.dart';
import 'android_sms_bridge.dart';
import 'nlp_api_service.dart';

/// Main App State Controller managing Smart Inbox, Real/Demo SMS,
/// FastAPI connectivity, blocked senders, and live incoming SMS stream.
class SmsController extends ChangeNotifier {
  final NlpApiService api = NlpApiService();
  final AndroidSmsBridge bridge = AndroidSmsBridge();

  List<SmsMessageItem> messages = [];
  Set<String> blockedSenders = {};
  bool isLoading = true;
  bool isDefaultSmsApp = false;
  bool hasDevicePermission = false;
  bool usingRealDeviceSms = false;
  ThemeMode themeMode = ThemeMode.dark;
  StreamSubscription<RawDeviceSms>? _liveSub;

  static const _prefServerUrl = 'sms_shield_server_url';
  static const _prefBlocked = 'sms_shield_blocked_senders';
  static const _prefThemeDark = 'bayyin_dark_mode';

  Future<void> init() async {
    isLoading = true;
    notifyListeners();

    final prefs = await SharedPreferences.getInstance();
    final savedDark = prefs.getBool(_prefThemeDark) ?? true;
    themeMode = savedDark ? ThemeMode.dark : ThemeMode.light;
    final savedUrl = prefs.getString(_prefServerUrl);
    if (savedUrl != null && savedUrl.isNotEmpty) {
      api.baseUrl = savedUrl;
    }
    blockedSenders = (prefs.getStringList(_prefBlocked) ?? []).toSet();

    await api.checkHealth();
    hasDevicePermission = await bridge.hasSmsPermission();
    isDefaultSmsApp = await bridge.isDefaultSmsApp();

    if (hasDevicePermission) {
      await loadDeviceInbox();
      _listenIncomingSms();
    } else {
      await loadDemoEgyptianInbox();
    }

    isLoading = false;
    notifyListeners();
  }

  void _listenIncomingSms() {
    _liveSub?.cancel();
    _liveSub = bridge.incomingSmsStream().listen((raw) async {
      final analysis = await api.analyzeSms(sender: raw.sender, body: raw.body);
      final item = SmsMessageItem(
        id: raw.id,
        sender: raw.sender,
        body: raw.body,
        timestamp: raw.timestamp,
        analysis: analysis,
        isBlocked: blockedSenders.contains(raw.sender),
      );
      messages.insert(0, item);
      notifyListeners();
    });
  }

  Future<void> toggleTheme() async {
    themeMode =
        themeMode == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool(_prefThemeDark, themeMode == ThemeMode.dark);
  }

  Future<void> updateServerUrl(String url) async {
    api.baseUrl = url.trim();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_prefServerUrl, api.baseUrl);
    await api.checkHealth();
    notifyListeners();
    await rescanInbox();
  }

  Future<bool> enableRealAndroidSms() async {
    final granted = await bridge.requestSmsPermission();
    hasDevicePermission = granted;
    if (granted) {
      await loadDeviceInbox();
      _listenIncomingSms();
    }
    notifyListeners();
    return granted;
  }

  Future<void> requestDefaultSmsRole() async {
    await bridge.requestDefaultSmsApp();
    await Future.delayed(const Duration(seconds: 1));
    isDefaultSmsApp = await bridge.isDefaultSmsApp();
    notifyListeners();
  }

  Future<void> loadDeviceInbox() async {
    isLoading = true;
    notifyListeners();
    final rawList = await bridge.getInboxMessages(limit: 40);
    if (rawList.isEmpty) {
      await loadDemoEgyptianInbox();
      return;
    }
    usingRealDeviceSms = true;
    final analyses = await api.analyzeBatch(
      rawList.map((r) => (sender: r.sender, body: r.body)).toList(),
    );
    messages = List.generate(rawList.length, (i) {
      final r = rawList[i];
      return SmsMessageItem(
        id: r.id,
        sender: r.sender,
        body: r.body,
        timestamp: r.timestamp,
        analysis: analyses[i],
        isBlocked: blockedSenders.contains(r.sender),
      );
    });
    isLoading = false;
    notifyListeners();
  }

  /// Realistic Egyptian SMS Demo Inbox (used before permission or on Web/Emulator)
  Future<void> loadDemoEgyptianInbox() async {
    isLoading = true;
    usingRealDeviceSms = false;
    notifyListeners();

    final now = DateTime.now();
    final rawSamples = [
      (
        id: 'demo_1',
        sender: '01099887766',
        body:
            'مبروق كسب 50000 جنيه من فودفون كاش! اضغط على الراابط bit.ly/eg-win99 وسجل بيانات الكارت فوراً',
        time: now.subtract(const Duration(minutes: 4)),
      ),
      (
        id: 'demo_2',
        sender: 'NBE',
        body:
            'رمز التحقق الخاص بك هو 482910. صالح لمدة 5 دقائق. لا تشاركه مع أي شخص. البنك الأهلي المصري',
        time: now.subtract(const Duration(minutes: 18)),
      ),
      (
        id: 'demo_3',
        sender: '01122334455',
        body:
            'عميل البنك الأهلي العزيز: تم إيقاف بطاقتك البنكية مؤقتاً لعدم تحديث البيانات. حدث فوراً عبر cib-verify-eg.top/login وأدخل CVV',
        time: now.subtract(const Duration(minutes: 42)),
      ),
      (
        id: 'demo_4',
        sender: '01012345678',
        body: 'ألف مبروك يا يوسف على التخرج والنجاح، عقبال الدكتوراه يا صاحبي!',
        time: now.subtract(const Duration(hours: 2)),
      ),
      (
        id: 'demo_5',
        sender: '01234567890',
        body:
            'يا أستاذ معلش حولتلك 1500 جنيه فودافون كاش بالغلط والله فلوس علاج، رجعهملي سريع على 01055443322',
        time: now.subtract(const Duration(hours: 3, minutes: 15)),
      ),
      (
        id: 'demo_6',
        sender: 'CIB',
        body:
            'تم خصم مبلغ 420.00 جنيه من بطاقتك المنتهية بـ 8821 لدى كارفور. الرصيد المتاح 6500 جنيه.',
        time: now.subtract(const Duration(hours: 5)),
      ),
      (
        id: 'demo_7',
        sender: 'EG-POST',
        body:
            'البريد المصري: شحنتك رقم EG88412 معلقة بالجمارك. حدث العنوان وادفع 25 جنيه رسوم عبر eg-post-track.xyz/pay',
        time: now.subtract(const Duration(hours: 7)),
      ),
      (
        id: 'demo_8',
        sender: '01198765432',
        body: 'لو سمحت يا أحمد ابعتلي 150 جنيه فودافون كاش حق العشاء لما تروح',
        time: now.subtract(const Duration(hours: 9)),
      ),
      (
        id: 'demo_9',
        sender: 'InstaPay',
        body: 'Your InstaPay verification code is 739104. Valid for 3 minutes. Never share it.',
        time: now.subtract(const Duration(days: 1)),
      ),
    ];

    final analyses = await api.analyzeBatch(
      rawSamples.map((s) => (sender: s.sender, body: s.body)).toList(),
    );

    messages = List.generate(rawSamples.length, (i) {
      final s = rawSamples[i];
      return SmsMessageItem(
        id: s.id,
        sender: s.sender,
        body: s.body,
        timestamp: s.time,
        analysis: analyses[i],
        isBlocked: blockedSenders.contains(s.sender),
      );
    });

    isLoading = false;
    notifyListeners();
  }

  Future<void> rescanInbox() async {
    if (messages.isEmpty) return;
    isLoading = true;
    notifyListeners();
    final analyses = await api.analyzeBatch(
      messages.map((m) => (sender: m.sender, body: m.body)).toList(),
    );
    messages = List.generate(
      messages.length,
      (i) => messages[i].copyWith(analysis: analyses[i]),
    );
    isLoading = false;
    notifyListeners();
  }

  /// Simulate receiving a brand-new SMS (amazing for live presentation demos!)
  Future<SmsMessageItem> simulateIncomingSms({
    required String sender,
    required String body,
  }) async {
    final analysis = await api.analyzeSms(sender: sender, body: body);
    final item = SmsMessageItem(
      id: 'sim_${DateTime.now().millisecondsSinceEpoch}',
      sender: sender.trim().isEmpty ? '01099112233' : sender.trim(),
      body: body.trim(),
      timestamp: DateTime.now(),
      analysis: analysis,
      isBlocked: blockedSenders.contains(sender.trim()),
    );
    messages.insert(0, item);
    notifyListeners();
    return item;
  }

  Future<void> toggleBlockSender(String sender) async {
    if (blockedSenders.contains(sender)) {
      blockedSenders.remove(sender);
    } else {
      blockedSenders.add(sender);
    }
    final prefs = await SharedPreferences.getInstance();
    await prefs.setStringList(_prefBlocked, blockedSenders.toList());
    messages = messages
        .map((m) => m.sender == sender
            ? m.copyWith(isBlocked: blockedSenders.contains(sender))
            : m)
        .toList();
    notifyListeners();
  }

  Future<bool> reportFeedback(SmsMessageItem item, String label) async {
    final ok = await api.sendFeedback(
      sender: item.sender,
      body: item.body,
      userLabel: label,
    );
    if (label == 'SAFE') {
      messages = messages
          .map((m) => m.id == item.id ? m.copyWith(isUserVerifiedSafe: true) : m)
          .toList();
      notifyListeners();
    }
    return ok;
  }

  int get scamCount =>
      messages.where((m) => !m.isUserVerifiedSafe && m.analysis.status == 'SCAM').length;
  int get suspiciousCount =>
      messages.where((m) => !m.isUserVerifiedSafe && m.analysis.status == 'SUSPICIOUS').length;
  int get otpCount => messages.where((m) => m.analysis.status == 'OTP').length;
  int get safeCount =>
      messages.where((m) => m.isUserVerifiedSafe || m.analysis.status == 'SAFE').length;

  Map<String, int> get scamCategoryBreakdown {
    final map = <String, int>{};
    for (final m in messages) {
      if (!m.isUserVerifiedSafe &&
          (m.analysis.status == 'SCAM' || m.analysis.status == 'SUSPICIOUS')) {
        map[m.analysis.categoryAr] = (map[m.analysis.categoryAr] ?? 0) + 1;
      }
    }
    return map;
  }

  @override
  void dispose() {
    _liveSub?.cancel();
    super.dispose();
  }
}
