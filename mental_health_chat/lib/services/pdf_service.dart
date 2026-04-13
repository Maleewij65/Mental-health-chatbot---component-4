import 'dart:typed_data';
import 'package:pdf/pdf.dart';
import 'package:pdf/widgets.dart' as pw;
import 'package:printing/printing.dart';
import 'package:intl/intl.dart';
import '../models/mood_data.dart';

class PdfService {
  /// Generate a PDF report from the stats data
  static Future<Uint8List> generateReport({
    required int totalConversations,
    required double averageMood,
    String? dominantEmotion,
    String? riskLevel,
    Map<String, dynamic>? emotionDistribution,
    Map<String, int>? sentimentRatio,
    String? emotionalStability,
    bool? suddenChangeDetected,
    String? improvementStatus,
    String? personalizedRecommendation,
    bool? riskAlert,
    List<MoodData>? moodTrend,
    String? userName,
  }) async {
    final pdf = pw.Document();
    final dateFormat = DateFormat('MMMM dd, yyyy');
    final generatedDate = dateFormat.format(DateTime.now());

    // Define colors
    final primaryColor = PdfColor.fromHex('#00897B'); // Teal
    final textColor = PdfColor.fromHex('#333333');
    final secondaryTextColor = PdfColor.fromHex('#666666');

    // Calculate emotion distribution percentages
    int totalEmotions = 0;
    if (emotionDistribution != null) {
      totalEmotions = emotionDistribution.values.fold(0, (sum, val) => sum + (val as int));
    }

    pdf.addPage(
      pw.MultiPage(
        pageFormat: PdfPageFormat.a4,
        margin: const pw.EdgeInsets.all(40),
        build: (context) => [
          // Header
          _buildHeader(generatedDate, userName, primaryColor),
          pw.SizedBox(height: 20),

          // Summary Section
          _buildSectionTitle('Summary', primaryColor),
          pw.SizedBox(height: 10),
          _buildSummaryRow(
            'Total Conversations',
            '$totalConversations',
            primaryColor,
          ),
          _buildSummaryRow(
            'Average Mood',
            '${averageMood.toStringAsFixed(1)} / 10',
            primaryColor,
          ),
          if (dominantEmotion != null)
            _buildSummaryRow(
              'Dominant Emotion',
              _formatEmotion(dominantEmotion),
              primaryColor,
            ),
          if (riskLevel != null)
            _buildSummaryRow(
              'Risk Level',
              riskLevel.toUpperCase(),
              riskLevel == 'high' ? PdfColors.red : PdfColors.orange,
            ),
          pw.SizedBox(height: 20),

          // Emotion Distribution
          if (emotionDistribution != null && emotionDistribution.isNotEmpty) ...[
            _buildSectionTitle('Emotion Distribution', primaryColor),
            pw.SizedBox(height: 10),
            _buildEmotionDistributionTable(emotionDistribution, totalEmotions, primaryColor),
            pw.SizedBox(height: 20),
          ],

          // Sentiment Analysis
          if (sentimentRatio != null) ...[
            _buildSectionTitle('Sentiment Analysis', primaryColor),
            pw.SizedBox(height: 10),
            pw.Row(
              mainAxisAlignment: pw.MainAxisAlignment.start,
              children: [
                pw.Expanded(
                  child: _buildInfoBox(
                    'Positive',
                    '${sentimentRatio['positive'] ?? 0}',
                    PdfColors.green,
                  ),
                ),
                pw.SizedBox(width: 20),
                pw.Expanded(
                  child: _buildInfoBox(
                    'Negative',
                    '${sentimentRatio['negative'] ?? 0}',
                    PdfColors.red,
                  ),
                ),
              ],
            ),
            pw.SizedBox(height: 20),
          ],

          // Emotional Stability
          if (emotionalStability != null) ...[
            _buildSectionTitle('Emotional Stability', primaryColor),
            pw.SizedBox(height: 10),
            _buildSummaryRow(
              'Stability Score',
              emotionalStability,
              primaryColor,
            ),
            pw.SizedBox(height: 20),
          ],

          // Change Detection
          if (suddenChangeDetected != null || improvementStatus != null) ...[
            _buildSectionTitle('Change Detection', primaryColor),
            pw.SizedBox(height: 10),
            if (suddenChangeDetected != null)
              _buildSummaryRow(
                'Sudden Change Detected',
                suddenChangeDetected ? 'Yes' : 'No',
                suddenChangeDetected ? PdfColors.orange : PdfColors.green,
              ),
            if (improvementStatus != null)
              _buildSummaryRow(
                'Trend Status',
                improvementStatus,
                _getTrendColor(improvementStatus),
              ),
            pw.SizedBox(height: 20),
          ],

          // Mood Trend
          if (moodTrend != null && moodTrend.isNotEmpty) ...[
            _buildSectionTitle('Mood Trend (Last 7 Days)', primaryColor),
            pw.SizedBox(height: 10),
            _buildMoodTrendTable(moodTrend, primaryColor),
            pw.SizedBox(height: 20),
          ],

          // Recommendation
          if (personalizedRecommendation != null && personalizedRecommendation.isNotEmpty) ...[
            _buildSectionTitle('Personalized Recommendation', primaryColor),
            pw.SizedBox(height: 10),
            pw.Container(
              padding: const pw.EdgeInsets.all(15),
              decoration: pw.BoxDecoration(
                color: PdfColors.teal50,
                borderRadius: pw.BorderRadius.circular(8),
                border: pw.Border.all(color: primaryColor, width: 1),
              ),
              child: pw.Text(
                personalizedRecommendation,
                style: pw.TextStyle(
                  fontSize: 12,
                  color: textColor,
                  lineSpacing: 1.5,
                ),
              ),
            ),
            pw.SizedBox(height: 20),
          ],

          // Risk Alert
          if (riskAlert == true) ...[
            pw.Container(
              padding: const pw.EdgeInsets.all(15),
              decoration: pw.BoxDecoration(
                color: PdfColors.red50,
                borderRadius: pw.BorderRadius.circular(8),
                border: pw.Border.all(color: PdfColors.red, width: 2),
              ),
              child: pw.Row(
                children: [
                  pw.Icon(pw.IconData(0xe002), color: PdfColors.red, size: 24),
                  pw.SizedBox(width: 10),
                  pw.Expanded(
                    child: pw.Text(
                      'Risk Alert: Based on your recent emotional patterns, we recommend consulting with a mental health professional.',
                      style: pw.TextStyle(
                        fontSize: 12,
                        color: PdfColors.red,
                        fontWeight: pw.FontWeight.bold,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ],
        footer: (context) => _buildFooter(context, primaryColor),
      ),
    );

    return pdf.save();
  }

  static pw.Widget _buildHeader(String date, String? userName, PdfColor primaryColor) {
    return pw.Column(
      crossAxisAlignment: pw.CrossAxisAlignment.start,
      children: [
        pw.Row(
          mainAxisAlignment: pw.MainAxisAlignment.spaceBetween,
          children: [
            pw.Text(
              'Mental Health Report',
              style: pw.TextStyle(
                fontSize: 24,
                fontWeight: pw.FontWeight.bold,
                color: primaryColor,
              ),
            ),
            pw.Container(
              padding: const pw.EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              decoration: pw.BoxDecoration(
                color: primaryColor,
                borderRadius: pw.BorderRadius.circular(20),
              ),
              child: pw.Text(
                'Wellness Companion',
                style: pw.TextStyle(
                  fontSize: 10,
                  color: PdfColors.white,
                ),
              ),
            ),
          ],
        ),
        pw.SizedBox(height: 10),
        pw.Row(
          mainAxisAlignment: pw.MainAxisAlignment.spaceBetween,
          children: [
            if (userName != null)
              pw.Text(
                'Prepared for: $userName',
                style: pw.TextStyle(
                  fontSize: 12,
                  color: PdfColor.fromHex('#666666'),
                ),
              )
            else
              pw.SizedBox(),
            pw.Text(
              'Generated: $date',
              style: pw.TextStyle(
                fontSize: 10,
                color: PdfColor.fromHex('#666666'),
              ),
            ),
          ],
        ),
        pw.Divider(color: primaryColor, thickness: 2),
      ],
    );
  }

  static pw.Widget _buildSectionTitle(String title, PdfColor primaryColor) {
    return pw.Text(
      title,
      style: pw.TextStyle(
        fontSize: 16,
        fontWeight: pw.FontWeight.bold,
        color: primaryColor,
      ),
    );
  }

  static pw.Widget _buildSummaryRow(String label, String value, PdfColor valueColor) {
    return pw.Padding(
      padding: const pw.EdgeInsets.symmetric(vertical: 4),
      child: pw.Row(
        mainAxisAlignment: pw.MainAxisAlignment.spaceBetween,
        children: [
          pw.Text(
            label,
            style: pw.TextStyle(
              fontSize: 12,
              color: PdfColor.fromHex('#666666'),
            ),
          ),
          pw.Text(
            value,
            style: pw.TextStyle(
              fontSize: 12,
              fontWeight: pw.FontWeight.bold,
              color: valueColor,
            ),
          ),
        ],
      ),
    );
  }

  static pw.Widget _buildEmotionDistributionTable(
    Map<String, dynamic> distribution,
    int total,
    PdfColor primaryColor,
  ) {
    return pw.Table(
      border: pw.TableBorder.all(color: PdfColors.grey300, width: 0.5),
      children: [
        pw.TableRow(
          decoration: pw.BoxDecoration(color: primaryColor),
          children: [
            pw.Padding(
              padding: const pw.EdgeInsets.all(8),
              child: pw.Text(
                'Emotion',
                style: pw.TextStyle(
                  fontSize: 11,
                  fontWeight: pw.FontWeight.bold,
                  color: PdfColors.white,
                ),
              ),
            ),
            pw.Padding(
              padding: const pw.EdgeInsets.all(8),
              child: pw.Text(
                'Count',
                style: pw.TextStyle(
                  fontSize: 11,
                  fontWeight: pw.FontWeight.bold,
                  color: PdfColors.white,
                ),
              ),
            ),
            pw.Padding(
              padding: const pw.EdgeInsets.all(8),
              child: pw.Text(
                'Percentage',
                style: pw.TextStyle(
                  fontSize: 11,
                  fontWeight: pw.FontWeight.bold,
                  color: PdfColors.white,
                ),
              ),
            ),
          ],
        ),
        ...distribution.entries.map((entry) {
          final count = entry.value as int;
          final percentage = total > 0 ? (count / total * 100).toStringAsFixed(1) : '0.0';
          return pw.TableRow(
            children: [
              pw.Padding(
                padding: const pw.EdgeInsets.all(8),
                child: pw.Text(
                  _formatEmotion(entry.key),
                  style: pw.TextStyle(fontSize: 10),
                ),
              ),
              pw.Padding(
                padding: const pw.EdgeInsets.all(8),
                child: pw.Text(
                  '$count',
                  style: pw.TextStyle(fontSize: 10),
                ),
              ),
              pw.Padding(
                padding: const pw.EdgeInsets.all(8),
                child: pw.Text(
                  '$percentage%',
                  style: pw.TextStyle(fontSize: 10),
                ),
              ),
            ],
          );
        }),
      ],
    );
  }

  static pw.Widget _buildMoodTrendTable(List<MoodData> moodTrend, PdfColor primaryColor) {
    return pw.Table(
      border: pw.TableBorder.all(color: PdfColors.grey300, width: 0.5),
      children: [
        pw.TableRow(
          decoration: pw.BoxDecoration(color: primaryColor),
          children: [
            pw.Padding(
              padding: const pw.EdgeInsets.all(8),
              child: pw.Text(
                'Date',
                style: pw.TextStyle(
                  fontSize: 11,
                  fontWeight: pw.FontWeight.bold,
                  color: PdfColors.white,
                ),
              ),
            ),
            pw.Padding(
              padding: const pw.EdgeInsets.all(8),
              child: pw.Text(
                'Mood Score',
                style: pw.TextStyle(
                  fontSize: 11,
                  fontWeight: pw.FontWeight.bold,
                  color: PdfColors.white,
                ),
              ),
            ),
            pw.Padding(
              padding: const pw.EdgeInsets.all(8),
              child: pw.Text(
                'Rating',
                style: pw.TextStyle(
                  fontSize: 11,
                  fontWeight: pw.FontWeight.bold,
                  color: PdfColors.white,
                ),
              ),
            ),
          ],
        ),
        ...moodTrend.map((data) {
          final dateFormat = DateFormat('MM/dd');
          final moodScore = data.moodScore.toDouble();
          return pw.TableRow(
            children: [
              pw.Padding(
                padding: const pw.EdgeInsets.all(8),
                child: pw.Text(
                  dateFormat.format(data.date),
                  style: pw.TextStyle(fontSize: 10),
                ),
              ),
              pw.Padding(
                padding: const pw.EdgeInsets.all(8),
                child: pw.Text(
                  data.moodScore.toStringAsFixed(1),
                  style: pw.TextStyle(fontSize: 10),
                ),
              ),
              pw.Padding(
                padding: const pw.EdgeInsets.all(8),
                child: pw.Text(
                  _getMoodRating(moodScore),
                  style: pw.TextStyle(
                    fontSize: 10,
                    color: _getMoodColor(moodScore),
                  ),
                ),
              ),
            ],
          );
        }),
      ],
    );
  }

  static PdfColor _lightenColor(PdfColor color, double factor) {
    // Simple implementation: just use a lighter shade by returning a pre-defined light color
    if (color == PdfColors.green) return PdfColors.green100;
    if (color == PdfColors.red) return PdfColors.red100;
    if (color == PdfColors.orange) return PdfColors.orange100;
    return PdfColors.grey100;
  }

  static pw.Widget _buildInfoBox(String label, String value, PdfColor color) {
    return pw.Container(
      padding: const pw.EdgeInsets.all(15),
      decoration: pw.BoxDecoration(
        color: _lightenColor(color, 0.9),
        borderRadius: pw.BorderRadius.circular(8),
        border: pw.Border.all(color: color, width: 1),
      ),
      child: pw.Column(
        children: [
          pw.Text(
            label,
            style: pw.TextStyle(
              fontSize: 10,
              color: PdfColor.fromHex('#666666'),
            ),
          ),
          pw.SizedBox(height: 5),
          pw.Text(
            value,
            style: pw.TextStyle(
              fontSize: 18,
              fontWeight: pw.FontWeight.bold,
              color: color,
            ),
          ),
        ],
      ),
    );
  }

  static pw.Widget _buildFooter(pw.Context context, PdfColor primaryColor) {
    return pw.Container(
      alignment: pw.Alignment.centerRight,
      margin: const pw.EdgeInsets.only(top: 10),
      child: pw.Row(
        mainAxisAlignment: pw.MainAxisAlignment.spaceBetween,
        children: [
          pw.Text(
            'This report is for informational purposes only and does not constitute medical advice.',
            style: pw.TextStyle(
              fontSize: 8,
              color: PdfColors.grey500,
              fontStyle: pw.FontStyle.italic,
            ),
          ),
          pw.Text(
            'Page ${context.pageNumber} of ${context.pagesCount}',
            style: pw.TextStyle(
              fontSize: 10,
              color: primaryColor,
            ),
          ),
        ],
      ),
    );
  }

  static String _formatEmotion(String emotion) {
    if (emotion == 'none') return 'No data yet';
    return emotion
        .replaceAll('express_', '')
        .replaceAll('_', ' ')
        .split(' ')
        .map((word) => word.isNotEmpty ? word[0].toUpperCase() + word.substring(1) : '')
        .join(' ');
  }

  static PdfColor _getMoodColor(double mood) {
    if (mood >= 7) return PdfColors.green;
    if (mood >= 5) return PdfColors.orange;
    return PdfColors.red;
  }

  static String _getMoodRating(double mood) {
    if (mood >= 8) return 'Excellent';
    if (mood >= 7) return 'Good';
    if (mood >= 5) return 'Moderate';
    if (mood >= 3) return 'Low';
    return 'Very Low';
  }

  static PdfColor _getTrendColor(String status) {
    final lowerStatus = status.toLowerCase();
    if (lowerStatus.contains('improving') || lowerStatus.contains('positive')) {
      return PdfColors.green;
    } else if (lowerStatus.contains('declining') || lowerStatus.contains('negative')) {
      return PdfColors.red;
    }
    return PdfColors.orange;
  }

  /// Share or print the PDF
  static Future<void> sharePdf(Uint8List pdfData, {String? filename}) async {
    await Printing.sharePdf(
      bytes: pdfData,
      filename: filename ?? 'mental_health_report.pdf',
    );
  }

  /// Print the PDF directly
  static Future<void> printPdf(Uint8List pdfData) async {
    await Printing.layoutPdf(
      onLayout: (PdfPageFormat format) async => pdfData,
    );
  }

  /// Save PDF to a file and return the path
  static Future<String?> savePdfToFile(Uint8List pdfData, String filename) async {
    // Use sharePdf as a fallback which allows saving
    await Printing.sharePdf(
      bytes: pdfData,
      filename: filename,
    );
    return filename;
  }
}
