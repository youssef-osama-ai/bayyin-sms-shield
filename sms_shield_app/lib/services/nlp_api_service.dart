import 'dart:convert';
import 'package:http/http.dart' as http;

import '../models/sms_models.dart';
import 'offline_regex_shield.dart';

/// REST API Client connecting Flutter to the Python FastAPI 4-Lab NLP Server.
/// Automatically falls back to [OfflineRegexShield] (Lab 2) if the server is unreachable!
class NlpApiService {
  String baseUrl;
  bool isServerOnline = false;

  static const String productionEdgeUrl =
      'https://bayyin-nlp-api.quran1.workers.dev';

  NlpApiService({String? initialUrl})
      : baseUrl = initialUrl ?? _defaultBaseUrl();

  static String _defaultBaseUrl() {
    // Connected directly to our live 24/7 global HTTPS Bayyin 4-Lab Edge Server!
    return productionEdgeUrl;
  }

  String get _cleanBase => baseUrl.endsWith('/')
      ? baseUrl.substring(0, baseUrl.length - 1)
      : baseUrl;

  Future<bool> checkHealth() async {
    try {
      final resp = await http
          .get(Uri.parse('$_cleanBase/health'))
          .timeout(const Duration(seconds: 3));
      if (resp.statusCode == 200) {
        final data = jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>;
        isServerOnline = data['models_ready'] == true;
        return isServerOnline;
      }
    } catch (_) {
      isServerOnline = false;
    }
    return false;
  }

  Future<ScamAnalysis> analyzeSms({
    required String sender,
    required String body,
  }) async {
    try {
      final resp = await http
          .post(
            Uri.parse('$_cleanBase/api/v1/analyze'),
            headers: {'Content-Type': 'application/json; charset=utf-8'},
            body: jsonEncode({'sender': sender, 'body': body}),
          )
          .timeout(const Duration(seconds: 4));

      if (resp.statusCode == 200) {
        isServerOnline = true;
        final data = jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>;
        return ScamAnalysis.fromJson(data);
      }
    } catch (_) {
      isServerOnline = false;
    }

    // Automatic Offline Fallback (Lab 2 Local Regex Shield)
    return OfflineRegexShield.analyze(body: body, sender: sender);
  }

  Future<List<ScamAnalysis>> analyzeBatch(
    List<({String sender, String body})> messages,
  ) async {
    if (messages.isEmpty) return [];
    try {
      final resp = await http
          .post(
            Uri.parse('$_cleanBase/api/v1/analyze/batch'),
            headers: {'Content-Type': 'application/json; charset=utf-8'},
            body: jsonEncode({
              'messages': messages
                  .map((m) => {'sender': m.sender, 'body': m.body})
                  .toList(),
            }),
          )
          .timeout(const Duration(seconds: 8));

      if (resp.statusCode == 200) {
        isServerOnline = true;
        final data = jsonDecode(utf8.decode(resp.bodyBytes)) as Map<String, dynamic>;
        final results = (data['results'] as List<dynamic>? ?? []);
        return results
            .map((e) => ScamAnalysis.fromJson(e as Map<String, dynamic>))
            .toList();
      }
    } catch (_) {
      isServerOnline = false;
    }

    // Offline fallback for every message
    return messages
        .map((m) => OfflineRegexShield.analyze(body: m.body, sender: m.sender))
        .toList();
  }

  Future<bool> sendFeedback({
    required String sender,
    required String body,
    required String userLabel, // SCAM | SAFE
    String? notes,
  }) async {
    try {
      final resp = await http
          .post(
            Uri.parse('$_cleanBase/api/v1/feedback'),
            headers: {'Content-Type': 'application/json; charset=utf-8'},
            body: jsonEncode({
              'sender': sender,
              'body': body,
              'user_label': userLabel,
              'notes': notes,
            }),
          )
          .timeout(const Duration(seconds: 4));
      return resp.statusCode == 200;
    } catch (_) {
      return false;
    }
  }
}
