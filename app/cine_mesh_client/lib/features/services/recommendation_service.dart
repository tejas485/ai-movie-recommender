import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

import '../../models/movie_model.dart';

class RecommendationService {
  static const int _port = 8080;
  static const Duration _connectTimeout = Duration(seconds: 10);
  static const Duration _recommendationTimeout = Duration(seconds: 180);

  // Web/desktop: backend runs on the same PC.
  // Android emulator: 10.0.2.2 maps to the host PC.
  // Physical Android/iOS device: set the PC's LAN IP below and ensure
  // the backend is bound to 0.0.0.0 and allowed through the firewall.
  static String get _baseUrl {
    if (kIsWeb) {
      return 'http://127.0.0.1:$_port';
    }

    if (defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:$_port';
    }

    return 'http://127.0.0.1:$_port';
  }

  static String get backendUrl => '$_baseUrl/api/recommendations';
  static String get healthUrl => '$_baseUrl/health';

  Future<bool> checkConnectivity() async {
    try {
      final response = await http
          .get(
            Uri.parse(healthUrl),
            headers: const {'Accept': 'application/json'},
          )
          .timeout(_connectTimeout);

      if (response.statusCode != 200) {
        return false;
      }

      final decoded = jsonDecode(response.body);
      return decoded is Map<String, dynamic> && decoded['ready'] == true;
    } catch (_) {
      return false;
    }
  }

  Future<List<Movie>> fetchRecommendations({
    required List<Map<String, String>> chatHistory,
    required String userQuery,
    required String geminiApiKey,
  }) async {
    final trimmedQuery = userQuery.trim();
    if (trimmedQuery.isEmpty) {
      throw ArgumentError('Movie query cannot be empty.');
    }

    final response = await http
        .post(
          Uri.parse(backendUrl),
          headers: const {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
          },
          body: jsonEncode({
            'history': chatHistory,
            'user_query': trimmedQuery,
            'top_n': 10,
          }),
        )
        .timeout(_recommendationTimeout);

    if (response.statusCode != 200) {
      var detail = response.body;

      try {
        final decoded = jsonDecode(response.body);
        if (decoded is Map<String, dynamic> && decoded['detail'] != null) {
          detail = decoded['detail'].toString();
        }
      } catch (_) {
        // Keep raw response text if the server did not return JSON.
      }

      throw Exception('HTTP ${response.statusCode}: $detail');
    }

    final decoded = jsonDecode(response.body);
    if (decoded is! List) {
      throw const FormatException(
        'Backend response was not a JSON list of movies.',
      );
    }

    return decoded
        .whereType<Map<String, dynamic>>()
        .map((json) => Movie.fromJson(json))
        .toList();
  }
}
