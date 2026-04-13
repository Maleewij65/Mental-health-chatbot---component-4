import 'package:flutter/material.dart';

/// Digital Twin model - represents the user's virtual emotional mirror
class DigitalTwinData {
  // Avatar state
  final String currentEmotion;
  final double emotionIntensity;
  
  // Mental state summary
  final String mentalStateSummary;
  
  // Stability score (0-100)
  final int emotionalStabilityScore;
  
  // Risk level
  final RiskLevel riskLevel;
  
  // Mood trends
  final List<MoodDataPoint> dailyMoodTrends;
  final List<MoodDataPoint> stressTrends;
  final List<MoodDataPoint> emotionalFluctuations;
  
  // Personal recommendations
  final List<PersonalRecommendation> personalRecommendations;
  
  // Additional data
  final String lastUpdated;
  final Map<String, dynamic>? additionalMetrics;

  DigitalTwinData({
    required this.currentEmotion,
    required this.emotionIntensity,
    required this.mentalStateSummary,
    required this.emotionalStabilityScore,
    required this.riskLevel,
    required this.dailyMoodTrends,
    required this.stressTrends,
    required this.emotionalFluctuations,
    required this.personalRecommendations,
    required this.lastUpdated,
    this.additionalMetrics,
  });

  factory DigitalTwinData.fromJson(Map<String, dynamic> json) {
    return DigitalTwinData(
      currentEmotion: json['current_emotion'] ?? 'neutral',
      emotionIntensity: (json['emotion_intensity'] ?? 0.5).toDouble(),
      mentalStateSummary: json['mental_state_summary'] ?? '',
      emotionalStabilityScore: json['emotional_stability_score'] ?? 70,
      riskLevel: RiskLevel.fromString(json['risk_level'] ?? 'low'),
      dailyMoodTrends: (json['daily_mood_trends'] as List?)
          ?.map((e) => MoodDataPoint.fromJson(e))
          .toList() ?? [],
      stressTrends: (json['stress_trends'] as List?)
          ?.map((e) => MoodDataPoint.fromJson(e))
          .toList() ?? [],
      emotionalFluctuations: (json['emotional_fluctuations'] as List?)
          ?.map((e) => MoodDataPoint.fromJson(e))
          .toList() ?? [],
      personalRecommendations: (json['personal_recommendations'] as List?)
          ?.map((e) => PersonalRecommendation.fromJson(e))
          .toList() ?? [],
      lastUpdated: json['last_updated'] ?? DateTime.now().toIso8601String(),
      additionalMetrics: json['additional_metrics'],
    );
  }
}

/// Represents a single data point for mood/trend visualization
class MoodDataPoint {
  final String label;
  final double value;
  final String? date;

  MoodDataPoint({
    required this.label,
    required this.value,
    this.date,
  });

  factory MoodDataPoint.fromJson(Map<String, dynamic> json) {
    return MoodDataPoint(
      label: json['label'] ?? '',
      value: (json['value'] ?? 5.0).toDouble(),
      date: json['date'],
    );
  }
}

/// Risk level enumeration
enum RiskLevel {
  low,
  moderate,
  high;

  static RiskLevel fromString(String value) {
    switch (value.toLowerCase()) {
      case 'high':
        return high;
      case 'moderate':
      case 'medium':
        return moderate;
      default:
        return low;
    }
  }

  String get displayName {
    switch (this) {
      case low:
        return 'Low';
      case moderate:
        return 'Moderate';
      case high:
        return 'High';
    }
  }

  Color get colorValue {
    switch (this) {
      case low:
        return const Color(0xFF4CAF50);
      case moderate:
        return const Color(0xFFFF9800);
      case high:
        return const Color(0xFFF44336);
    }
  }
}

/// Personal Recommendation model - represents personalized therapeutic recommendations
class PersonalRecommendation {
  final String category;
  final String title;
  final String description;
  final List<String> steps;
  final String priority;

  PersonalRecommendation({
    required this.category,
    required this.title,
    required this.description,
    required this.steps,
    required this.priority,
  });

  factory PersonalRecommendation.fromJson(Map<String, dynamic> json) {
    return PersonalRecommendation(
      category: json['category'] ?? 'General',
      title: json['title'] ?? '',
      description: json['description'] ?? '',
      steps: List<String>.from(json['steps'] ?? []),
      priority: json['priority'] ?? 'medium',
    );
  }

  /// Get color based on category
  Color get categoryColor {
    switch (category.toLowerCase()) {
      case 'cognitive':
        return Colors.blue.shade600;
      case 'behavioral':
        return Colors.orange.shade600;
      case 'mindfulness':
        return Colors.purple.shade600;
      case 'physiological':
        return Colors.teal.shade600;
      case 'lifestyle':
        return Colors.green.shade600;
      case 'safety':
        return Colors.red.shade600;
      default:
        return Colors.grey.shade600;
    }
  }

  /// Get icon based on category
  IconData get categoryIcon {
    switch (category.toLowerCase()) {
      case 'cognitive':
        return Icons.psychology;
      case 'behavioral':
        return Icons.play_circle_outline;
      case 'mindfulness':
        return Icons.self_improvement;
      case 'physiological':
        return Icons.air;
      case 'lifestyle':
        return Icons.calendar_today;
      case 'safety':
        return Icons.health_and_safety;
      default:
        return Icons.lightbulb_outline;
    }
  }

  /// Get priority value for sorting (lower = higher priority)
  int get priorityValue {
    switch (priority.toLowerCase()) {
      case 'high':
        return 0;
      case 'medium':
        return 1;
      case 'low':
        return 2;
      default:
        return 1;
    }
  }
}
