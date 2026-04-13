class Message {
  final String text;
  final bool isUser;
  final DateTime timestamp;
  final String? cbtTechnique;
  final int? moodScore;

  Message({
    required this.text,
    required this.isUser,
    required this.timestamp,
    this.cbtTechnique,
    this.moodScore,
  });

  factory Message.fromJson(Map<String, dynamic> json) {
    return Message(
      text: json['text'] ?? '',
      isUser: json['isUser'] ?? false,
      timestamp: DateTime.parse(json['timestamp']),
      cbtTechnique: json['cbtTechnique'],
      moodScore: json['moodScore'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'text': text,
      'isUser': isUser,
      'timestamp': timestamp.toIso8601String(),
      'cbtTechnique': cbtTechnique,
      'moodScore': moodScore,
    };
  }
}