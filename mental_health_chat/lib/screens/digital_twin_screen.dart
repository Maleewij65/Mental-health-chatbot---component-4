import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:intl/intl.dart';
import '../providers/chat_provider.dart';
import '../models/digital_twin_data.dart';

class DigitalTwinScreen extends StatefulWidget {
  const DigitalTwinScreen({Key? key}) : super(key: key);
  @override
  State<DigitalTwinScreen> createState() => _DigitalTwinScreenState();
}

class _DigitalTwinScreenState extends State<DigitalTwinScreen> with TickerProviderStateMixin {
  bool _isLoading = true;
  DigitalTwinData? _digitalTwinData;
  String _viewPeriod = 'weekly';
  late AnimationController _avatarController;
  late Animation<double> _avatarAnimation;

  @override
  void initState() {
    super.initState();
    _avatarController = AnimationController(duration: const Duration(seconds: 2), vsync: this);
    _avatarAnimation = CurvedAnimation(parent: _avatarController, curve: Curves.easeInOut);
    _avatarController.repeat(reverse: true);
    _loadDigitalTwinData();
  }

  @override
  void dispose() {
    _avatarController.dispose();
    super.dispose();
  }

  Future<void> _loadDigitalTwinData() async {
    setState(() => _isLoading = true);
    await Future.delayed(const Duration(milliseconds: 800));
    final provider = context.read<ChatProvider>();
    // Fetch extended stats to get emotional stability and other metrics
    await provider.fetchExtendedStats();
    final twinData = _generateDigitalTwinData(provider.userStats, provider.extendedStats);
    setState(() {
      _digitalTwinData = twinData;
      _isLoading = false;
    });
  }

  DigitalTwinData _generateDigitalTwinData(dynamic stats, dynamic ext) {
    final now = DateTime.now();
    List<MoodDataPoint> dailyTrends = [];
    for (int i = 6; i >= 0; i--) {
      final date = now.subtract(Duration(days: i));
      dailyTrends.add(MoodDataPoint(label: DateFormat('EEE').format(date), value: 3 + (i * 0.5) + (i % 2 == 0 ? 1.5 : 0), date: DateFormat('yyyy-MM-dd').format(date)));
    }
    
    // Get emotion based on latest mood score from chat messages
    String currentEmotion = 'neutral';
    String mentalStateSummary = 'Your emotional state today appears balanced and stable.';
    
    final provider = context.read<ChatProvider>();
    final latestMoodScore = provider.getLatestMoodScore();
    
    if (latestMoodScore != null) {
      // Map mood score to emotion
      if (latestMoodScore >= 7) {
        currentEmotion = 'calm';
        mentalStateSummary = 'Your emotional state today shows a positive and uplifted mood.';
      } else if (latestMoodScore == 5 || latestMoodScore == 6) {
        currentEmotion = 'neutral';
        mentalStateSummary = 'Your emotional state today appears balanced and stable.';
      } else {
        currentEmotion = 'sad';
        mentalStateSummary = 'Your emotional state today shows some signs of low mood.';
      }
    } else if (ext != null) {
      // Fallback to extended stats if no mood score available
      final dominantEmotion = ext['dominant_emotion'] ?? 'neutral';
      if (dominantEmotion.contains('depression') || dominantEmotion == 'sad') {
        currentEmotion = 'sad';
        mentalStateSummary = 'Your emotional state today shows some signs of low mood.';
      } else if (dominantEmotion.contains('anxiety') || dominantEmotion == 'anxious') {
        currentEmotion = 'anxious';
        mentalStateSummary = 'Your emotional state today shows moderate anxiety levels.';
      } else if (dominantEmotion.contains('stress') || dominantEmotion == 'stressed') {
        currentEmotion = 'stressed';
        mentalStateSummary = 'Your emotional state today shows moderate stress with signs of fatigue.';
      } else if (dominantEmotion.contains('better') || dominantEmotion == 'happy') {
        currentEmotion = 'calm';
        mentalStateSummary = 'Your emotional state today shows a positive and balanced mood.';
      }
    }
    int stabilityScore = 7;

    // Prefer recent conversation stability so it reflects current chat mood dynamics.
    final recentMoodScores = provider.getRecentMoodScores(limit: 8);
    if (recentMoodScores.length >= 2) {
      double totalDiff = 0;
      for (int i = 1; i < recentMoodScores.length; i++) {
        totalDiff += (recentMoodScores[i] - recentMoodScores[i - 1]).abs();
      }
      final avgDiff = totalDiff / (recentMoodScores.length - 1);
      stabilityScore = (10 - (avgDiff * 1.5)).round().clamp(0, 10);
    } else if (recentMoodScores.length == 1) {
      stabilityScore = recentMoodScores.first.clamp(0, 10);
    } else if (ext != null && ext['emotional_stability'] != null) {
      final dynamic rawStability = ext['emotional_stability'];
      final double stabilityValue = rawStability is num
          ? rawStability.toDouble()
          : double.tryParse(rawStability.toString()) ?? 7.0;

      // Support backend formats and convert to 0-10 display scale.
      if (stabilityValue <= 1.0) {
        stabilityScore = (stabilityValue * 10).round().clamp(0, 10);
      } else if (stabilityValue <= 10.0) {
        stabilityScore = stabilityValue.round().clamp(0, 10);
      } else {
        stabilityScore = (stabilityValue / 10).round().clamp(0, 10);
      }
    }
    RiskLevel riskLevel = RiskLevel.low;
    if (ext != null && ext['risk_level'] != null) {
      riskLevel = RiskLevel.fromString(ext['risk_level'].toString());
    }
    
    // Generate personal recommendations
    List<PersonalRecommendation> recommendations = [];
    if (ext != null && ext['personal_recommendations'] != null) {
      recommendations = (ext['personal_recommendations'] as List)
          .map((e) => PersonalRecommendation.fromJson(e))
          .toList();
    } else {
      // Default recommendations when no API data
      recommendations = _getDefaultRecommendations(currentEmotion, stabilityScore, riskLevel);
    }
    
    return DigitalTwinData(
      currentEmotion: currentEmotion,
      emotionIntensity: 0.5,
      mentalStateSummary: mentalStateSummary,
      emotionalStabilityScore: stabilityScore,
      riskLevel: riskLevel,
      dailyMoodTrends: dailyTrends,
      stressTrends: [],
      emotionalFluctuations: [],
      personalRecommendations: recommendations,
      lastUpdated: DateTime.now().toIso8601String()
    );
  }
  
  List<PersonalRecommendation> _getDefaultRecommendations(String emotion, int stability, RiskLevel risk) {
    List<PersonalRecommendation> recs = [];
    
    if (risk == RiskLevel.high) {
      recs.add(PersonalRecommendation(
        category: 'Safety',
        title: 'Professional Support',
        description: 'Your wellbeing is important. Consider reaching out to a mental health professional.',
        steps: ['Contact a therapist or counselor', 'Reach out to a trusted friend or family member', 'Call a crisis helpline if needed'],
        priority: 'high'
      ));
    }
    
    if (emotion == 'anxious') {
      recs.add(PersonalRecommendation(
        category: 'Mindfulness',
        title: 'Grounding Techniques for Anxiety',
        description: 'When anxiety feels overwhelming, grounding exercises can help bring you back to the present moment.',
        steps: ['Try the 5-4-3-2-1 technique: Name 5 things you see, 4 you hear, 3 you feel, 2 you smell, 1 you taste', 'Practice box breathing: Inhale 4 seconds, hold 4, exhale 4, hold 4'],
        priority: 'high'
      ));
    }
    
    if (emotion == 'sad') {
      recs.add(PersonalRecommendation(
        category: 'Behavioral',
        title: 'Behavioral Activation',
        description: 'Engaging in activities, even small ones, can improve mood by breaking the cycle of withdrawal.',
        steps: ['Start with one small pleasurable activity daily (listen to music, short walk)', 'Schedule brief social contact - even a text to a friend counts'],
        priority: 'high'
      ));
    }
    
    recs.add(PersonalRecommendation(
      category: 'Cognitive',
      title: 'Thought Tracking & Journaling',
      description: 'Writing down your thoughts helps create distance from them and identify patterns.',
      steps: ['Keep a daily mood journal: Note triggers, thoughts, emotions, and behaviors', 'Use the "Thought Record" format'],
      priority: 'medium'
    ));
    
    recs.add(PersonalRecommendation(
      category: 'Lifestyle',
      title: 'Sleep Hygiene',
      description: 'Quality sleep is foundational to emotional regulation.',
      steps: ['Keep consistent sleep/wake times, even on weekends', 'Create a relaxing pre-sleep routine'],
      priority: 'medium'
    ));
    
    return recs;
  }

  Color _getAvatarColor(String emotion) {
    if (emotion == 'calm') return const Color(0xFF4CAF50);
    if (emotion == 'sad') return const Color(0xFF5C6BC0);
    if (emotion == 'anxious') return const Color(0xFFFF9800);
    if (emotion == 'stressed') return const Color(0xFFE57373);
    return const Color(0xFF90CAF9);
  }

  IconData _getEmotionIcon(String emotion) {
    if (emotion == 'calm') return Icons.sentiment_satisfied_alt;
    if (emotion == 'sad') return Icons.sentiment_dissatisfied;
    if (emotion == 'anxious') return Icons.psychology;
    if (emotion == 'stressed') return Icons.warning_amber_rounded;
    return Icons.face;
  }

  String _getAvatarStateDesc(String emotion) {
    if (emotion == 'calm') return 'You are feeling peaceful and balanced';
    if (emotion == 'sad') return 'You are experiencing some low mood';
    if (emotion == 'anxious') return 'You might be feeling worried';
    if (emotion == 'stressed') return 'You seem to be under pressure';
    return 'Your emotional state is neutral';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Your Digital Twin'),
        backgroundColor: Colors.teal.shade700,
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadDigitalTwinData,
          )
        ],
      ),
      body: Consumer<ChatProvider>(
        builder: (context, chatProvider, child) {
          return _isLoading
              ? const Center(child: CircularProgressIndicator())
              : RefreshIndicator(
                  onRefresh: _loadDigitalTwinData,
                  child: _buildDigitalTwinContent(),
                );
        },
      ),
    );
  }

  Widget _buildDigitalTwinContent() {
    final data = _digitalTwinData!;
    return RefreshIndicator(onRefresh: _loadDigitalTwinData, child: SingleChildScrollView(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      _buildEmotionalAvatar(data), const SizedBox(height: 20),
      _buildMentalStateSummary(data), const SizedBox(height: 20),
      _buildStabilityScore(data), const SizedBox(height: 20),
      _buildRiskLevel(data), const SizedBox(height: 20),
      _buildMoodTrends(data), const SizedBox(height: 20),
      _buildPersonalRecommendations(data),
    ])));
  }

  Widget _buildEmotionalAvatar(DigitalTwinData data) {
    Color avatarColor = _getAvatarColor(data.currentEmotion);
    return Card(elevation: 2, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)), child: Padding(padding: const EdgeInsets.all(20), child: Column(children: [
      Text('Your Emotional Avatar', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600, color: Colors.grey.shade700)),
      const SizedBox(height: 16),
      Center(child: AnimatedBuilder(animation: _avatarAnimation, builder: (context, child) {
        return Transform.scale(scale: 0.95 + (_avatarAnimation.value * 0.1), child: child);
      }, child: Container(width: 120, height: 120, decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [avatarColor, avatarColor.withOpacity(0.6)]), shape: BoxShape.circle, boxShadow: [BoxShadow(color: avatarColor.withOpacity(0.4), blurRadius: 20, spreadRadius: 5)]), child: Center(child: Icon(_getEmotionIcon(data.currentEmotion), size: 60, color: Colors.white))))),
      const SizedBox(height: 16),
      Text(_getAvatarStateDesc(data.currentEmotion), style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w500), textAlign: TextAlign.center),
    ])));
  }

  Widget _buildMentalStateSummary(DigitalTwinData data) {
    return Card(elevation: 2, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)), child: Padding(padding: const EdgeInsets.all(16), child: Row(children: [
      Container(padding: const EdgeInsets.all(12), decoration: BoxDecoration(color: Colors.blue.shade50, shape: BoxShape.circle), child: Icon(Icons.lightbulb_outline, color: Colors.blue.shade700)),
      const SizedBox(width: 16),
      Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text('Current Mental State', style: TextStyle(fontSize: 14, color: Colors.grey.shade600)),
        const SizedBox(height: 4),
        Text(data.mentalStateSummary, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w500)),
      ])),
    ])));
  }

  Widget _buildStabilityScore(DigitalTwinData data) {
    Color scoreColor = data.emotionalStabilityScore >= 7 ? Colors.green : data.emotionalStabilityScore >= 5 ? Colors.orange : Colors.red;
    String scoreLabel = data.emotionalStabilityScore >= 7 ? 'Stable' : data.emotionalStabilityScore >= 5 ? 'Moderate' : 'Variable';
    return Card(elevation: 2, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)), child: Padding(padding: const EdgeInsets.all(16), child: Column(children: [
      Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
        const Text('Emotional Stability', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
        Container(padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4), decoration: BoxDecoration(color: scoreColor.withOpacity(0.15), borderRadius: BorderRadius.circular(12)), child: Text(scoreLabel, style: TextStyle(color: scoreColor, fontWeight: FontWeight.w600, fontSize: 12))),
      ]),
      const SizedBox(height: 16),
      Stack(alignment: Alignment.center, children: [
        SizedBox(width: 120, height: 120, child: CircularProgressIndicator(value: data.emotionalStabilityScore / 10, strokeWidth: 10, backgroundColor: Colors.grey.shade200, valueColor: AlwaysStoppedAnimation<Color>(scoreColor))),
        Column(children: [Text('${data.emotionalStabilityScore}', style: const TextStyle(fontSize: 28, fontWeight: FontWeight.bold)), Text('/10', style: TextStyle(fontSize: 14, color: Colors.grey.shade600))]),
      ]),
    ])));
  }

  Widget _buildRiskLevel(DigitalTwinData data) {
    return Card(elevation: 2, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)), child: Padding(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Row(children: [
        Icon(data.riskLevel == RiskLevel.high ? Icons.warning_amber_rounded : data.riskLevel == RiskLevel.moderate ? Icons.info_outline : Icons.check_circle_outline, color: data.riskLevel.colorValue),
        const SizedBox(width: 8),
        const Text('Risk Assessment', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
      ]),
      const SizedBox(height: 12),
      Container(padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10), decoration: BoxDecoration(color: data.riskLevel.colorValue.withOpacity(0.1), borderRadius: BorderRadius.circular(12)), child: Text(data.riskLevel.displayName, style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: data.riskLevel.colorValue))),
    ])));
  }

  // List of motivational quotes for the flip card
  final List<Map<String, String>> _motivationalQuotes = [
    {'quote': 'You are stronger than you think.', 'author': 'Unknown'},
    {'quote': 'This too shall pass.', 'author': 'Persian proverb'},
    {'quote': 'Take it one day at a time.', 'author': 'Unknown'},
    {'quote': 'You are not alone.', 'author': 'Unknown'},
    {'quote': 'Every moment is a fresh beginning.', 'author': 'T.S. Eliot'},
    {'quote': 'Be kind to yourself.', 'author': 'Unknown'},
    {'quote': 'Progress, not perfection.', 'author': 'Unknown'},
    {'quote': 'You deserve happiness.', 'author': 'Unknown'},
    {'quote': 'It\'s okay to ask for help.', 'author': 'Unknown'},
    {'quote': 'Your feelings are valid.', 'author': 'Unknown'},
    {'quote': 'Breathe. You\'ve got this.', 'author': 'Unknown'},
    {'quote': 'Tomorrow is a new day.', 'author': 'Unknown'},
    {'quote': 'You are worthy of love.', 'author': 'Unknown'},
    {'quote': 'Small steps still move you forward.', 'author': 'Unknown'},
    {'quote': 'Be patient with yourself.', 'author': 'Unknown'},
  ];

  int _currentQuoteIndex = 0;
  bool _isFlipped = false;

  void _flipCard() {
    setState(() {
      _isFlipped = !_isFlipped;
      if (!_isFlipped) {
        _currentQuoteIndex = (_currentQuoteIndex + 1) % _motivationalQuotes.length;
      }
    });
  }

  Widget _buildMoodTrends(DigitalTwinData data) {
    return Card(elevation: 2, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)), child: Padding(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      const Text('Daily Inspiration', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
      const SizedBox(height: 16),
      GestureDetector(
        onTap: _flipCard,
        child: SizedBox(
          height: 180,
          child: TweenAnimationBuilder<double>(
            tween: Tween<double>(begin: 0, end: _isFlipped ? 180 : 0),
            duration: const Duration(milliseconds: 400),
            builder: (context, value, child) {
              // Determine which side to show
              final showBack = value > 90;
              final rotationValue = value * 3.14159 / 180;
              
              return Transform(
                alignment: Alignment.center,
                transform: Matrix4.identity()
                  ..setEntry(3, 2, 0.001)
                  ..rotateY(rotationValue),
                child: showBack
                    ? Transform(
                        alignment: Alignment.center,
                        transform: Matrix4.identity()..rotateY(3.14159),
                        child: _buildCardBack(),
                      )
                    : _buildCardFront(),
              );
            },
          ),
        ),
      ),
      const SizedBox(height: 8),
      Center(
        child: Text(
          'Tap to flip',
          style: TextStyle(fontSize: 12, color: Colors.grey.shade500),
        ),
      ),
    ])));
  }

  Widget _buildCardFront() {
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Colors.teal.shade400, Colors.teal.shade700],
        ),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.format_quote, color: Colors.white.withOpacity(0.9), size: 40),
          const SizedBox(height: 16),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 20),
            child: Text(
              _motivationalQuotes[_currentQuoteIndex]['quote']!,
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.w500,
                color: Colors.white,
              ),
              textAlign: TextAlign.center,
            ),
          ),
          const SizedBox(height: 16),
          Text(
            '- ${_motivationalQuotes[_currentQuoteIndex]['author']}',
            style: TextStyle(
              fontSize: 12,
              color: Colors.white.withOpacity(0.8),
              fontStyle: FontStyle.italic,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCardBack() {
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        color: Colors.teal.shade50,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.teal.shade200),
      ),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.lightbulb_outline, color: Colors.teal.shade700, size: 40),
          const SizedBox(height: 16),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 20),
            child: Text(
              'Remember:\n${_motivationalQuotes[_currentQuoteIndex]['quote']}',
              style: TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.w500,
                color: Colors.teal.shade800,
              ),
              textAlign: TextAlign.center,
            ),
          ),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            decoration: BoxDecoration(
              color: Colors.teal.shade100,
              borderRadius: BorderRadius.circular(20),
            ),
            child: Text(
              'Tap for next quote',
              style: TextStyle(
                fontSize: 11,
                color: Colors.teal.shade700,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildPersonalRecommendations(DigitalTwinData data) {
    final recommendations = data.personalRecommendations;
    
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(Icons.recommend, color: Colors.teal.shade700),
                const SizedBox(width: 8),
                const Text(
                  'Personal Recommendations',
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
                ),
              ],
            ),
            const SizedBox(height: 8),
            // Educational disclaimer
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: Colors.blue.shade50,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Row(
                children: [
                  Icon(Icons.info_outline, size: 16, color: Colors.blue.shade700),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      'These recommendations are based on your emotional patterns and do not replace professional therapy.',
                      style: TextStyle(fontSize: 11, color: Colors.blue.shade700),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            if (recommendations.isEmpty)
              Center(
                child: Padding(
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    children: [
                      Icon(Icons.lightbulb_outline, size: 40, color: Colors.grey.shade400),
                      const SizedBox(height: 8),
                      Text(
                        'Start chatting to receive personalized recommendations',
                        style: TextStyle(color: Colors.grey.shade600),
                        textAlign: TextAlign.center,
                      ),
                    ],
                  ),
                ),
              )
            else
              ...recommendations.map((rec) => _buildRecommendationCard(rec)).toList(),
          ],
        ),
      ),
    );
  }

  Widget _buildRecommendationCard(PersonalRecommendation rec) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: rec.categoryColor.withOpacity(0.08),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: rec.categoryColor.withOpacity(0.2)),
      ),
      child: ExpansionTile(
        tilePadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
        childrenPadding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
        leading: Container(
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(
            color: rec.categoryColor.withOpacity(0.15),
            shape: BoxShape.circle,
          ),
          child: Icon(rec.categoryIcon, color: rec.categoryColor, size: 20),
        ),
        title: Row(
          children: [
            Expanded(
              child: Text(
                rec.title,
                style: TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.w600,
                  color: rec.categoryColor,
                ),
              ),
            ),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
              decoration: BoxDecoration(
                color: _getPriorityColor(rec.priority).withOpacity(0.15),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                rec.priority.toUpperCase(),
                style: TextStyle(
                  fontSize: 10,
                  fontWeight: FontWeight.bold,
                  color: _getPriorityColor(rec.priority),
                ),
              ),
            ),
          ],
        ),
        subtitle: Padding(
          padding: const EdgeInsets.only(top: 4),
          child: Text(
            rec.category,
            style: TextStyle(
              fontSize: 11,
              color: Colors.grey.shade600,
            ),
          ),
        ),
        children: [
          Text(
            rec.description,
            style: TextStyle(fontSize: 13, color: Colors.grey.shade700),
          ),
          const SizedBox(height: 12),
          ...rec.steps.asMap().entries.map((entry) => Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  width: 20,
                  height: 20,
                  decoration: BoxDecoration(
                    color: rec.categoryColor.withOpacity(0.15),
                    shape: BoxShape.circle,
                  ),
                  child: Center(
                    child: Text(
                      '${entry.key + 1}',
                      style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.bold,
                        color: rec.categoryColor,
                      ),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    entry.value,
                    style: const TextStyle(fontSize: 12),
                  ),
                ),
              ],
            ),
          )).toList(),
        ],
      ),
    );
  }

  Color _getPriorityColor(String priority) {
    switch (priority.toLowerCase()) {
      case 'high':
        return Colors.red;
      case 'medium':
        return Colors.orange;
      case 'low':
        return Colors.green;
      default:
        return Colors.grey;
    }
  }
}
