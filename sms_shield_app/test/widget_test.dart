import 'package:flutter_test/flutter_test.dart';
import 'package:sms_shield_app/services/offline_regex_shield.dart';

void main() {
  group('OfflineRegexShield (Lab 2 Local Fallback)', () {
    test('Detects Egyptian typo prize scam with link and card request', () {
      final res = OfflineRegexShield.analyze(
        sender: '01099887766',
        body:
            'مبروق كسب 50000 جنيه من فودفون كاش! اضغط bit.ly/win99 وسجل بيانات الكارت',
      );
      expect(res.status, 'SCAM');
      expect(res.disableLinks, isTrue);
      expect(res.highlightedSpans, isNotEmpty);
      expect(res.riskScore, greaterThanOrEqualTo(75));
    });

    test('Detects bank impersonation from personal Egyptian phone number', () {
      final res = OfflineRegexShield.analyze(
        sender: '01122334455',
        body:
            'عميل البنك الأهلي العزيز تم إيقاف بطاقتك البنكية مؤقتاً حدث بياناتك عبر cib-verify.top/login',
      );
      expect(res.status, 'SCAM');
      expect(res.labs.impersonationDetected, isTrue);
    });

    test('Extracts official OTP code safely', () {
      final res = OfflineRegexShield.analyze(
        sender: 'NBE',
        body: 'رمز التحقق الخاص بك هو 482910 لا تشاركه مع أي شخص',
      );
      expect(res.status, 'OTP');
      expect(res.otpCode, '482910');
      expect(res.disableLinks, isFalse);
    });

    test('Marks normal Egyptian friend congratulation as SAFE', () {
      final res = OfflineRegexShield.analyze(
        sender: '01012345678',
        body: 'ألف مبروك يا يوسف على التخرج والنجاح، عقبال الدكتوراه يا صاحبي!',
      );
      expect(res.status, 'SAFE');
      expect(res.disableLinks, isFalse);
    });
  });
}
