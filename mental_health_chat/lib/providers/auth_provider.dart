import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/api_service.dart';

class AuthProvider with ChangeNotifier {
  bool _isAuthenticated = false;
  bool _isLoading = false;
  String? _error;
  String? _userId;
  String? _userEmail;
  String? _userName;

  bool get isAuthenticated => _isAuthenticated;
  bool get isLoading => _isLoading;
  bool get loading => _isLoading; // Alias for compatibility
  String? get error => _error;
  String? get userId => _userId;
  String? get userEmail => _userEmail;
  String? get userName => _userName;

  AuthProvider() {
    _checkAuthStatus();
  }

  Future<void> _checkAuthStatus() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final token = prefs.getString('auth_token');
      
      if (token != null) {
        _isAuthenticated = true;
        _userId = prefs.getString('user_id');
        _userEmail = prefs.getString('user_email');
        _userName = prefs.getString('user_name');
        
        // Try to get profile to verify token is still valid
        try {
          final profile = await ApiService.getProfile();
          _userName = profile['full_name'];
          _userEmail = profile['email'];
          // Update stored values
          if (_userName != null) {
            await prefs.setString('user_name', _userName!);
          }
          if (_userEmail != null) {
            await prefs.setString('user_email', _userEmail!);
          }
        } catch (e) {
          // Token invalid, logout
          await logout();
        }
      }
      notifyListeners();
    } catch (e) {
      debugPrint('Error checking auth status: $e');
    }
  }

  Future<bool> signIn(String email, String password) async {
    return await login(email, password);
  }

  Future<bool> login(String email, String password) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await ApiService.login(email, password);
      _isAuthenticated = true;
      _userId = response['user_id'];
      _userEmail = response['email'];
      
      // Save user data to SharedPreferences
      final prefs = await SharedPreferences.getInstance();
      if (_userId != null) {
        await prefs.setString('user_id', _userId!);
      }
      if (_userEmail != null) {
        await prefs.setString('user_email', _userEmail!);
      }
      
      // Get profile
      try {
        final profile = await ApiService.getProfile();
        _userName = profile['full_name'];
        if (_userName != null) {
          await prefs.setString('user_name', _userName!);
        }
      } catch (e) {
        // Ignore profile error
      }
      
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = e.toString().replaceAll('Exception: ', '');
      _isLoading = false;
      _isAuthenticated = false;
      notifyListeners();
      return false;
    }
  }

  Future<bool> signUp(String email, String password, String passwordConfirm, {String? name, required bool consent}) async {
    if (password != passwordConfirm) {
      _error = 'Passwords do not match';
      _isLoading = false;
      notifyListeners();
      return false;
    }
    return await register(email, password, fullName: name);
  }

  Future<bool> register(String email, String password, {String? fullName}) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await ApiService.register(email, password, fullName: fullName);
      _isAuthenticated = true;
      _userId = response['user_id'];
      _userEmail = response['email'];
      _userName = fullName;
      
      // Save user data to SharedPreferences
      final prefs = await SharedPreferences.getInstance();
      if (_userId != null) {
        await prefs.setString('user_id', _userId!);
      }
      if (_userEmail != null) {
        await prefs.setString('user_email', _userEmail!);
      }
      if (_userName != null) {
        await prefs.setString('user_name', _userName!);
      }
      
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = e.toString().replaceAll('Exception: ', '');
      _isLoading = false;
      _isAuthenticated = false;
      notifyListeners();
      return false;
    }
  }

  Future<void> logout() async {
    await ApiService.logout();
    _isAuthenticated = false;
    _userId = null;
    _userEmail = null;
    _userName = null;
    _error = null;
    
    // Clear SharedPreferences
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('user_id');
    await prefs.remove('user_email');
    await prefs.remove('user_name');
    
    notifyListeners();
  }

  Future<void> updateProfile({String? fullName}) async {
    try {
      await ApiService.updateProfile(fullName: fullName);
      _userName = fullName;
      notifyListeners();
    } catch (e) {
      _error = e.toString().replaceAll('Exception: ', '');
      notifyListeners();
      rethrow;
    }
  }

  Future<void> changePassword(String currentPassword, String newPassword) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      await ApiService.changePassword(currentPassword, newPassword);
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _error = e.toString().replaceAll('Exception: ', '');
      _isLoading = false;
      notifyListeners();
      throw Exception(_error);
    }
  }

  void clearError() {
    _error = null;
    notifyListeners();
  }
}


