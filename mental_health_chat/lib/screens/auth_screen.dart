import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../services/auth_service.dart';

class AuthScreen extends StatefulWidget {
  const AuthScreen({Key? key}) : super(key: key);

  @override
  State<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends State<AuthScreen> with SingleTickerProviderStateMixin {
  late TabController _tabController;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Welcome')),
      body: Column(
        children: [
          TabBar(
            controller: _tabController,
            tabs: const [Tab(text: 'Sign In'), Tab(text: 'Sign Up')],
            labelColor: Theme.of(context).primaryColor,
            indicatorColor: Theme.of(context).primaryColor,
          ),
          Expanded(
            child: TabBarView(
              controller: _tabController,
              children: [
                SignInForm(),
                SignUpForm(),
              ],
            ),
          )
        ],
      ),
    );
  }
}

class SignInForm extends StatefulWidget {
  @override
  State<SignInForm> createState() => _SignInFormState();
}

class _SignInFormState extends State<SignInForm> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  String? _error;

  @override
  Widget build(BuildContext context) {
    final auth = Provider.of<AuthProvider>(context);
    return Padding(
      padding: const EdgeInsets.all(16.0),
      child: Form(
        key: _formKey,
        child: Column(
          children: [
            TextFormField(
              controller: _emailController,
              decoration: const InputDecoration(labelText: 'Email'),
              validator: (v) => v != null && v.contains('@') ? null : 'Enter a valid email',
            ),
            TextFormField(
              controller: _passwordController,
              decoration: const InputDecoration(labelText: 'Password'),
              obscureText: true,
              validator: (v) => v != null && v.length >= 6 ? null : 'Password must be 6+ chars',
            ),
            const SizedBox(height: 12),
            if (_error != null) Text(_error!, style: const TextStyle(color: Colors.red)),
            ElevatedButton(
              onPressed: auth.loading ? null : () async {
                if (_formKey.currentState!.validate()) {
                  try {
                    await auth.signIn(_emailController.text.trim(), _passwordController.text.trim());
                  } catch (e) {
                    setState(() { _error = e.toString(); });
                  }
                }
              },
              child: auth.loading ? const CircularProgressIndicator() : const Text('Sign In'),
            ),
            TextButton(
              onPressed: () => _showForgotDialog(context),
              child: const Text('Forgot password?'),
            )
          ],
        ),
      ),
    );
  }

  void _showForgotDialog(BuildContext context) {
    final emailController = TextEditingController();
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Forgot password'),
        content: TextField(controller: emailController, decoration: const InputDecoration(labelText: 'Email')),
        actions: [
          TextButton(onPressed: () => Navigator.of(ctx).pop(), child: const Text('Cancel')),
          TextButton(onPressed: () async {
            try {
              await AuthService.forgotPassword(emailController.text.trim());
              Navigator.of(ctx).pop();
              ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('If email exists, reset sent')));
            } catch (e) {
              Navigator.of(ctx).pop();
              ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Error: $e')));
            }
          }, child: const Text('Send')),
        ],
      ),
    );
  }
}

class SignUpForm extends StatefulWidget {
  @override
  State<SignUpForm> createState() => _SignUpFormState();
}

class _SignUpFormState extends State<SignUpForm> {
  final _formKey = GlobalKey<FormState>();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmController = TextEditingController();
  final _nameController = TextEditingController();
  bool _consent = false;
  String? _error;

  @override
  Widget build(BuildContext context) {
    final auth = Provider.of<AuthProvider>(context);
    return Padding(
      padding: const EdgeInsets.all(16.0),
      child: Form(
        key: _formKey,
        child: SingleChildScrollView(
          child: Column(
            children: [
              TextFormField(controller: _nameController, decoration: const InputDecoration(labelText: 'Name')),
              TextFormField(controller: _emailController, decoration: const InputDecoration(labelText: 'Email'), validator: (v) => v != null && v.contains('@') ? null : 'Enter a valid email'),
              TextFormField(controller: _passwordController, decoration: const InputDecoration(labelText: 'Password'), obscureText: true, validator: (v) => v != null && v.length >= 6 ? null : 'Password must be 6+ chars'),
              TextFormField(controller: _confirmController, decoration: const InputDecoration(labelText: 'Confirm Password'), obscureText: true, validator: (v) => v == _passwordController.text ? null : 'Passwords do not match'),
              Row(children: [
                Checkbox(value: _consent, onChanged: (v) { setState(() { _consent = v ?? false; }); }),
                const Expanded(child: Text('I accept the terms and consent to data processing'))
              ]),
              if (_error != null) Text(_error!, style: const TextStyle(color: Colors.red)),
              ElevatedButton(onPressed: auth.loading ? null : () async {
                if (_formKey.currentState!.validate()) {
                  if (!_consent) { setState(() { _error = 'Consent is required'; }); return; }
                  try {
                    await auth.signUp(_emailController.text.trim(), _passwordController.text.trim(), _confirmController.text.trim(), name: _nameController.text.trim(), consent: _consent);
                  } catch (e) {
                    setState(() { _error = e.toString(); });
                  }
                }
              }, child: auth.loading ? const CircularProgressIndicator() : const Text('Sign Up'))
            ],
          ),
        ),
      ),
    );
  }
}
