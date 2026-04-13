import 'dart:convert';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:http/http.dart' as http;
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class AuthService {
  static final _storage = FlutterSecureStorage();

  static String get baseUrl {
    if (kIsWeb) return 'http://localhost:8000';
    return 'http://10.0.2.2:8000';
  }

  static Future<void> saveToken(String token) async {
    await _storage.write(key: 'access_token', value: token);
  }

  static Future<String?> getToken() async {
    return await _storage.read(key: 'access_token');
  }

  static Future<void> deleteToken() async {
    await _storage.delete(key: 'access_token');
  }

  static Future<Map<String, dynamic>> signIn(String email, String password) async {
    try {
      final resp = await http.post(
        Uri.parse('$baseUrl/auth/login'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'email': email, 'password': password}),
      );

      if (resp.statusCode == 200) {
        final data = jsonDecode(resp.body);
        await saveToken(data['access_token']);
        return data;
      } else {
        throw Exception(jsonDecode(resp.body)['detail'] ?? 'Sign-in failed');
      }
    } catch (e) {
      // Retry using 127.0.0.1 when running on web (fixes some dev environments)
      if (!kIsWeb) rethrow;
      try {
        final alt = 'http://127.0.0.1:8000';
        final resp = await http.post(
          Uri.parse('$alt/auth/login'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'email': email, 'password': password}),
        );
        if (resp.statusCode == 200) {
          final data = jsonDecode(resp.body);
          await saveToken(data['access_token']);
          return data;
        } else {
          throw Exception(jsonDecode(resp.body)['detail'] ?? 'Sign-in failed');
        }
      } catch (e2) {
        throw Exception('Network error: $e');
      }
    }
  }

  static Future<Map<String, dynamic>> signUp(String email, String password, String passwordConfirm, {String? name, required bool consent}) async {
    try {
      final resp = await http.post(
        Uri.parse('$baseUrl/auth/signup'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'email': email,
          'password': password,
          'password_confirm': passwordConfirm,
          'name': name,
          'consent': consent
        }),
      );

      if (resp.statusCode == 200) {
        final data = jsonDecode(resp.body);
        await saveToken(data['access_token']);
        return data;
      } else {
        throw Exception(jsonDecode(resp.body)['detail'] ?? 'Sign-up failed');
      }
    } catch (e) {
      // Retry using 127.0.0.1 when running on web (fixes some dev environments)
      if (!kIsWeb) rethrow;
      try {
        final alt = 'http://127.0.0.1:8000';
        final resp = await http.post(
          Uri.parse('$alt/auth/signup'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'email': email,
            'password': password,
            'password_confirm': passwordConfirm,
            'name': name,
            'consent': consent
          }),
        );

        if (resp.statusCode == 200) {
          final data = jsonDecode(resp.body);
          await saveToken(data['access_token']);
          return data;
        } else {
          throw Exception(jsonDecode(resp.body)['detail'] ?? 'Sign-up failed');
        }
      } catch (e2) {
        throw Exception('Network error: $e');
      }
    }
  }

  static Future<void> forgotPassword(String email) async {
    final resp = await http.post(
      Uri.parse('$baseUrl/auth/forgot-password'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'email': email}),
    );
    if (resp.statusCode != 200) {
      throw Exception('Forgot password request failed');
    }
  }

  static Future<void> logout() async {
    await deleteToken();
  }

  static Future<Map<String, dynamic>> getProfile() async {
    final token = await getToken();
    if (token == null) throw Exception('Not authenticated');
    final resp = await http.get(
      Uri.parse('$baseUrl/auth/profile'),
      headers: {'Authorization': 'Bearer $token'},
    );
    if (resp.statusCode == 200) return jsonDecode(resp.body);
    throw Exception('Failed to load profile');
  }

  static Future<Map<String, dynamic>> updateProfile({String? name, String? email}) async {
    final token = await getToken();
    if (token == null) throw Exception('Not authenticated');
    final resp = await http.put(
      Uri.parse('$baseUrl/auth/profile'),
      headers: {
        'Authorization': 'Bearer $token',
        'Content-Type': 'application/json'
      },
      body: jsonEncode({'name': name, 'email': email}),
    );
    if (resp.statusCode == 200) return jsonDecode(resp.body);
    throw Exception('Failed to update profile');
  }

  static Future<void> changePassword(String oldPassword, String newPassword) async {
    final token = await getToken();
    if (token == null) throw Exception('Not authenticated');
    final resp = await http.post(
      Uri.parse('$baseUrl/auth/change-password'),
      headers: {
        'Authorization': 'Bearer $token',
        'Content-Type': 'application/json'
      },
      body: jsonEncode({'old_password': oldPassword, 'new_password': newPassword}),
    );
    if (resp.statusCode != 200) throw Exception('Failed to change password');
  }
}
