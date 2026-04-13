class MoodData {
  final DateTime date;
  final int moodScore;
  final String intent;

  MoodData({
    required this.date,
    required this.moodScore,
    required this.intent,
  });

  factory MoodData.fromJson(Map<String, dynamic> json) {
    return MoodData(
      date: DateTime.parse(json['date']),
      moodScore: json['mood_score'],
      intent: json['intent'] ?? 'general',
    );
  }
}

class UserStats {
  final int totalConversations;
  final double averageMood;
  final String mostCommonEmotion;
  final List<MoodData> moodTrend;

  UserStats({
    required this.totalConversations,
    required this.averageMood,
    required this.mostCommonEmotion,
    required this.moodTrend,
  });

  factory UserStats.fromJson(Map<String, dynamic> json) {
    return UserStats(
      totalConversations: json['total_conversations'] ?? 0,
      averageMood: (json['average_mood'] ?? 5.0).toDouble(),
      mostCommonEmotion: json['most_common_emotion'] ?? 'none',
      moodTrend: (json['mood_trend'] as List?)
              ?.map((item) => MoodData.fromJson(item))
              .toList() ??
          [],
    );
  }
}