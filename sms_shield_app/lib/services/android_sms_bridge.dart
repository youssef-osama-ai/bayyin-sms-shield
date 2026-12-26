import 'dart:async';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

class RawDeviceSms {
  final String id;
  final String sender;
  final String body;
  final DateTime timestamp;

  const RawDeviceSms({
    required this.id,
    required this.sender,
    required this.body,
    required this.timestamp,
  });

  factory RawDeviceSms.fromMap(Map<dynamic, dynamic> map) {
    final ts = (map['timestamp'] as num?)?.toInt() ??
        DateTime.now().millisecondsSinceEpoch;
    return RawDeviceSms(
      id: (map['id'] ?? 'sms_$ts').toString(),
      sender: (map['sender'] ?? 'Unknown').toString(),
      body: (map['body'] ?? '').toString(),
      timestamp: DateTime.fromMillisecondsSinceEpoch(ts),
    );
  }
}

/// Bridge to the native Kotlin SMS Default App handler in `MainActivity.kt`.
class AndroidSmsBridge {
  static const _methodChannel = MethodChannel('com.aie241.smsshield/sms');
  static const _eventChannel = EventChannel('com.aie241.smsshield/sms_stream');

  static bool get isAndroidNative =>
      !kIsWeb && defaultTargetPlatform == TargetPlatform.android;

  Future<bool> hasSmsPermission() async {
    if (!isAndroidNative) return false;
    try {
      return await _methodChannel.invokeMethod<bool>('hasSmsPermission') ?? false;
    } catch (_) {
      return false;
    }
  }

  Future<bool> requestSmsPermission() async {
    if (!isAndroidNative) return false;
    try {
      return await _methodChannel.invokeMethod<bool>('requestSmsPermission') ?? false;
    } catch (_) {
      return false;
    }
  }

  Future<bool> isDefaultSmsApp() async {
    if (!isAndroidNative) return false;
    try {
      return await _methodChannel.invokeMethod<bool>('isDefaultSmsApp') ?? false;
    } catch (_) {
      return false;
    }
  }

  Future<void> requestDefaultSmsApp() async {
    if (!isAndroidNative) return;
    try {
      await _methodChannel.invokeMethod('requestDefaultSmsApp');
    } catch (_) {}
  }

  Future<List<RawDeviceSms>> getInboxMessages({int limit = 40}) async {
    if (!isAndroidNative) return [];
    try {
      final list = await _methodChannel.invokeMethod<List<dynamic>>(
        'getInboxMessages',
        {'limit': limit},
      );
      if (list == null) return [];
      return list
          .whereType<Map<dynamic, dynamic>>()
          .map(RawDeviceSms.fromMap)
          .toList();
    } catch (_) {
      return [];
    }
  }

  Future<bool> sendSms({required String address, required String body}) async {
    if (!isAndroidNative) return false;
    try {
      return await _methodChannel.invokeMethod<bool>('sendSms', {
            'address': address,
            'body': body,
          }) ??
          false;
    } catch (_) {
      return false;
    }
  }

  Stream<RawDeviceSms> incomingSmsStream() {
    if (!isAndroidNative) return const Stream.empty();
    return _eventChannel.receiveBroadcastStream().map((event) {
      if (event is Map) return RawDeviceSms.fromMap(event);
      return RawDeviceSms(
        id: 'live_${DateTime.now().millisecondsSinceEpoch}',
        sender: 'Unknown',
        body: event.toString(),
        timestamp: DateTime.now(),
      );
    });
  }
}
