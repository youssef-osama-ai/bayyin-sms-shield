import 'dart:math' as math;
import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class RiskGauge extends StatelessWidget {
  final int riskScore;
  final String status;
  final double size;

  const RiskGauge({
    super.key,
    required this.riskScore,
    required this.status,
    this.size = 98,
  });

  @override
  Widget build(BuildContext context) {
    final color = AppTheme.statusColor(context, status);
    final track = AppTheme.surfaceHigh(context);
    final fraction = (riskScore.clamp(0, 100)) / 100.0;

    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(
        painter: _GaugePainter(fraction: fraction, color: color, track: track),
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Directionality(
                textDirection: TextDirection.ltr,
                child: Text(
                  '$riskScore%',
                  style: AppTheme.monoStyle(
                    context,
                    fontSize: size * 0.22,
                    fontWeight: FontWeight.w700,
                    color: color,
                  ),
                ),
              ),
              Text(
                'الخطورة',
                style: TextStyle(
                  fontSize: size * 0.11,
                  color: AppTheme.onSurfaceVariant(context),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _GaugePainter extends CustomPainter {
  final double fraction;
  final Color color;
  final Color track;

  _GaugePainter({
    required this.fraction,
    required this.color,
    required this.track,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = (math.min(size.width, size.height) / 2) - 8;
    const startAngle = math.pi * 0.75;
    const totalSweep = math.pi * 1.5;

    final trackPaint = Paint()
      ..color = track
      ..style = PaintingStyle.stroke
      ..strokeWidth = 7.5
      ..strokeCap = StrokeCap.round;

    final activePaint = Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeWidth = 7.5
      ..strokeCap = StrokeCap.round;

    final rect = Rect.fromCircle(center: center, radius: radius);
    canvas.drawArc(rect, startAngle, totalSweep, false, trackPaint);
    canvas.drawArc(
      rect,
      startAngle,
      totalSweep * fraction.clamp(0.02, 1.0),
      false,
      activePaint,
    );
  }

  @override
  bool shouldRepaint(covariant _GaugePainter old) =>
      old.fraction != fraction || old.color != color || old.track != track;
}
