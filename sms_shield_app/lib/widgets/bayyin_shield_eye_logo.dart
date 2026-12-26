import 'dart:math' as math;
import 'package:flutter/material.dart';

/// Custom BAYYIN Security Shield & Optical Eye Emblem
/// Styled in Matte Obsidian Carbon & Authenticated Emerald (zero blue, zero purple).
class BayyinShieldEyeLogo extends StatefulWidget {
  final double size;
  final bool showOrbits;
  final bool animated;

  const BayyinShieldEyeLogo({
    super.key,
    this.size = 48,
    this.showOrbits = false,
    this.animated = false,
  });

  @override
  State<BayyinShieldEyeLogo> createState() => _BayyinShieldEyeLogoState();
}

class _BayyinShieldEyeLogoState extends State<BayyinShieldEyeLogo>
    with SingleTickerProviderStateMixin {
  late final AnimationController _ctrl;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 4),
    );
    if (widget.animated) {
      _ctrl.repeat(reverse: true);
    }
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final width = widget.showOrbits ? widget.size * 2.15 : widget.size;
    final height = widget.showOrbits ? widget.size * 1.35 : widget.size;

    if (!widget.animated) {
      return SizedBox(
        width: width,
        height: height,
        child: CustomPaint(
          painter: _BayyinShieldEyePainter(
            showOrbits: widget.showOrbits,
            pulse: 0.5,
          ),
        ),
      );
    }

    return AnimatedBuilder(
      animation: _ctrl,
      builder: (_, _) => SizedBox(
        width: width,
        height: height,
        child: CustomPaint(
          painter: _BayyinShieldEyePainter(
            showOrbits: widget.showOrbits,
            pulse: _ctrl.value,
          ),
        ),
      ),
    );
  }
}

class _BayyinShieldEyePainter extends CustomPainter {
  final bool showOrbits;
  final double pulse;

  _BayyinShieldEyePainter({
    required this.showOrbits,
    required this.pulse,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final cx = size.width / 2;
    final cy = size.height / 2;
    final s = showOrbits ? size.height * 0.78 : math.min(size.width, size.height);

    // Subtle radial Security Emerald backlight
    final glowPaint = Paint()
      ..shader = RadialGradient(
        colors: [
          Color.fromRGBO(16, 185, 129, 0.28 + 0.12 * pulse),
          const Color.fromRGBO(5, 150, 105, 0.12),
          Colors.transparent,
        ],
        stops: const [0.0, 0.48, 1.0],
      ).createShader(
        Rect.fromCircle(center: Offset(cx, cy), radius: s * (showOrbits ? 1.05 : 0.72)),
      );
    canvas.drawCircle(Offset(cx, cy), s * (showOrbits ? 1.05 : 0.72), glowPaint);

    // Optional twin emerald + warm gold orbit rings behind shield (Hero section)
    if (showOrbits) {
      final orbit1 = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.6
        ..color = Color.fromRGBO(52, 211, 153, 0.42 + 0.18 * pulse);

      canvas.save();
      canvas.translate(cx, cy + s * 0.04);
      canvas.rotate(-0.12);
      canvas.drawOval(
        Rect.fromCenter(center: Offset.zero, width: s * 1.92, height: s * 0.54),
        orbit1,
      );
      canvas.restore();

      final orbit2 = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.1
        ..color = const Color.fromRGBO(212, 160, 55, 0.30);

      canvas.save();
      canvas.translate(cx, cy + s * 0.06);
      canvas.rotate(0.08);
      canvas.drawOval(
        Rect.fromCenter(center: Offset.zero, width: s * 1.66, height: s * 0.42),
        orbit2,
      );
      canvas.restore();
    }

    // Shield Geometry
    final shieldPath = Path();
    final topY = cy - s * 0.46;
    final shoulderY = cy - s * 0.30;
    final midY = cy + s * 0.08;
    final bottomY = cy + s * 0.47;
    final halfW = s * 0.41;

    shieldPath.moveTo(cx, topY);
    shieldPath.cubicTo(
      cx + halfW * 0.35,
      topY + s * 0.08,
      cx + halfW * 0.78,
      shoulderY - s * 0.03,
      cx + halfW,
      shoulderY,
    );
    shieldPath.cubicTo(
      cx + halfW * 0.98,
      midY,
      cx + halfW * 0.62,
      bottomY - s * 0.12,
      cx,
      bottomY,
    );
    shieldPath.cubicTo(
      cx - halfW * 0.62,
      bottomY - s * 0.12,
      cx - halfW * 0.98,
      midY,
      cx - halfW,
      shoulderY,
    );
    shieldPath.cubicTo(
      cx - halfW * 0.78,
      shoulderY - s * 0.03,
      cx - halfW * 0.35,
      topY + s * 0.08,
      cx,
      topY,
    );
    shieldPath.close();

    // Matte Dark Jade-Charcoal Shield Fill
    final fillPaint = Paint()
      ..shader = const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [
          Color(0xFF0E2920),
          Color(0xFF0A1411),
          Color(0xFF0C221A),
        ],
      ).createShader(Rect.fromLTWH(cx - halfW, topY, halfW * 2, bottomY - topY));
    canvas.drawPath(shieldPath, fillPaint);

    // Shield outer luminous emerald rim
    final rimGlow = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = s * 0.075
      ..strokeJoin = StrokeJoin.round
      ..color = const Color(0xFF10B981).withValues(alpha: 0.25)
      ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 6);
    canvas.drawPath(shieldPath, rimGlow);

    final rimPaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = math.max(2.0, s * 0.052)
      ..strokeJoin = StrokeJoin.round
      ..shader = const LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [Color(0xFFA7F3D0), Color(0xFF34D399), Color(0xFF059669)],
      ).createShader(Rect.fromLTWH(cx - halfW, topY, halfW * 2, bottomY - topY));
    canvas.drawPath(shieldPath, rimPaint);

    // Inner eye contour ("See Through Every Message")
    final eyeW = s * 0.26;
    final eyeH = s * 0.145;
    final eyeY = cy - s * 0.02;

    final eyePath = Path()
      ..moveTo(cx - eyeW, eyeY)
      ..quadraticBezierTo(cx, eyeY - eyeH * 1.45, cx + eyeW, eyeY)
      ..quadraticBezierTo(cx, eyeY + eyeH * 1.45, cx - eyeW, eyeY)
      ..close();

    final eyeStroke = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = math.max(1.8, s * 0.036)
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round
      ..color = const Color(0xFFD1FAE5);
    canvas.drawPath(eyePath, eyeStroke);

    // Iris ring + crisp glowing pupil
    final irisPaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = math.max(1.4, s * 0.026)
      ..color = const Color(0xFF34D399);
    canvas.drawCircle(Offset(cx, eyeY), s * 0.082, irisPaint);

    final pupilPaint = Paint()..color = const Color(0xFFECFDF5);
    canvas.drawCircle(Offset(cx, eyeY), s * 0.036, pupilPaint);
  }

  @override
  bool shouldRepaint(covariant _BayyinShieldEyePainter old) =>
      old.pulse != pulse || old.showOrbits != showOrbits;
}
