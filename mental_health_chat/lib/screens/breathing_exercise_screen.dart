import 'package:flutter/material.dart';

class BreathingExerciseScreen extends StatefulWidget {
  const BreathingExerciseScreen({Key? key}) : super(key: key);

  @override
  State<BreathingExerciseScreen> createState() => _BreathingExerciseScreenState();
}

class _BreathingExerciseScreenState extends State<BreathingExerciseScreen>
    with TickerProviderStateMixin {
  late AnimationController _animationController;
  late Animation<double> _animation;
  int _currentStep = 0;
  int _cycleCount = 0;
  final int _totalCycles = 4;
  bool _isExerciseComplete = false;

  final List<Map<String, dynamic>> _steps = [
    {'instruction': 'Inhale deeply', 'duration': 4, 'color': Colors.blue},
    {'instruction': 'Hold your breath', 'duration': 4, 'color': Colors.green},
    {'instruction': 'Exhale slowly', 'duration': 4, 'color': Colors.red},
    {'instruction': 'Hold empty', 'duration': 4, 'color': Colors.orange},
  ];

  @override
  void initState() {
    super.initState();
    _startExercise();
  }

  void _startExercise() {
    _currentStep = 0;
    _cycleCount = 0;
    _isExerciseComplete = false;
    _startStep();
  }

  void _startStep() {
    if (_isExerciseComplete) return;

    final step = _steps[_currentStep];
    _animationController = AnimationController(
      duration: Duration(seconds: step['duration']),
      vsync: this,
    );

    _animation = Tween<double>(begin: 0.0, end: 1.0).animate(_animationController)
      ..addListener(() {
        setState(() {});
      })
      ..addStatusListener((status) {
        if (status == AnimationStatus.completed) {
          _nextStep();
        }
      });

    _animationController.forward();
  }

  void _nextStep() {
    _animationController.dispose();

    setState(() {
      _currentStep++;
      if (_currentStep >= _steps.length) {
        _currentStep = 0;
        _cycleCount++;
        if (_cycleCount >= _totalCycles) {
          _isExerciseComplete = true;
          _showCompletionDialog();
          return;
        }
      }
      _startStep();
    });
  }

  void _showCompletionDialog() {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        title: const Text('Breathing Exercise Complete'),
        content: const Text(
          'Great job! You have completed the breathing exercise. '
          'Take a moment to notice how you feel.',
        ),
        actions: [
          TextButton(
            onPressed: () {
              Navigator.of(context).pop(); // Close dialog
              Navigator.of(context).pop(); // Go back to chat
            },
            child: const Text('Continue Chatting'),
          ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    if (_animationController.isAnimating) {
      _animationController.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_isExerciseComplete) {
      return Scaffold(
        appBar: AppBar(
          title: const Text('Breathing Exercise'),
          backgroundColor: Colors.teal.shade700,
          foregroundColor: Colors.white,
          actions: [
            IconButton(
              icon: const Icon(Icons.close),
              onPressed: () {
                Navigator.of(context).pop();
              },
              tooltip: 'Return to Chat',
            ),
          ],
        ),
        body: const Center(
          child: Text('Exercise Complete!'),
        ),
      );
    }

    final step = _steps[_currentStep];
    final progress = _animationController.value;
    final remainingTime = ((1 - progress) * step['duration']).ceil();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Breathing Exercise'),
        backgroundColor: Colors.teal.shade700,
        foregroundColor: Colors.white,
        automaticallyImplyLeading: false, // Prevent back button
        actions: [
          IconButton(
            icon: const Icon(Icons.close),
            onPressed: () {
              _animationController.dispose();
              Navigator.of(context).pop();
            },
            tooltip: 'Return to Chat',
          ),
        ],
      ),
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [step['color'].withOpacity(0.3), step['color'].withOpacity(0.1)],
          ),
        ),
        child: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(
                'Cycle ${_cycleCount + 1} of $_totalCycles',
                style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w500),
              ),
              const SizedBox(height: 40),
              Container(
                width: 200,
                height: 200,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: step['color'].withOpacity(0.2),
                  border: Border.all(color: step['color'], width: 4),
                ),
                child: Center(
                  child: Text(
                    '$remainingTime',
                    style: TextStyle(
                      fontSize: 48,
                      fontWeight: FontWeight.bold,
                      color: step['color'],
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 40),
              Text(
                step['instruction'],
                style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w600),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 20),
              Text(
                'Follow the circle and breathe accordingly',
                style: TextStyle(fontSize: 16, color: Colors.grey.shade600),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 40),
              LinearProgressIndicator(
                value: progress,
                backgroundColor: Colors.grey.shade300,
                valueColor: AlwaysStoppedAnimation<Color>(step['color']),
              ),
            ],
          ),
        ),
      ),
    );
  }
}