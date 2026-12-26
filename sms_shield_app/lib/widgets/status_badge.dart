import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class StatusBadge extends StatelessWidget {
  final String status;
  final int? riskScore;
  final bool compact;

  const StatusBadge({
    super.key,
    required this.status,
    this.riskScore,
    this.compact = false,
  });

  @override
  Widget build(BuildContext context) {
    final bg = AppTheme.statusContainerColor(context, status);
    final fg = AppTheme.statusOnContainerColor(context, status);
    final icon = AppTheme.iconForStatus(status);
    final baseLabel = AppTheme.labelForStatus(status);

    String text = baseLabel;
    if (riskScore != null && status == 'SCAM') {
      text = 'خطر $riskScore%';
    } else if (riskScore != null && status == 'SUSPICIOUS') {
      text = 'مشبوه $riskScore%';
    }

    return Container(
      padding: EdgeInsets.symmetric(
        horizontal: compact ? 10 : 12,
        vertical: compact ? 4 : 5,
      ),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (status != 'SAFE') ...[
            Icon(icon, size: compact ? 14 : 15, color: fg),
            const SizedBox(width: 5),
          ],
          Text(
            text,
            style: TextStyle(
              color: fg,
              fontSize: compact ? 11.5 : 12,
              fontWeight: FontWeight.w700,
              fontFeatures: const [FontFeature.tabularFigures()],
            ),
          ),
        ],
      ),
    );
  }
}
