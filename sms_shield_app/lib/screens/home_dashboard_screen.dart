import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../models/sms_models.dart';
import '../services/sms_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/bayyin_shield_eye_logo.dart';
import 'inbox_screen.dart';
import 'message_detail_screen.dart';

/// BAYYIN Main Home Dashboard — Obsidian Vault & Security Emerald Brand Identity
/// (100% Zero Blue, Zero Purple: Matte Carbon + Security Emerald + Champagne Gold + Precision Crimson)
class HomeDashboardScreen extends StatelessWidget {
  final SmsController controller;
  final VoidCallback onOpenSettings;
  final VoidCallback onOpenScanner;

  const HomeDashboardScreen({
    super.key,
    required this.controller,
    required this.onOpenSettings,
    required this.onOpenScanner,
  });

  // Brand Tokens (Obsidian Carbon + Emerald + Champagne Gold + Terracotta + Crimson)
  static const Color _bgObsidian = Color(0xFF0B0D0C);
  static const Color _bgForest = Color(0xFF101714);
  static const Color _cardSurface = Color(0xFF141916);
  static const Color _cardDeep = Color(0xFF0F1311);
  static const Color _emerald = Color(0xFF10B981);
  static const Color _mint = Color(0xFF34D399);
  static const Color _gold = Color(0xFFE5A93B);
  static const Color _terracotta = Color(0xFFEA580C);
  static const Color _crimson = Color(0xFFF43F5E);
  static const Color _ivory = Color(0xFFF4F4F0);
  static const Color _stone = Color(0xFF9CA39E);

  void _openFilteredInbox(BuildContext context, String filter) {
    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => Directionality(
          textDirection: TextDirection.rtl,
          child: InboxScreen(
            controller: controller,
            initialFilter: filter,
            showBackButton: true,
          ),
        ),
      ),
    );
  }

  String _formatRelativeTime(DateTime dt) {
    final diff = DateTime.now().difference(dt);
    if (diff.inMinutes < 5) return 'الآن';
    if (diff.inMinutes < 60) return 'منذ ${diff.inMinutes} دقيقة';
    if (diff.inHours < 24) return 'منذ ${diff.inHours} ساعة';
    return 'أمس';
  }

  SmsMessageItem? _pickFeaturedMessage() {
    if (controller.messages.isEmpty) return null;
    for (final m in controller.messages) {
      if (!m.isUserVerifiedSafe && m.analysis.status == 'SCAM') {
        return m;
      }
    }
    return controller.messages.first;
  }

  @override
  Widget build(BuildContext context) {
    final c = controller;
    final total = c.messages.length;
    final suspicious = c.suspiciousCount;
    final safe = c.safeCount;
    final blocked = c.scamCount;
    final featured = _pickFeaturedMessage();
    final isOnline = c.api.isServerOnline;

    return Scaffold(
      backgroundColor: _bgObsidian,
      body: Stack(
        children: [
          // Matte Obsidian Carbon + Subtle Deep Forest-Emerald Atmospheric Gradient
          const Positioned.fill(
            child: DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    Color(0xFF0A0D0C),
                    _bgForest,
                    Color(0xFF0D110F),
                    Color(0xFF090B0A),
                  ],
                  stops: [0.0, 0.26, 0.62, 1.0],
                ),
              ),
            ),
          ),
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            height: 310,
            child: IgnorePointer(
              child: CustomPaint(painter: _HeroVaultGridPainter()),
            ),
          ),

          SafeArea(
            bottom: false,
            child: RefreshIndicator(
              color: _mint,
              backgroundColor: _cardSurface,
              onRefresh: c.rescanInbox,
              child: SingleChildScrollView(
                physics: const AlwaysScrollableScrollPhysics(),
                padding: const EdgeInsets.fromLTRB(18, 12, 18, 108),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    // 1. TOP HEADER BAR: Active Pill (Right) | BAYYIN Brand (Center) | Settings (Left)
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        InkWell(
                          onTap: () => c.api.checkHealth().then((_) => c.rescanInbox()),
                          borderRadius: BorderRadius.circular(999),
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 13,
                              vertical: 7,
                            ),
                            decoration: BoxDecoration(
                              color: isOnline
                                  ? const Color(0xFF09291E)
                                  : const Color(0xFF2B200B),
                              borderRadius: BorderRadius.circular(999),
                              border: Border.all(
                                color: isOnline
                                    ? _emerald.withValues(alpha: 0.65)
                                    : _gold.withValues(alpha: 0.65),
                              ),
                            ),
                            child: Directionality(
                              textDirection: TextDirection.ltr,
                              child: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  Container(
                                    width: 8,
                                    height: 8,
                                    decoration: BoxDecoration(
                                      color: isOnline ? _emerald : _gold,
                                      shape: BoxShape.circle,
                                    ),
                                  ),
                                  const SizedBox(width: 6),
                                  Text(
                                    isOnline ? 'Active' : 'Local',
                                    style: GoogleFonts.inter(
                                      fontSize: 12.5,
                                      fontWeight: FontWeight.w600,
                                      color: isOnline ? _mint : _gold,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),

                        // Center Brand Wordmark with Emerald Official Logo
                        Directionality(
                          textDirection: TextDirection.ltr,
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              ClipRRect(
                                borderRadius: BorderRadius.circular(10),
                                child: Image.asset(
                                  'assets/icon/bayyin_logo_squircle.png',
                                  width: 38,
                                  height: 38,
                                  fit: BoxFit.cover,
                                ),
                              ),
                              const SizedBox(width: 8),
                              Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    'BAYYIN',
                                    style: GoogleFonts.inter(
                                      fontSize: 21,
                                      fontWeight: FontWeight.w900,
                                      fontStyle: FontStyle.italic,
                                      letterSpacing: 1.0,
                                      color: _ivory,
                                      height: 1.05,
                                    ),
                                  ),
                                  Text(
                                    'See Through Every Message.',
                                    style: GoogleFonts.inter(
                                      fontSize: 9.5,
                                      fontWeight: FontWeight.w500,
                                      color: _mint,
                                      height: 1.25,
                                    ),
                                  ),
                                ],
                              ),
                            ],
                          ),
                        ),

                        // Settings Gear Button
                        InkWell(
                          onTap: onOpenSettings,
                          borderRadius: BorderRadius.circular(14),
                          child: Container(
                            width: 40,
                            height: 40,
                            decoration: BoxDecoration(
                              color: _cardSurface,
                              borderRadius: BorderRadius.circular(14),
                              border: Border.all(
                                color: _emerald.withValues(alpha: 0.25),
                              ),
                            ),
                            child: const Icon(
                              Icons.settings_outlined,
                              color: Color(0xFFD1FAE5),
                              size: 21,
                            ),
                          ),
                        ),
                      ],
                    ),

                    const SizedBox(height: 14),

                    // 2. HERO EMERALD SHIELD CENTERPIECE
                    const Center(
                      child: BayyinShieldEyeLogo(
                        size: 98,
                        showOrbits: true,
                        animated: true,
                      ),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      'أمانك يبدأ من هنا',
                      textAlign: TextAlign.center,
                      style: GoogleFonts.notoKufiArabic(
                        fontSize: 23,
                        fontWeight: FontWeight.w700,
                        color: _ivory,
                        height: 1.3,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      'تم تفعيل الحماية بنجاح، سيتم فحص كل الرسائل تلقائياً',
                      textAlign: TextAlign.center,
                      style: GoogleFonts.notoSansArabic(
                        fontSize: 12.5,
                        color: _stone,
                      ),
                    ),

                    const SizedBox(height: 18),

                    // 3. 4-COLUMN LIVE STATS BAR (Matte Charcoal + Emerald/Gold/Crimson Icons)
                    Container(
                      padding: const EdgeInsets.symmetric(
                        vertical: 14,
                        horizontal: 8,
                      ),
                      decoration: BoxDecoration(
                        gradient: const LinearGradient(
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                          colors: [
                            Color(0xFF171E1A),
                            _cardDeep,
                          ],
                        ),
                        borderRadius: BorderRadius.circular(18),
                        border: Border.all(
                          color: _emerald.withValues(alpha: 0.22),
                        ),
                      ),
                      child: Row(
                        children: [
                          _StatColumn(
                            icon: Icons.chat_bubble_rounded,
                            iconColor: _gold,
                            count: '$total',
                            label: 'إجمالي الرسائل',
                            onTap: () => _openFilteredInbox(context, 'ALL'),
                          ),
                          _StatDivider(),
                          _StatColumn(
                            icon: Icons.warning_rounded,
                            iconColor: _terracotta,
                            count: '$suspicious',
                            label: 'رسالة مشتبه بها',
                            onTap: () => _openFilteredInbox(context, 'SUSPICIOUS'),
                          ),
                          _StatDivider(),
                          _StatColumn(
                            icon: Icons.mark_email_read_rounded,
                            iconColor: _emerald,
                            count: '$safe',
                            label: 'رسالة آمنة',
                            onTap: () => _openFilteredInbox(context, 'PERSONAL'),
                          ),
                          _StatDivider(),
                          _StatColumn(
                            icon: Icons.gpp_bad_rounded,
                            iconColor: _crimson,
                            count: '$blocked',
                            label: 'تهديدات محجوبة',
                            onTap: () => _openFilteredInbox(context, 'BLOCKED'),
                          ),
                        ],
                      ),
                    ),

                    const SizedBox(height: 20),

                    // 4. INBOX SECTION HEADER
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Row(
                          children: [
                            Container(
                              width: 28,
                              height: 28,
                              decoration: BoxDecoration(
                                color: _emerald.withValues(alpha: 0.18),
                                borderRadius: BorderRadius.circular(8),
                              ),
                              child: const Icon(
                                Icons.inbox_rounded,
                                size: 17,
                                color: _mint,
                              ),
                            ),
                            const SizedBox(width: 8),
                            Text(
                              'صندوق الرسائل',
                              style: GoogleFonts.notoKufiArabic(
                                fontSize: 15.5,
                                fontWeight: FontWeight.w700,
                                color: _ivory,
                              ),
                            ),
                          ],
                        ),
                        TextButton(
                          onPressed: () => _openFilteredInbox(context, 'ALL'),
                          style: TextButton.styleFrom(
                            foregroundColor: _mint,
                            padding: const EdgeInsets.symmetric(horizontal: 10),
                          ),
                          child: const Text(
                            'عرض الكل',
                            style: TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),

                    // 2x2 CATEGORY CARDS GRID (Champagne Gold OTP | Emerald Safe | Crimson Scam | Terracotta Suspicious)
                    Row(
                      children: [
                        Expanded(
                          child: _CategoryVaultCard(
                            title: 'أكواد OTP',
                            subtitle: 'رموز التحقق السريعة',
                            icon: Icons.dialpad_rounded,
                            accentColor: _gold,
                            bgStart: const Color(0xFF2C2311),
                            bgEnd: const Color(0xFF17140D),
                            onTap: () => _openFilteredInbox(context, 'OTP'),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: _CategoryVaultCard(
                            title: 'آمنة',
                            subtitle: 'رسائل طبيعية وآمنة',
                            icon: Icons.verified_user_outlined,
                            accentColor: _emerald,
                            bgStart: const Color(0xFF0C2A20),
                            bgEnd: const Color(0xFF0D1713),
                            onTap: () => _openFilteredInbox(context, 'PERSONAL'),
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: _CategoryVaultCard(
                            title: 'احتيال مؤكد',
                            subtitle: 'تم حظر الروابط',
                            icon: Icons.gpp_bad_rounded,
                            accentColor: _crimson,
                            bgStart: const Color(0xFF330F19),
                            bgEnd: const Color(0xFF190C10),
                            onTap: () => _openFilteredInbox(context, 'BLOCKED'),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: _CategoryVaultCard(
                            title: 'مشبوهة',
                            subtitle: 'تحتاج إلى الانتباه',
                            icon: Icons.warning_amber_rounded,
                            accentColor: _terracotta,
                            bgStart: const Color(0xFF331B0E),
                            bgEnd: const Color(0xFF19110D),
                            onTap: () => _openFilteredInbox(context, 'SUSPICIOUS'),
                          ),
                        ),
                      ],
                    ),

                    const SizedBox(height: 22),

                    // 5. LAST ANALYZED MESSAGE SECTION
                    Row(
                      children: [
                        Container(
                          width: 28,
                          height: 28,
                          decoration: BoxDecoration(
                            color: _emerald.withValues(alpha: 0.18),
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: const Icon(
                            Icons.history_rounded,
                            size: 17,
                            color: _mint,
                          ),
                        ),
                        const SizedBox(width: 8),
                        Text(
                          'آخر رسالة تم تحليلها',
                          style: GoogleFonts.notoKufiArabic(
                            fontSize: 15.5,
                            fontWeight: FontWeight.w700,
                            color: _ivory,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),

                    if (featured != null)
                      _LastAnalyzedAlertCard(
                        item: featured,
                        relativeTime: _formatRelativeTime(featured.timestamp),
                        onTap: () {
                          Navigator.push(
                            context,
                            MaterialPageRoute(
                              builder: (_) => Directionality(
                                textDirection: TextDirection.rtl,
                                child: MessageDetailScreen(
                                  messageId: featured.id,
                                  controller: c,
                                ),
                              ),
                            ),
                          );
                        },
                      ),

                    const SizedBox(height: 16),

                    // 6. BOTTOM EMERALD VAULT PROMO BANNER
                    InkWell(
                      onTap: onOpenScanner,
                      borderRadius: BorderRadius.circular(18),
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 16,
                          vertical: 14,
                        ),
                        decoration: BoxDecoration(
                          gradient: const LinearGradient(
                            begin: Alignment.centerRight,
                            end: Alignment.centerLeft,
                            colors: [
                              Color(0xFF0D2A20),
                              Color(0xFF113B2C),
                              Color(0xFF0C221A),
                            ],
                          ),
                          borderRadius: BorderRadius.circular(18),
                          border: Border.all(
                            color: _emerald.withValues(alpha: 0.45),
                          ),
                          boxShadow: [
                            BoxShadow(
                              color: _emerald.withValues(alpha: 0.16),
                              blurRadius: 16,
                              offset: const Offset(0, 4),
                            ),
                          ],
                        ),
                        child: Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    'مع BAYYIN .. لا تثق بكل رسالة',
                                    style: GoogleFonts.notoKufiArabic(
                                      fontSize: 14.5,
                                      fontWeight: FontWeight.w700,
                                      color: _ivory,
                                    ),
                                  ),
                                  const SizedBox(height: 3),
                                  Text(
                                    'اضغط هنا لفحص أي رسالة مشبوهة فوراً',
                                    style: GoogleFonts.notoSansArabic(
                                      fontSize: 11.5,
                                      color: const Color(0xFFA7F3D0),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            const SizedBox(width: 12),
                            const BayyinShieldEyeLogo(size: 46),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _StatColumn extends StatelessWidget {
  final IconData icon;
  final Color iconColor;
  final String count;
  final String label;
  final VoidCallback onTap;

  const _StatColumn({
    required this.icon,
    required this.iconColor,
    required this.count,
    required this.label,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: 2),
          child: Column(
            children: [
              Icon(icon, color: iconColor, size: 22),
              const SizedBox(height: 6),
              Directionality(
                textDirection: TextDirection.ltr,
                child: Text(
                  count,
                  style: GoogleFonts.jetBrainsMono(
                    fontSize: 19,
                    fontWeight: FontWeight.w700,
                    color: const Color(0xFFF4F4F0),
                  ),
                ),
              ),
              const SizedBox(height: 3),
              Text(
                label,
                textAlign: TextAlign.center,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: GoogleFonts.notoSansArabic(
                  fontSize: 10.5,
                  color: const Color(0xFF9CA39E),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _StatDivider extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(
      width: 1,
      height: 46,
      color: const Color(0xFF10B981).withValues(alpha: 0.16),
    );
  }
}

class _CategoryVaultCard extends StatelessWidget {
  final String title;
  final String subtitle;
  final IconData icon;
  final Color accentColor;
  final Color bgStart;
  final Color bgEnd;
  final VoidCallback onTap;

  const _CategoryVaultCard({
    required this.title,
    required this.subtitle,
    required this.icon,
    required this.accentColor,
    required this.bgStart,
    required this.bgEnd,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(18),
      child: Container(
        padding: const EdgeInsets.fromLTRB(10, 14, 12, 14),
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topRight,
            end: Alignment.bottomLeft,
            colors: [bgStart, bgEnd],
          ),
          borderRadius: BorderRadius.circular(18),
          border: Border.all(
            color: accentColor.withValues(alpha: 0.45),
            width: 1.1,
          ),
          boxShadow: [
            BoxShadow(
              color: accentColor.withValues(alpha: 0.12),
              blurRadius: 12,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        child: Row(
          children: [
            Container(
              width: 42,
              height: 42,
              decoration: BoxDecoration(
                color: accentColor.withValues(alpha: 0.15),
                borderRadius: BorderRadius.circular(13),
                border: Border.all(color: accentColor.withValues(alpha: 0.35)),
              ),
              child: Icon(icon, color: accentColor, size: 24),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: GoogleFonts.notoKufiArabic(
                      fontSize: 13.5,
                      fontWeight: FontWeight.w700,
                      color: const Color(0xFFF4F4F0),
                    ),
                  ),
                  const SizedBox(height: 2),
                  Text(
                    subtitle,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: GoogleFonts.notoSansArabic(
                      fontSize: 10.5,
                      color: const Color(0xFFC8CFCB),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 4),
            Container(
              width: 24,
              height: 24,
              decoration: BoxDecoration(
                color: Colors.white.withValues(alpha: 0.08),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.chevron_right_rounded,
                size: 18,
                color: Color(0xFFC8CFCB),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _LastAnalyzedAlertCard extends StatelessWidget {
  final SmsMessageItem item;
  final String relativeTime;
  final VoidCallback onTap;

  const _LastAnalyzedAlertCard({
    required this.item,
    required this.relativeTime,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final status = item.isUserVerifiedSafe ? 'SAFE' : item.analysis.status;
    final isDanger = status == 'SCAM';
    final accent = isDanger
        ? const Color(0xFFF43F5E)
        : status == 'SUSPICIOUS'
            ? const Color(0xFFEA580C)
            : const Color(0xFF10B981);

    final reasonText = item.analysis.reasonsAr.isNotEmpty
        ? 'سبب التحذير: ${item.analysis.reasonsAr.first}'
        : 'التصنيف: ${item.analysis.categoryAr}';

    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(18),
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topRight,
            end: Alignment.bottomLeft,
            colors: isDanger
                ? const [Color(0xFF280D15), Color(0xFF140C0F)]
                : const [Color(0xFF14211C), Color(0xFF0E1412)],
          ),
          borderRadius: BorderRadius.circular(18),
          border: Border.all(
            color: accent.withValues(alpha: 0.48),
            width: 1.1,
          ),
        ),
        child: Column(
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 10,
                              vertical: 3,
                            ),
                            decoration: BoxDecoration(
                              color: accent,
                              borderRadius: BorderRadius.circular(999),
                            ),
                            child: Directionality(
                              textDirection: TextDirection.ltr,
                              child: Text(
                                '${item.analysis.riskScore}%',
                                style: GoogleFonts.jetBrainsMono(
                                  fontSize: 12,
                                  fontWeight: FontWeight.w700,
                                  color: Colors.white,
                                ),
                              ),
                            ),
                          ),
                          const SizedBox(width: 8),
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 10,
                              vertical: 3,
                            ),
                            decoration: BoxDecoration(
                              color: accent.withValues(alpha: 0.22),
                              borderRadius: BorderRadius.circular(999),
                              border: Border.all(
                                color: accent.withValues(alpha: 0.45),
                              ),
                            ),
                            child: Text(
                              AppTheme.labelForStatus(status),
                              style: GoogleFonts.notoSansArabic(
                                fontSize: 11.5,
                                fontWeight: FontWeight.w700,
                                color: isDanger
                                    ? const Color(0xFFFDA4AF)
                                    : const Color(0xFFF4F4F0),
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      Text(
                        item.body,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: GoogleFonts.notoSansArabic(
                          fontSize: 13.5,
                          fontWeight: FontWeight.w600,
                          color: const Color(0xFFF4F4F0),
                          height: 1.45,
                        ),
                      ),
                      const SizedBox(height: 5),
                      Text(
                        reasonText,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: GoogleFonts.notoSansArabic(
                          fontSize: 11.5,
                          fontWeight: FontWeight.w500,
                          color: isDanger
                              ? const Color(0xFFFB7185)
                              : const Color(0xFF6EE7B7),
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 12),
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    color: accent.withValues(alpha: 0.16),
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: accent.withValues(alpha: 0.4)),
                  ),
                  child: Icon(
                    isDanger
                        ? Icons.warning_rounded
                        : AppTheme.iconForStatus(status),
                    color: accent,
                    size: 28,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Divider(
              height: 1,
              color: Colors.white.withValues(alpha: 0.10),
            ),
            const SizedBox(height: 9),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Row(
                  children: [
                    const Icon(
                      Icons.access_time_rounded,
                      size: 14,
                      color: Color(0xFF9CA39E),
                    ),
                    const SizedBox(width: 5),
                    Text(
                      relativeTime,
                      style: GoogleFonts.notoSansArabic(
                        fontSize: 11.5,
                        color: const Color(0xFF9CA39E),
                      ),
                    ),
                  ],
                ),
                Directionality(
                  textDirection: TextDirection.ltr,
                  child: Row(
                    children: [
                      Text(
                        item.sender,
                        style: GoogleFonts.jetBrainsMono(
                          fontSize: 12,
                          color: const Color(0xFFD6DBD8),
                        ),
                      ),
                      const SizedBox(width: 5),
                      const Icon(
                        Icons.phone_outlined,
                        size: 14,
                        color: Color(0xFF9CA39E),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _HeroVaultGridPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final linePaint = Paint()
      ..color = const Color(0xFF10B981).withValues(alpha: 0.12)
      ..strokeWidth = 1.0;

    // Subtle architectural obsidian-emerald pillars framing hero shield
    final heightsLeft = [0.42, 0.62, 0.52, 0.35];
    for (int i = 0; i < heightsLeft.length; i++) {
      final x = 14.0 + i * 24.0;
      final top = size.height * (1.0 - heightsLeft[i]);
      canvas.drawRect(
        Rect.fromLTRB(x, top, x + 16, size.height),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.0
          ..color = const Color(0xFF10B981).withValues(alpha: 0.13),
      );
    }

    final heightsRight = [0.40, 0.58, 0.48, 0.32];
    for (int i = 0; i < heightsRight.length; i++) {
      final x = size.width - 30.0 - i * 24.0;
      final top = size.height * (1.0 - heightsRight[i]);
      canvas.drawRect(
        Rect.fromLTRB(x, top, x + 16, size.height),
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 1.0
          ..color = const Color(0xFF10B981).withValues(alpha: 0.13),
      );
    }

    final radial = Paint()
      ..shader = RadialGradient(
        center: const Alignment(0, -0.1),
        radius: 0.72,
        colors: [
          const Color(0xFF10B981).withValues(alpha: 0.15),
          const Color(0xFF059669).withValues(alpha: 0.05),
          Colors.transparent,
        ],
      ).createShader(Rect.fromLTWH(0, 0, size.width, size.height));
    canvas.drawRect(Rect.fromLTWH(0, 0, size.width, size.height), radial);

    canvas.drawLine(
      Offset(20, size.height - 2),
      Offset(size.width - 20, size.height - 2),
      linePaint,
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
