import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../../core/models/profibuis_models.dart';

class AgentCharacterAvatar extends StatefulWidget {
  final AgentProfile agent;
  final double size;
  final bool animate;

  const AgentCharacterAvatar({
    super.key,
    required this.agent,
    this.size = 56,
    this.animate = true,
  });

  @override
  State<AgentCharacterAvatar> createState() => _AgentCharacterAvatarState();
}

class _AgentCharacterAvatarState extends State<AgentCharacterAvatar>
    with SingleTickerProviderStateMixin {
  late final AnimationController _ctrl;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 6),
    );
    if (widget.animate) {
      _ctrl.repeat();
    }
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final accent = widget.agent.accentColor;
    return SizedBox(
      width: widget.size,
      height: widget.size,
      child: AnimatedBuilder(
        animation: _ctrl,
        builder: (context, _) {
          return CustomPaint(
            painter: _AgentSigilPainter(
              avatarKey: widget.agent.avatarKey,
              accent: accent,
              phase: _ctrl.value * 2 * math.pi,
              isActive: widget.agent.isActive,
            ),
          );
        },
      ),
    );
  }
}

class _AgentSigilPainter extends CustomPainter {
  final String avatarKey;
  final Color accent;
  final double phase;
  final bool isActive;

  _AgentSigilPainter({
    required this.avatarKey,
    required this.accent,
    required this.phase,
    required this.isActive,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final c = Offset(size.width / 2, size.height / 2);
    final r = size.width * 0.45;

    // Outer ambient glow
    final bgPaint = Paint()
      ..shader = RadialGradient(
        colors: [accent.withValues(alpha: 0.35), accent.withValues(alpha: 0.04)],
      ).createShader(Rect.fromCircle(center: c, radius: r));
    canvas.drawCircle(c, r, bgPaint);

    // Orbital ring
    final ringPaint = Paint()
      ..color = accent.withValues(alpha: 0.55)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.6;
    canvas.drawCircle(c, r * 0.88, ringPaint);

    // Orbiting node
    final orb = Offset(
      c.dx + math.cos(phase) * (r * 0.88),
      c.dy + math.sin(phase) * (r * 0.88),
    );
    canvas.drawCircle(orb, 3.0, Paint()..color = Colors.white);

    // Distinct sigil per character
    final sigil = Paint()
      ..color = Colors.white
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.0
      ..strokeCap = StrokeCap.round;

    switch (avatarKey) {
      case 'morph':
        // Hexagon morphing core
        final path = Path();
        for (int i = 0; i < 6; i++) {
          final a = (i * math.pi / 3) + phase * 0.25;
          final pt = Offset(c.dx + math.cos(a) * r * 0.46, c.dy + math.sin(a) * r * 0.46);
          if (i == 0) path.moveTo(pt.dx, pt.dy); else path.lineTo(pt.dx, pt.dy);
        }
        path.close();
        canvas.drawPath(path, sigil);
        break;
      case 'aegis':
        // Shield sigil
        final path = Path()
          ..moveTo(c.dx, c.dy - r * 0.48)
          ..lineTo(c.dx + r * 0.42, c.dy - r * 0.22)
          ..lineTo(c.dx + r * 0.3, c.dy + r * 0.28)
          ..lineTo(c.dx, c.dy + r * 0.48)
          ..lineTo(c.dx - r * 0.3, c.dy + r * 0.28)
          ..lineTo(c.dx - r * 0.42, c.dy - r * 0.22)
          ..close();
        canvas.drawPath(path, sigil);
        break;
      case 'concierge':
        // Dual voice/wave arcs
        canvas.drawArc(Rect.fromCircle(center: c, radius: r * 0.42), -0.8, 1.6, false, sigil);
        canvas.drawArc(Rect.fromCircle(center: c, radius: r * 0.42), 2.34, 1.6, false, sigil);
        canvas.drawCircle(c, r * 0.14, Paint()..color = accent);
        break;
      case 'scout':
        // Radar crosshairs
        canvas.drawCircle(c, r * 0.42, sigil);
        canvas.drawLine(Offset(c.dx - r * 0.5, c.dy), Offset(c.dx + r * 0.5, c.dy), sigil);
        canvas.drawLine(Offset(c.dx, c.dy - r * 0.5), Offset(c.dx, c.dy + r * 0.5), sigil);
        break;
      case 'analyst':
        // Rising bars
        for (int i = -1; i <= 1; i++) {
          final h = (i + 2) * r * 0.22;
          canvas.drawLine(
            Offset(c.dx + i * r * 0.25, c.dy + r * 0.35),
            Offset(c.dx + i * r * 0.25, c.dy + r * 0.35 - h),
            sigil,
          );
        }
        break;
      default:
        // Diamond neural star
        final path = Path()
          ..moveTo(c.dx, c.dy - r * 0.48)
          ..lineTo(c.dx + r * 0.42, c.dy)
          ..lineTo(c.dx, c.dy + r * 0.48)
          ..lineTo(c.dx - r * 0.42, c.dy)
          ..close();
        canvas.drawPath(path, sigil);
        canvas.drawCircle(c, r * 0.12, Paint()..color = Colors.white);
    }

    // Active green indicator dot
    if (isActive) {
      canvas.drawCircle(
        Offset(size.width * 0.82, size.height * 0.18),
        size.width * 0.08,
        Paint()..color = const Color(0xFF34D399),
      );
    }
  }

  @override
  bool shouldRepaint(covariant _AgentSigilPainter oldDelegate) =>
      oldDelegate.phase != phase || oldDelegate.avatarKey != avatarKey;
}
