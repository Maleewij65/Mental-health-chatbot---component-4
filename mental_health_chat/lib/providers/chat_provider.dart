import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'dart:convert';
import '../models/message.dart';
import '../models/mood_data.dart';
import '../services/api_service.dart';

class ChatProvider with ChangeNotifier {
  final List<Message> _messages = [];
  bool _isLoading = false;
  String? _error;
  UserStats? _userStats;
  Map<String, dynamic>? _extendedStats;
  String? _extendedStatsError;
  Map<String, dynamic>? _digitalTwinData;

  List<Message> get messages => _messages;
  bool get isLoading => _isLoading;
  String? get error => _error;
  UserStats? get userStats => _userStats;
  Map<String, dynamic>? get extendedStats => _extendedStats;
  String? get extendedStatsError => _extendedStatsError;
  Map<String, dynamic>? get digitalTwinData => _digitalTwinData;

  ChatProvider() {
    // _loadMessages(); // Temporarily commented out for debugging 401 error
    _loadStats();
  }

  Future<void> _loadMessages() async {
    try {
      // Try to load from API (server history)
      try {
        final history = await ApiService.getConversationHistory();
        if (history.isNotEmpty) {
          _messages.clear();
          // Convert API history to Message objects (reverse to show oldest first)
          for (var item in history.reversed) {
            // Add user message
            _messages.add(Message(
              text: item['user_message'],
              isUser: true,
              timestamp: DateTime.parse(item['created_at']),
            ));
            // Add bot response
            _messages.add(Message(
              text: item['bot_response'],
              isUser: false,
              timestamp: DateTime.parse(item['created_at']),
              cbtTechnique: item['cbt_technique'],
              moodScore: item['mood_score'],
            ));
          }
          notifyListeners();
          // Also save to local storage for offline access
          await _saveMessages();
          return; // Use server history if available
        }
      } catch (e) {
        debugPrint('Error loading history from API: $e');
        // Fall through to local storage
      }
      
      // Fallback to local storage
      final prefs = await SharedPreferences.getInstance();
      final messagesJson = prefs.getString('messages');
      if (messagesJson != null) {
        final List<dynamic> decoded = jsonDecode(messagesJson);
        _messages.clear();
        _messages.addAll(decoded.map((m) => Message.fromJson(m)).toList());
        notifyListeners();
      }
    } catch (e) {
      debugPrint('Error loading messages: $e');
    }
  }

  Future<void> _saveMessages() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final messagesJson = jsonEncode(_messages.map((m) => m.toJson()).toList());
      await prefs.setString('messages', messagesJson);
    } catch (e) {
      debugPrint('Error saving messages: $e');
    }
  }

  Future<void> _loadStats() async {
    try {
      final stats = await ApiService.getUserStats();
      _userStats = UserStats.fromJson(stats);
      notifyListeners();
    } catch (e) {
      debugPrint('Error loading stats: $e');
    }
  }

  Future<void> sendMessage(String text) async {
    if (text.trim().isEmpty) return;

    final userMessage = Message(
      text: text,
      isUser: true,
      timestamp: DateTime.now(),
    );
    _messages.add(userMessage);
    notifyListeners();

    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await ApiService.sendMessage(text);

      final botMessage = Message(
        text: response['response'],
        isUser: false,
        timestamp: DateTime.parse(response['timestamp']),
        cbtTechnique: response['cbt_technique'],
        moodScore: response['mood_score'],
      );
      _messages.add(botMessage);

      await _saveMessages();
      await _loadStats();

      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _error = e.toString();
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> refreshStats() async {
    await _loadStats();
  }

  Future<void> clearMessages() async {
    _messages.clear();
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('messages');
    notifyListeners();
  }

  Future<void> loadHistory() async {
    await _loadMessages();
  }

  Future<void> fetchExtendedStats({int days = 30, String period = 'daily'}) async {
    _extendedStatsError = null;
    notifyListeners();
    try {
      _extendedStats = await ApiService.getExtendedStats(days: days, period: period);
      notifyListeners();
    } catch (e) {
      _extendedStatsError = e.toString();
      notifyListeners();
    }
  }

  Future<Map<String, dynamic>> downloadReport({int days = 30}) async {
    try {
      return await ApiService.downloadReport(days: days);
    } catch (e) {
      throw Exception('Failed to download report: $e');
    }
  }

  Future<void> fetchDigitalTwinData({int days = 30}) async {
    try {
      _digitalTwinData = await ApiService.getDigitalTwin(days: days);
      notifyListeners();
    } catch (e) {
      debugPrint('Error loading Digital Twin data: $e');
    }
  }

  /// Get the latest mood score from the most recent bot message
  int? getLatestMoodScore() {
    // Find the most recent bot message with a mood score
    for (int i = _messages.length - 1; i >= 0; i--) {
      if (!_messages[i].isUser && _messages[i].moodScore != null) {
        return _messages[i].moodScore;
      }
    }
    return null;
  }

  /// Get recent bot mood scores in chronological order.
  List<int> getRecentMoodScores({int limit = 8}) {
    final scores = <int>[];

    for (int i = _messages.length - 1; i >= 0; i--) {
      final msg = _messages[i];
      if (!msg.isUser && msg.moodScore != null) {
        scores.add(msg.moodScore!);
        if (scores.length >= limit) {
          break;
        }
      }
    }

    return scores.reversed.toList();
  }
}
