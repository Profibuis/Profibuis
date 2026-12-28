import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../../core/services/profibuis_service.dart';
import '../../core/theme/profibuis_theme.dart';

class AuthPage extends StatefulWidget {
  final bool isSignUp;
  const AuthPage({super.key, required this.isSignUp});

  @override
  State<AuthPage> createState() => _AuthPageState();
}

class _AuthPageState extends State<AuthPage> {
  final _nameCtrl = TextEditingController();
  final _emailCtrl = TextEditingController();
  final _passCtrl = TextEditingController();
  bool _busy = false;
  String? _message;
  bool _isError = false;

  Future<void> _submit() async {
    setState(() {
      _busy = true;
      _message = null;
      _isError = false;
    });
    try {
      if (widget.isSignUp) {
        final res = await ProfibuisService.instance.signUp(
          email: _emailCtrl.text,
          password: _passCtrl.text,
          fullName: _nameCtrl.text.isEmpty ? 'Profibuis User' : _nameCtrl.text,
        );
        if (!mounted) return;
        if (res.session != null) {
          context.go('/dashboard');
        } else {
          setState(() {
            _message = 'Account created! Check your email to verify, then sign in.';
          });
        }
      } else {
        await ProfibuisService.instance.signIn(_emailCtrl.text, _passCtrl.text);
        if (!mounted) return;
        context.go('/dashboard');
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _isError = true;
          _message = e.toString();
        });
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _forgotPassword() async {
    if (_emailCtrl.text.trim().isEmpty) {
      setState(() {
        _isError = true;
        _message = 'Enter your email address first to receive a password reset link.';
      });
      return;
    }
    try {
      await ProfibuisService.instance.resetPassword(_emailCtrl.text);
      setState(() {
        _isError = false;
        _message = 'If an account exists for that email, a password reset link has been sent.';
      });
    } catch (e) {
      setState(() {
        _isError = true;
        _message = e.toString();
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 460),
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Card(
              child: Padding(
                padding: const EdgeInsets.all(28),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          widget.isSignUp ? 'Create Profibuis Account' : 'Sign in to Profibuis',
                          style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800),
                        ),
                        IconButton(
                          onPressed: () => context.go('/'),
                          icon: const Icon(Icons.close_rounded),
                        ),
                      ],
                    ),
                    const SizedBox(height: 6),
                    const Text('Secured by Supabase Auth & PostgreSQL Row Level Security.'),
                    const SizedBox(height: 20),
                    if (widget.isSignUp) ...[
                      TextField(
                        controller: _nameCtrl,
                        decoration: const InputDecoration(labelText: 'Full Name'),
                      ),
                      const SizedBox(height: 12),
                    ],
                    TextField(
                      controller: _emailCtrl,
                      keyboardType: TextInputType.emailAddress,
                      decoration: const InputDecoration(labelText: 'Work Email'),
                    ),
                    const SizedBox(height: 12),
                    TextField(
                      controller: _passCtrl,
                      obscureText: true,
                      decoration: const InputDecoration(labelText: 'Password (min 6 chars)'),
                      onSubmitted: (_) => _submit(),
                    ),
                    if (_message != null) ...[
                      const SizedBox(height: 12),
                      Text(
                        _message!,
                        style: TextStyle(
                          color: _isError ? ProfibuisColors.rose : ProfibuisColors.cyan,
                          fontSize: 13,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ],
                    const SizedBox(height: 18),
                    FilledButton(
                      onPressed: _busy ? null : _submit,
                      style: FilledButton.styleFrom(
                        backgroundColor: ProfibuisColors.violet,
                        padding: const EdgeInsets.symmetric(vertical: 15),
                      ),
                      child: Text(_busy ? 'Please wait...' : (widget.isSignUp ? 'Create Account' : 'Sign in')),
                    ),
                    const SizedBox(height: 12),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        TextButton(
                          onPressed: _forgotPassword,
                          child: const Text('Forgot password?'),
                        ),
                        TextButton(
                          onPressed: () => context.go(widget.isSignUp ? '/login' : '/signup'),
                          child: Text(widget.isSignUp ? 'Already have an account?' : 'Create account'),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
