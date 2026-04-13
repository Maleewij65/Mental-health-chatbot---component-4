import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:intl/intl.dart';
import '../providers/chat_provider.dart';
import '../services/pdf_service.dart';

/// A widget that displays an info icon with a tooltip that works on both hover (desktop) and tap (mobile).
class _InfoTooltip extends StatelessWidget {
  final String message;
  
  const _InfoTooltip({required this.message});

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: () {
        // Show tooltip on tap for mobile
        final RenderBox renderBox = context.findRenderObject() as RenderBox;
        final Offset offset = renderBox.localToGlobal(Offset.zero);
        
        showDialog(
          context: context,
          builder: (context) => AlertDialog(
            title: Row(
              children: [
                Icon(Icons.info_outline, color: Colors.teal.shade700, size: 20),
                const SizedBox(width: 8),
                const Text('Info', style: TextStyle(fontSize: 18)),
              ],
            ),
            content: Text(
              message,
              style: const TextStyle(fontSize: 14),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(context).pop(),
                child: const Text('Close'),
              ),
            ],
          ),
        );
      },
      child: MouseRegion(
        cursor: SystemMouseCursors.help,
        child: Tooltip(
          message: message,
          preferBelow: true,
          showDuration: const Duration(seconds: 3),
          child: Padding(
            padding: const EdgeInsets.only(left: 4),
            child: Icon(
              Icons.info_outline,
              size: 16,
              color: Colors.grey.shade500,
            ),
          ),
        ),
      ),
    );
  }
}

/// A section header with an optional info tooltip
class _SectionHeader extends StatelessWidget {
  final String title;
  final String? tooltipMessage;
  
  const _SectionHeader({
    required this.title,
    this.tooltipMessage,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: Text(
            title,
            style: const TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
            ),
          ),
        ),
        if (tooltipMessage != null)
          _InfoTooltip(message: tooltipMessage!),
      ],
    );
  }
}

class StatsScreen extends StatefulWidget {
  const StatsScreen({Key? key}) : super(key: key);

  @override
  State<StatsScreen> createState() => _StatsScreenState();
}

class _StatsScreenState extends State<StatsScreen> {
  bool _loadingExtended = true;
  bool _isGeneratingPdf = false;
  
  // Tooltip content for each section
  static const Map<String, String> _tooltips = {
    'Conversations': 'Total number of chat interactions you have had with the AI system.',
    'Average Mood': 'Your overall mood average calculated from past recorded emotional scores.',
    'Dominant Emotion': 'The emotion that appears most frequently in your recent conversations.',
    'Risk Level': 'Indicates your current emotional risk category based on detected patterns.',
    'Emotion Distribution': 'Breakdown of how often each emotion appears in your analyzed messages.',
    'Positive vs Negative': 'Comparison between positive and negative emotional tone in your conversations.',
    'Emotional Stability': 'Measures how consistent your emotional patterns are over time.',
    'Sudden Change': 'Identifies significant emotional shifts compared to your recent history.',
    'Trend': 'Shows whether your emotional state is improving, declining, or stable.',
    'Recommendation': 'AI-generated guidance based on your emotional patterns and behavior.',
    'Risk Alert': 'Warning indicator triggered when elevated emotional risk is detected.',
    'Mood Trend': 'Visual representation of your mood fluctuations over the past week.',
  };

  @override
  void initState() {
    super.initState();
    // Fetch extended stats on show
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final provider = context.read<ChatProvider>();
      provider.fetchExtendedStats().then((_) {
        setState(() {
          _loadingExtended = false;
        });
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Your Progress'),
        backgroundColor: Colors.teal.shade700,
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () async {
              await context.read<ChatProvider>().refreshStats();
              await context.read<ChatProvider>().fetchExtendedStats();
              setState(() {});
            },
          ),
        ],
      ),
      body: Consumer<ChatProvider>(
        builder: (context, provider, child) {
          final stats = provider.userStats;
          final ext = provider.extendedStats;

          if (stats == null) {
            return const Center(
              child: CircularProgressIndicator(),
            );
          }


          return SingleChildScrollView(
            child: Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (provider.extendedStatsError != null)
                    Card(
                      color: Colors.red.shade100,
                      child: Padding(
                        padding: const EdgeInsets.all(12.0),
                        child: Row(
                          children: [
                            const Icon(Icons.error_outline, color: Colors.red),
                            const SizedBox(width: 8),
                            Expanded(child: Text('Error fetching extended stats: ${provider.extendedStatsError}')),
                          ],
                        ),
                      ),
                    ),
                  // Top summary
                  Row(
                    children: [
                      Expanded(
                        child: _StatCard(
                          icon: Icons.chat,
                          label: 'Conversations',
                          value: '${stats.totalConversations}',
                          color: Colors.blue,
                          tooltipMessage: _tooltips['Conversations'],
                        ),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: _StatCard(
                          icon: Icons.favorite,
                          label: 'Avg Mood',
                          value: '${stats.averageMood.toStringAsFixed(1)}/10',
                          color: _getMoodColor(stats.averageMood),
                          tooltipMessage: _tooltips['Average Mood'],
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 12),

                  // Extended summary row
                  Row(
                    children: [
                      Expanded(
                        child: _InfoCard(
                          label: 'Dominant Emotion',
                          value: ext != null ? _formatEmotion(ext['dominant_emotion']) : '—',
                          color: Colors.purple,
                          tooltipMessage: _tooltips['Dominant Emotion'],
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _InfoCard(
                          label: 'Risk Level',
                          value: ext != null ? (ext['risk_level']?.toString()?.toUpperCase() ?? '—') : '—',
                          color: ext != null && ext['risk_level'] == 'high' ? Colors.red : Colors.orange,
                          tooltipMessage: _tooltips['Risk Level'],
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 16),

                  // Distribution and charts
                  _SectionHeader(
                    title: 'Emotion Distribution',
                    tooltipMessage: _tooltips['Emotion Distribution'],
                  ),
                  const SizedBox(height: 8),


                  if (_loadingExtended || ext == null)
                    Center(child: Padding(padding: const EdgeInsets.all(12.0), child: CircularProgressIndicator()))
                  else if ((ext['emotion_distribution'] as Map).isEmpty)
                    Card(child: Padding(padding: const EdgeInsets.all(24.0), child: Text('No data yet')))
                  else
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(12.0),
                        child: Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  SizedBox(
                                    height: 160,
                                    child: PieChart(
                                      PieChartData(
                                        sections: (ext['emotion_distribution'] as Map<String, dynamic>).entries.map((e) {
                                          final total = (ext['analyzed_messages'] as int);
                                          final percent = total > 0 ? (e.value as int) / total : 0.0;
                                          return PieChartSectionData(
                                            color: _pickColor(e.key),
                                            value: percent * 100,
                                            title: total > 0 ? '${(percent * 100).toStringAsFixed(0)}%' : '',
                                            radius: 40,
                                          );
                                        }).toList(),
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            const SizedBox(width: 12),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: (ext['emotion_distribution'] as Map<String, dynamic>).entries.map((e) {
                                  return Padding(
                                    padding: const EdgeInsets.symmetric(vertical: 4.0),
                                    child: Row(
                                      children: [
                                        Container(width: 12, height: 12, color: _pickColor(e.key)),
                                        const SizedBox(width: 8),
                                        Expanded(child: Text('${_capitalize(e.key)}')),
                                        Text('${e.value}'),
                                      ],
                                    ),
                                  );
                                }).toList(),
                              ),
                            )
                          ],
                        ),
                      ),
                    ),

                  const SizedBox(height: 16),

                  // Sentiment and stability row
                  Row(
                    children: [
                      Expanded(
                        child: _InfoCard(
                          label: 'Positive vs Negative',
                          value: ext != null ? '${ext['sentiment_ratio']['positive']}/${ext['sentiment_ratio']['negative']}' : '—',
                          color: Colors.blue,
                          tooltipMessage: _tooltips['Positive vs Negative'],
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _InfoCard(
                          label: 'Emotional Stability',
                          value: ext != null ? '${ext['emotional_stability']}' : '—',
                          color: Colors.green,
                          tooltipMessage: _tooltips['Emotional Stability'],
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 16),

                  // Alerts & status
                  Row(
                    children: [
                      Expanded(child: _InfoCard(
                        label: 'Sudden Change',
                        value: ext != null ? (ext['sudden_change_detected'] ? 'Yes' : 'No') : '—',
                        color: Colors.orange,
                        tooltipMessage: _tooltips['Sudden Change'],
                      )),
                      const SizedBox(width: 12),
                      Expanded(child: _InfoCard(
                        label: 'Trend',
                        value: ext != null ? (ext['improvement_status']) : '—',
                        color: Colors.teal,
                        tooltipMessage: _tooltips['Trend'],
                      )),
                    ],
                  ),

                  const SizedBox(height: 12),

                  // Download Your Mental Health Report Section
                  _buildDownloadReportSection(stats, ext),

                  const SizedBox(height: 16),

                  // Mood trend chart (existing)
                  Row(
                    children: [
                      Expanded(
                        child: const Text(
                          'Mood Trend (Last 7 Days)',
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                      _InfoTooltip(message: _tooltips['Mood Trend']!),
                    ],
                  ),
                  const SizedBox(height: 16),

                  
                  if (stats.moodTrend.isEmpty)
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(32.0),
                        child: Center(
                          child: Text(
                            'Start chatting to see your mood trend!',
                            style: TextStyle(
                              color: Colors.grey.shade600,
                              fontSize: 16,
                            ),
                          ),
                        ),
                      ),
                    )
                  else
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(16.0),
                        child: SizedBox(
                          height: 200,
                          child: LineChart(
                            LineChartData(
                              gridData: FlGridData(show: true),
                              titlesData: FlTitlesData(
                                leftTitles: AxisTitles(
                                  sideTitles: SideTitles(
                                    showTitles: true,
                                    reservedSize: 40,
                                    getTitlesWidget: (value, meta) {
                                      return Text(
                                        value.toInt().toString(),
                                        style: const TextStyle(fontSize: 10),
                                      );
                                    },
                                  ),
                                ),
                                bottomTitles: AxisTitles(
                                  sideTitles: SideTitles(
                                    showTitles: true,
                                    getTitlesWidget: (value, meta) {
                                      if (value.toInt() >= 0 && value.toInt() < stats.moodTrend.length) {
                                        final date = stats.moodTrend[value.toInt()].date;
                                        return Text(
                                          DateFormat('MM/dd').format(date),
                                          style: const TextStyle(fontSize: 10),
                                        );
                                      }
                                      return const Text('');
                                    },
                                  ),
                                ),
                                topTitles: AxisTitles(
                                  sideTitles: SideTitles(showTitles: false),
                                ),
                                rightTitles: AxisTitles(
                                  sideTitles: SideTitles(showTitles: false),
                                ),
                              ),
                              borderData: FlBorderData(show: true),
                              minY: 0,
                              maxY: 10,
                              lineBarsData: [
                                LineChartBarData(
                                  spots: stats.moodTrend
                                      .asMap()
                                      .entries
                                      .map((entry) => FlSpot(
                                            entry.key.toDouble(),
                                            entry.value.moodScore.toDouble(),
                                          ))
                                      .toList(),
                                  isCurved: true,
                                  color: Colors.teal,
                                  barWidth: 3,
                                  dotData: FlDotData(show: true),
                                  belowBarData: BarAreaData(
                                    show: true,
                                    color: Colors.teal.withOpacity(0.3),
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }

  Color _getMoodColor(double mood) {
    if (mood >= 7) return Colors.green;
    if (mood >= 5) return Colors.orange;
    return Colors.red;
  }

  Color _pickColor(String key) {
    switch (key) {
      case 'happy':
        return Colors.green;
      case 'sad':
        return Colors.indigo;
      case 'anxious':
        return Colors.orange;
      case 'stressed':
        return Colors.red;
      case 'neutral':
        return Colors.grey;
      default:
        return Colors.blueGrey;
    }
  }

  String _formatEmotion(String emotion) {
    if (emotion == 'none') return 'No data yet';
    return emotion
        .replaceAll('express_', '')
        .replaceAll('_', ' ')
        .split(' ')
        .map((word) => word[0].toUpperCase() + word.substring(1))
        .join(' ');
  }

  String _capitalize(String s) => s[0].toUpperCase() + s.substring(1);

  /// Build the Download Your Mental Health Report section
  Widget _buildDownloadReportSection(dynamic stats, Map<String, dynamic>? ext) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Section title
            Row(
              children: [
                Icon(
                  Icons.description_outlined,
                  color: Colors.teal.shade700,
                  size: 24,
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'Download Your Mental Health Report',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: Colors.teal.shade700,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            // Description
            Text(
              'Download your current statistics as a PDF report. This can be useful for sharing with a counselor or keeping a personal record of your mental health journey.',
              style: TextStyle(
                fontSize: 14,
                color: Colors.grey.shade600,
              ),
            ),
            const SizedBox(height: 16),
            // Download button
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: _isGeneratingPdf
                    ? null
                    : () async {
                        setState(() {
                          _isGeneratingPdf = true;
                        });
                        
                        try {
                          // Generate PDF
                          final pdfData = await PdfService.generateReport(
                            totalConversations: stats.totalConversations,
                            averageMood: stats.averageMood,
                            dominantEmotion: ext?['dominant_emotion']?.toString(),
                            riskLevel: ext?['risk_level']?.toString(),
                            emotionDistribution: ext?['emotion_distribution'] != null
                                ? Map<String, dynamic>.from(ext!['emotion_distribution'])
                                : null,
                            sentimentRatio: ext?['sentiment_ratio'] != null
                                ? Map<String, int>.from(ext!['sentiment_ratio']).map(
                                    (key, value) => MapEntry(key, (value as num).toInt()),
                                  )
                                : null,
                            emotionalStability: ext?['emotional_stability']?.toString(),
                            suddenChangeDetected: ext?['sudden_change_detected'],
                            improvementStatus: ext?['improvement_status'],
                            personalizedRecommendation: ext?['personalized_recommendation'],
                            riskAlert: ext?['risk_alert'],
                            moodTrend: stats.moodTrend,
                          );

                          // Share or save the PDF
                          await PdfService.sharePdf(
                            pdfData,
                            filename: 'mental_health_report.pdf',
                          );

                          if (mounted) {
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(
                                content: Row(
                                  children: [
                                    Icon(Icons.check_circle, color: Colors.white),
                                    const SizedBox(width: 8),
                                    Text('PDF Report generated successfully!'),
                                  ],
                                ),
                                backgroundColor: Colors.green,
                                behavior: SnackBarBehavior.floating,
                              ),
                            );
                          }
                        } catch (e) {
                          if (mounted) {
                            ScaffoldMessenger.of(context).showSnackBar(
                              SnackBar(
                                content: Row(
                                  children: [
                                    Icon(Icons.error_outline, color: Colors.white),
                                    const SizedBox(width: 8),
                                    Expanded(child: Text('Failed to generate PDF: ${e.toString()}')),
                                  ],
                                ),
                                backgroundColor: Colors.red,
                                behavior: SnackBarBehavior.floating,
                              ),
                            );
                          }
                        } finally {
                          if (mounted) {
                            setState(() {
                              _isGeneratingPdf = false;
                            });
                          }
                        }
                      },
                icon: _isGeneratingPdf
                    ? SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                        ),
                      )
                    : Icon(Icons.picture_as_pdf),
                label: Text(_isGeneratingPdf ? 'Generating PDF...' : 'Download PDF Report'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.teal.shade700,
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 16, horizontal: 24),
                  textStyle: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}


class _InfoCard extends StatelessWidget {
  final String label;
  final String value;
  final Color color;
  final String? tooltipMessage;

  const _InfoCard({
    required this.label,
    required this.value,
    required this.color,
    this.tooltipMessage,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(label, style: TextStyle(color: Colors.grey.shade600)),
                ),
                if (tooltipMessage != null)
                  _InfoTooltip(message: tooltipMessage!),
              ],
            ),
            const SizedBox(height: 8),
            Text(value, style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: color)),
          ],
        ),
      ),
    );
  }
}

class _StatCard extends StatelessWidget {
  final IconData icon;
  final String label;
  final String value;
  final Color color;
  final bool fullWidth;
  final String? tooltipMessage;

  const _StatCard({
    required this.icon,
    required this.label,
    required this.value,
    required this.color,
    this.fullWidth = false,
    this.tooltipMessage,
  });


  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: fullWidth
            ? Row(
                children: [
                  Icon(icon, size: 32, color: color),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Expanded(
                              child: Text(
                                label,
                                style: TextStyle(
                                  fontSize: 14,
                                  color: Colors.grey.shade600,
                                ),
                              ),
                            ),
                            if (tooltipMessage != null)
                              _InfoTooltip(message: tooltipMessage!),
                          ],
                        ),
                        const SizedBox(height: 4),
                        Text(
                          value,
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                            color: color,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              )
            : Column(
                children: [
                  Icon(icon, size: 32, color: color),
                  const SizedBox(height: 8),
                  Text(
                    value,
                    style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.bold,
                      color: color,
                    ),
                  ),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Text(
                        label,
                        style: TextStyle(
                          fontSize: 12,
                          color: Colors.grey.shade600,
                        ),
                        textAlign: TextAlign.center,
                      ),
                      if (tooltipMessage != null) ...[
                        const SizedBox(width: 2),
                        _InfoTooltip(message: tooltipMessage!),
                      ],
                    ],
                  ),
                ],
              ),
      ),
    );
  }
}


