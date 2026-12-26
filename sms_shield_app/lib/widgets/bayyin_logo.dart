import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

/// Custom Bayyin (بَيِّن) Geometric Optical-Prism Brand Mark
/// Matches the exact SVG geometry from Stitch (`01. Splash Screen` & App Headers).
class BayyinLogo extends StatefulWidget {
  final double size;
  final bool compact;
  final bool animated;

  const BayyinLogo({
    super.key,
    this.size = 32,
    this.compact = false,
    this.animated = false,
  });

  @override
  State<BayyinLogo> createState() => _BayyinLogoState();
}

class _BayyinLogoState extends State<BayyinLogo>
    with SingleTickerProviderStateMixin {
  late final AnimationController _pulseCtrl;

  @override
  void initState() {
    super.initState();
    _pulseCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 2200),
    );
    if (widget.animated) {
      _pulseCtrl.repeat(reverse: true);
    }
  }

  @override
  void dispose() {
    _pulseCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final strokeColor = AppTheme.onSurface(context);
    final innerStrokeColor = AppTheme.onSurfaceVariant(context);

    if (!widget.animated) {
      return SizedBox(
        width: widget.size,
        height: widget.size,
        child: CustomPaint(
          painter: _BayyinPrismPainter(
            strokeColor: strokeColor,
            innerColor: innerStrokeColor,
            compact: widget.compact,
            signalProgress: 1.0,
          ),
        ),
      );
    }

    return AnimatedBuilder(
      animation: _pulseCtrl,
      builder: (_, _) {
        return SizedBox(
          width: widget.size,
          height: widget.size,
          child: CustomPaint(
            painter: _BayyinPrismPainter(
              strokeColor: strokeColor,
              innerColor: innerStrokeColor,
              compact: widget.compact,
              signalProgress: 0.45 + 0.55 * _pulseCtrl.value,
            ),
          ),
        );
      },
    );
  }
}

class _BayyinPrismPainter extends CustomPainter {
  final Color strokeColor;
  final Color innerColor;
  final bool compact;
  final double signalProgress;

  _BayyinPrismPainter({
    required this.strokeColor,
    required this.innerColor,
    required this.compact,
    required this.signalProgress,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final sx = size.width / 80.0;
    final sy = size.height / 80.0;

    // Outer optical diamond prism: M40 10 L66 40 L40 70 L14 40 Z
    final outer = Path()
      ..moveTo(40 * sx, 10 * sy)
      ..lineTo(66 * sx, 40 * sy)
      ..lineTo(40 * sx, 70 * sy)
      ..lineTo(14 * sx, 40 * sy)
      ..close();

    final outerPaint = Paint()
      ..color = strokeColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = (compact ? 4.8 : 2.6) * sx
      ..strokeJoin = StrokeJoin.round;

    canvas.drawPath(outer, outerPaint);

    if (!compact) {
      // Inner refraction facet: M40 18 L58 40 L40 62
      final inner = Path()
        ..moveTo(40 * sx, 18 * sy)
        ..lineTo(58 * sx, 40 * sy)
        ..lineTo(40 * sx, 62 * sy);

      final innerPaint = Paint()
        ..color = innerColor.withValues(alpha: 0.5)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.6 * sx
        ..strokeCap = StrokeCap.round
        ..strokeJoin = StrokeJoin.round;

      canvas.drawPath(inner, innerPaint);

      // Surgical Crimson Optical Signal Beam: (22, 40) -> (58, 40)
      final halfSpan = 18.0 * (0.82 + 0.18 * signalProgress);
      final beamPaint = Paint()
        ..color = BayyinPalette.accent.withValues(alpha: signalProgress)
        ..strokeWidth = 2.6 * sx
        ..strokeCap = StrokeCap.round;

      canvas.drawLine(
        Offset((40 - halfSpan) * sx, 40 * sy),
        Offset((40 + halfSpan) * sx, 40 * sy),
        beamPaint,
      );
    }

    // Center focal crimson dot
    final dotPaint = Paint()..color = BayyinPalette.accent;
    canvas.drawCircle(
      Offset(40 * sx, 40 * sy),
      (compact ? 6.5 : 3.8) * sx,
      dotPaint,
    );
  }

  @override
  bool shouldRepaint(covariant _BayyinPrismPainter old) =>
      old.strokeColor != strokeColor ||
      old.signalProgress != signalProgress ||
      old.compact != compact;
}
