import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:shared_preferences/shared_preferences.dart';

class ApiService {
  // Automatically detect platform and use correct URL
  static String get baseUrl {
    if (kIsWeb) {
      // For web browser, use localhost
      return 'http://localhost:8000';
    } else {
      // For Android emulator, use 10.0.2.2
      // For iOS simulator, use localhost
      // For physical device, change this to your computer's IP
      return 'http://10.0.2.2:8000'; // Android emulator default
    }
  }

  // Get authentication token from storage
  static Future<String?> getToken() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString('auth_token');
    } catch (e) {
      return null;
    }
  }

  // Save authentication token to storage
  static Future<void> saveToken(String token) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('auth_token', token);
  }

  // Remove authentication token
  static Future<void> removeToken() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('auth_token');
  }

  // Get headers with authentication
  static Future<Map<String, String>> getAuthHeaders() async {
    final headers = {'Content-Type': 'application/json'};
    final token = await getToken();
    if (token != null) {
      headers['Authorization'] = 'Bearer $token';
    }
    return headers;
  }

  // Helper method to send HTTP requests with web retry logic
  static Future<http.Response> _sendRequest(
    String method,
    String path, {
    Map<String, String>? headers,
    Object? body,
    Duration timeout = const Duration(seconds: 15),
  }) async {
    http.Response? response;
    Uri uri = Uri.parse('$baseUrl$path');

    try {
      switch (method) {
        case 'POST':
          response = await http.post(uri, headers: headers, body: body).timeout(timeout);
          break;
        case 'GET':
          response = await http.get(uri, headers: headers).timeout(timeout);
          break;
        case 'PUT':
          response = await http.put(uri, headers: headers, body: body).timeout(timeout);
          break;
        default:
          throw Exception('Unsupported HTTP method: $method');
      }
    } on Exception catch (_) {
      // Catch all exceptions for the first attempt to allow retry
    }

    // If web and request failed at network layer (statusCode == 0 for initial connection errors)
    // or if an exception occurred, retry with 127.0.0.1
    if (kIsWeb && (response == null || response.statusCode == 0)) {
      try {
        uri = Uri.parse('http://127.0.0.1:8000$path');
        switch (method) {
          case 'POST':
            response = await http.post(uri, headers: headers, body: body).timeout(timeout);
            break;
          case 'GET':
            response = await http.get(uri, headers: headers).timeout(timeout);
            break;
          case 'PUT':
            response = await http.put(uri, headers: headers, body: body).timeout(timeout);
            break;
        }
      } catch (_) {
        // Ignore exception on retry attempt, original error will be rethrown if no success
      }
    }

    if (response == null || response.statusCode == 0) {
       throw http.ClientException('Network error: Unable to connect to server. Make sure the backend is running at $baseUrl or http://127.0.0.1:8000 for web.');
    }

    return response;
  }

  // Authentication methods
  static Future<Map<String, dynamic>> login(String email, String password) async {
    final headers = {'Content-Type': 'application/json'};
    final body = jsonEncode({'email': email, 'password': password});
    try {
      final response = await _sendRequest(
        'POST',
        '/auth/login',
        headers: headers,
        body: body,
        timeout: const Duration(seconds: 15),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body) as Map<String, dynamic>;
        await saveToken(data['access_token']);
        return data;
      } else {
        final error = jsonDecode(response.body);
        throw Exception(error['detail'] ?? 'Login failed');
      }
    } catch (e) {
      rethrow;
    }
  }

  static Future<Map<String, dynamic>> register(String email, String password, {String? fullName}) async {
    final headers = {'Content-Type': 'application/json'};
    final body = jsonEncode({
      'email': email,
      'password': password,
      'full_name': fullName,
    });
    try {
      final response = await _sendRequest(
        'POST',
        '/auth/register',
        headers: headers,
        body: body,
        timeout: const Duration(seconds: 15),
      );

      if (response.statusCode == 200 || response.statusCode == 201) {
        final data = jsonDecode(response.body) as Map<String, dynamic>;
        await saveToken(data['access_token']);
        return data;
      } else {
        final error = jsonDecode(response.body);
        throw Exception(error['detail'] ?? 'Registration failed');
      }
    } catch (e) {
      rethrow;
    }
  }

  static Future<void> logout() async {
    try {
      final headers = await getAuthHeaders();
      await http.post(
        Uri.parse('$baseUrl/auth/logout'),
        headers: headers,
      ).timeout(const Duration(seconds: 10));
    } catch (e) {
      // Ignore errors on logout
    } finally {
      await removeToken();
    }
  }

  static Future<Map<String, dynamic>> getProfile() async {
    final headers = await getAuthHeaders();
    try {
      final response = await _sendRequest(
        'GET',
        '/auth/me',
        headers: headers,
        timeout: const Duration(seconds: 10),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to get profile: ${response.statusCode}');
      }
    } catch (e) {
      rethrow;
    }
  }

  static Future<Map<String, dynamic>> updateProfile({String? fullName}) async {
    final headers = await getAuthHeaders();
    try {
      final response = await _sendRequest(
        'PUT',
        '/auth/me',
        headers: headers,
        body: jsonEncode({'full_name': fullName}),
        timeout: const Duration(seconds: 10),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to update profile: ${response.statusCode}');
      }
    } catch (e) {
      rethrow;
    }
  }

  static Future<void> changePassword(String currentPassword, String newPassword) async {
    final headers = await getAuthHeaders();
    final response = await http.post(
      Uri.parse('$baseUrl/auth/change-password'),
      headers: headers,
      body: jsonEncode({
        'current_password': currentPassword,
        'new_password': newPassword,
      }),
    ).timeout(const Duration(seconds: 15));

    if (response.statusCode != 200) {
      final error = jsonDecode(response.body);
      throw Exception(error['detail'] ?? 'Failed to change password');
    }
  }
  
  static Future<Map<String, dynamic>> sendMessage(String message) async {
    final headers = await getAuthHeaders();
    final Map<String, dynamic> body = {'message': message};

    try {
      final response = await _sendRequest(
        'POST',
        '/chat',
        headers: headers,
        body: jsonEncode(body),
        timeout: const Duration(seconds: 30),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to send message: ${response.statusCode} - ${response.body}');
      }
    } on http.ClientException catch (e) {
      throw Exception('Network error: ${e.message}. Make sure the backend is running.');
    } catch (e) {
      rethrow;
    }
  }

  static Future<Map<String, dynamic>> getUserStats() async {
    final headers = await getAuthHeaders();
    final token = await getToken();
    if (token == null) throw Exception('Not authenticated');

    try {
      final profile = await getProfile();
      final userId = profile['id'] as String;

      final response = await _sendRequest(
        'GET',
        '/stats/$userId',
        headers: headers,
        timeout: const Duration(seconds: 10),
      );
      
      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to get stats: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Failed to get user stats: $e');
    }
  }

  static Future<List<dynamic>> getConversationHistory() async {
    print("DEBUG (Frontend ApiService): getConversationHistory called."); // Added debug
    try {
      final headers = await getAuthHeaders();
      print("DEBUG (Frontend ApiService): Headers for getConversationHistory: $headers"); // Added debug
      final token = await getToken();
      if (token == null) {
        print("DEBUG (Frontend ApiService): No token found for getConversationHistory."); // Added debug
        throw Exception('Not authenticated');
      }

      // Get user_id from profile
      final profile = await getProfile();
      final userId = profile['id'] as String;
      print("DEBUG (Frontend ApiService): User ID for history: $userId"); // Added debug

      final response = await http.get(
        Uri.parse('$baseUrl/history/$userId'),
        headers: headers,
      ).timeout(
        const Duration(seconds: 10),
        onTimeout: () {
          print("DEBUG (Frontend ApiService): getConversationHistory request timed out."); // Added debug
          throw Exception('Request timeout: Server did not respond in time');
        },
      );
      print("DEBUG (Frontend ApiService): getConversationHistory response status: ${response.statusCode}, body: ${response.body}"); // Added debug

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body) as Map<String, dynamic>;
        return data['conversations'] as List<dynamic>;
      } else {
        throw Exception('Failed to get history: ${response.statusCode}');
      }
    } on http.ClientException catch (e) {
      print("DEBUG (Frontend ApiService): Network error in getConversationHistory: ${e.message}"); // Added debug
      throw Exception('Network error: Unable to connect to server. Make sure the backend is running at $baseUrl');
    } catch (e) {
      print("DEBUG (Frontend ApiService): Error in getConversationHistory: $e"); // Added debug
      throw Exception('Error: $e');
    }
  }

  static Future<Map<String, dynamic>> getExtendedStats({int days = 30, String period = 'daily'}) async {
    try {
      final headers = await getAuthHeaders();
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      // Get user_id from profile
      final profile = await getProfile();
      final userId = profile['id'] as String;

      final response = await http.get(
        Uri.parse('$baseUrl/stats/extended/$userId?days=$days&period=$period'),
        headers: headers,
      ).timeout(
        const Duration(seconds: 10),
        onTimeout: () => throw Exception('Request timeout'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        final body = response.body;
        throw Exception('Failed to get extended stats: ${response.statusCode} - $body');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }

  static Future<Map<String, dynamic>> downloadReport({int days = 30}) async {
    try {
      final headers = await getAuthHeaders();
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      // Get user_id from profile
      final profile = await getProfile();
      final userId = profile['id'] as String;

      final response = await http.get(
        Uri.parse('$baseUrl/report/$userId?days=$days'),
        headers: headers,
      ).timeout(
        const Duration(seconds: 10),
        onTimeout: () => throw Exception('Request timeout'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to download report: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }

  // Digital Twin API methods
  static Future<Map<String, dynamic>> getDigitalTwin({int days = 30}) async {
    try {
      final headers = await getAuthHeaders();
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      final profile = await getProfile();
      final userId = profile['id'] as String;

      final response = await http.get(
        Uri.parse('$baseUrl/digital-twin/?days=$days'),
        headers: headers,
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to get Digital Twin data: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }

  static Future<Map<String, dynamic>> getEmotionalAvatar() async {
    try {
      final headers = await getAuthHeaders();
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      final response = await http.get(
        Uri.parse('$baseUrl/digital-twin/avatar'),
        headers: headers,
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to get avatar: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }

  static Future<Map<String, dynamic>> getPatternInsights({int days = 30}) async {
    try {
      final headers = await getAuthHeaders();
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      final response = await http.get(
        Uri.parse('$baseUrl/digital-twin/insights?days=$days'),
        headers: headers,
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to get insights: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }

  static Future<Map<String, dynamic>> getEmotionalStability({int days = 7}) async {
    try {
      final headers = await getAuthHeaders();
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      final response = await http.get(
        Uri.parse('$baseUrl/digital-twin/stability?days=$days'),
        headers: headers,
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to get stability: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }

  static Future<Map<String, dynamic>> getReflectionPrompts() async {
    try {
      final headers = await getAuthHeaders();
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      final response = await http.get(
        Uri.parse('$baseUrl/digital-twin/prompts'),
        headers: headers,
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        return jsonDecode(response.body) as Map<String, dynamic>;
      } else {
        throw Exception('Failed to get prompts: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error: $e');
    }
  }
}
