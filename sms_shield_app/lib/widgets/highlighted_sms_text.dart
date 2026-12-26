import 'package:flutter/material.dart';
import '../models/sms_models.dart';
import '../theme/app_theme.dart';

/// Displays SMS body with Lab 2 danger spans highlighted in Bayyin Precision Crimson
/// and a calm, factual Link-Lock notice when suspicious URLs are isolated.
class HighlightedSmsText extends StatelessWidget {
  final String body;
  final List<HighlightedSpan> spans;
  final bool disableLinks;
  final List<String> suspiciousUrls;

  const HighlightedSmsText({
    super.key,
    required this.body,
    required this.spans,
    required this.disableLinks,
    required this.suspiciousUrls,
  });

  @override
  Widget build(BuildContext context) {
    final sorted = List<HighlightedSpan>.from(spans)
      ..sort((a, b) => a.start.compareTo(b.start));

    final dangerBg = AppTheme.dangerContainer(context);
    final dangerFg = AppTheme.onDangerContainer(context);

    final children = <InlineSpan>[];
    int cursor = 0;

    for (final sp in sorted) {
      final s = sp.start.clamp(0, body.length);
      final e = sp.end.clamp(0, body.length);
      if (s < cursor || e <= s) continue;

      if (s > cursor) {
        children.add(TextSpan(text: body.substring(cursor, s)));
      }

      final isUrl = sp.type == 'suspicious_url';
      final isHigh = sp.severity == 'high';

      children.add(
        TextSpan(
          text: body.substring(s, e),
          style: TextStyle(
            color: isHigh ? dangerFg : BayyinPalette.onCautionContainer,
            backgroundColor: isHigh ? dangerBg : BayyinPalette.cautionContainer,
            fontWeight: FontWeight.w700,
            decoration: isUrl && disableLinks
                ? TextDecoration.lineThrough
                : TextDecoration.none,
            decorationColor: BayyinPalette.accent,
          ),
        ),
      );
      cursor = e;
    }

    if (cursor < body.length) {
      children.add(TextSpan(text: body.substring(cursor)));
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SelectableText.rich(
          TextSpan(
            style: TextStyle(
              fontSize: 15,
              height: 1.75,
              color: AppTheme.onSurface(context),
            ),
            children: children.isEmpty ? [TextSpan(text: body)] : children,
          ),
        ),
        if (disableLinks && suspiciousUrls.isNotEmpty) ...[
          const SizedBox(height: 12),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
            decoration: BoxDecoration(
              color: dangerBg,
              borderRadius: BorderRadius.circular(12),
            ),
            child: Row(
              children: [
                Icon(Icons.link_off_rounded, color: dangerFg, size: 18),
                const SizedBox(width: 8),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'تم عزل الرابط المشبوه تلقائياً لمنع فتحه بالخطأ',
                        style: TextStyle(
                          fontSize: 12,
                          color: dangerFg,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Directionality(
                        textDirection: TextDirection.ltr,
                        child: Text(
                          suspiciousUrls.first,
                          style: AppTheme.monoStyle(
                            context,
                            fontSize: 11.5,
                            color: dangerFg,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }
}
