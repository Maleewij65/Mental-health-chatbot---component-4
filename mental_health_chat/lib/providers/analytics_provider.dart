import 'package:flutter/material.dart';
import '../services/api_service.dart';
import 'package:intl/intl.dart';

class AnalyticsProvider with ChangeNotifier {
  Map<String, dynamic>? _dashboardData;
  bool _isLoading = false;
  String? _error;
  DateTime? _startDate;
  DateTime? _endDate;
  String _selectedPeriod = 'daily';

  Map<String, dynamic>? get dashboardData => _dashboardData;
  bool get isLoading => _isLoading;
  String? get error => _error;
  DateTime? get startDate => _startDate;
  DateTime? get endDate => _endDate;
  String get selectedPeriod => _selectedPeriod;

  AnalyticsProvider() {
    // Set default date range (last 30 days)
    _endDate = DateTime.now();
    _startDate = DateTime.now().subtract(const Duration(days: 30));
  }

  void setDateRange(DateTime? start, DateTime? end) {
    _startDate = start;
    _endDate = end;
    notifyListeners();
  }

  void setSelectedPeriod(String period) {
    _selectedPeriod = period;
    notifyListeners();
  }

  Future<void> loadDashboard() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final startDateStr = _startDate != null
          ? DateFormat('yyyy-MM-dd').format(_startDate!)
          : null;
      final endDateStr = _endDate != null
          ? DateFormat('yyyy-MM-dd').format(_endDate!)
          : null;

      _dashboardData = await ApiService.getAnalyticsDashboard(
        startDate: startDateStr,
        endDate: endDateStr,
      );

      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _error = e.toString().replaceAll('Exception: ', '');
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> refresh() async {
    await loadDashboard();
  }

  void clearError() {
    _error = null;
    notifyListeners();
  }

  // Helper getters for easy access to dashboard data
  List<dynamic> get moodTimeline {
    return _dashboardData?['mood_timeline'] as List<dynamic>? ?? [];
  }

  List<dynamic> get emotionDistribution {
    return _dashboardData?['emotion_distribution'] as List<dynamic>? ?? [];
  }

  List<dynamic> get dailySummary {
    return _dashboardData?['daily_summary'] as List<dynamic>? ?? [];
  }

  List<dynamic> get weeklySummary {
    return _dashboardData?['weekly_summary'] as List<dynamic>? ?? [];
  }

  List<dynamic> get monthlySummary {
    return _dashboardData?['monthly_summary'] as List<dynamic>? ?? [];
  }

  Map<String, dynamic>? get conversationStats {
    return _dashboardData?['conversation_stats'] as Map<String, dynamic>?;
  }

  List<dynamic> get riskIndicators {
    return _dashboardData?['risk_indicators'] as List<dynamic>? ?? [];
  }

  Map<String, dynamic>? get trendAnalysis {
    return _dashboardData?['trend_analysis'] as Map<String, dynamic>?;
  }
}


