import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../models/sms_models.dart';
import '../services/sms_controller.dart';
import '../theme/app_theme.dart';
import '../widgets/bayyin_logo.dart';
import '../widgets/status_badge.dart';
import 'message_detail_screen.dart';

/// 03. Smart SMS Inbox — Direct implementation of Stitch Bayyin Inbox.
class InboxScreen extends StatefulWidget {
  final SmsController controller;
  final String initialFilter;
  final bool showBackButton;

  const InboxScreen({
    super.key,
    required this.controller,
    this.initialFilter = 'ALL',
    this.showBackButton = false,
  });

  @override
  State<InboxScreen> createState() => _InboxScreenState();
}

class _InboxScreenState extends State<InboxScreen> {
  late String _selectedFilter; // ALL | PERSONAL | OTP | SUSPICIOUS | BLOCKED
  String _searchQuery = '';

  @override
  void initState() {
    super.initState();
    _selectedFilter = widget.initialFilter;
  }

  List<SmsMessageItem> get _filteredMessages {
    return widget.controller.messages.where((m) {
      final effectiveStatus =
          m.isUserVerifiedSafe ? 'SAFE' : m.analysis.status;

      if (_selectedFilter == 'PERSONAL' && effectiveStatus != 'SAFE') {
        return false;
      }
      if (_selectedFilter == 'OTP' && effectiveStatus != 'OTP') {
        return false;
      }
      if (_selectedFilter == 'SUSPICIOUS' &&
          !(effectiveStatus == 'SCAM' || effectiveStatus == 'SUSPICIOUS')) {
        return false;
      }
      if (_selectedFilter == 'BLOCKED' &&
          !(m.isBlocked || effectiveStatus == 'SCAM')) {
        return false;
      }

      if (_searchQuery.isNotEmpty) {
        final q = _searchQuery.toLowerCase();
        return m.sender.toLowerCase().contains(q) ||
            m.body.toLowerCase().contains(q) ||
            m.analysis.categoryAr.toLowerCase().contains(q);
      }
      return true;
    }).toList();
  }

  String _formatTime(DateTime dt) {
    final diff = DateTime.now().difference(dt);
    if (diff.inMinutes < 1) return 'الآن';
    if (diff.inMinutes < 60) return '${diff.inMinutes}m';
    final h = dt.hour % 12 == 0 ? 12 : dt.hour % 12;
    final m = dt.minute.toString().padLeft(2, '0');
    final ampm = dt.hour >= 12 ? 'PM' : 'AM';
    if (diff.inHours < 24) return '$h:$m $ampm';
    return 'أمس';
  }

  String _formatOtpSpaced(String otp) {
    if (otp.length == 6) {
      return '${otp.substring(0, 3)} ${otp.substring(3)}';
    }
    return otp;
  }

  void _showSimulateDialog() {
    final senderCtrl = TextEditingController(text: '01099112233');
    final bodyCtrl = TextEditingController();

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: AppTheme.cardSurface(context),
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
      ),
      builder: (ctx) {
        return Padding(
          padding: EdgeInsets.fromLTRB(
            20,
            20,
            20,
            MediaQuery.of(ctx).viewInsets.bottom + 24,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const BayyinLogo(size: 24, compact: true),
                  const SizedBox(width: 8),
                  Text(
                    'محاكاة وصول رسالة جديدة',
                    style: AppTheme.headlineStyle(context, fontSize: 17),
                  ),
                ],
              ),
              const SizedBox(height: 6),
              Text(
                'جرّب أي رسالة مصرية وشاهد التحليل الفوري لـ بَيِّن',
                style: TextStyle(
                  fontSize: 12.5,
                  color: AppTheme.onSurfaceVariant(context),
                ),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: senderCtrl,
                textDirection: TextDirection.ltr,
                decoration: const InputDecoration(
                  labelText: 'المرسل (رقم هاتف أو معرف)',
                  prefixIcon: Icon(Icons.person_outline_rounded),
                ),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: bodyCtrl,
                maxLines: 3,
                decoration: const InputDecoration(
                  labelText: 'نص الرسالة',
                  hintText: 'مثال: مبروق كسب 50000 جنيه ادخل bit.ly/egwin الآن...',
                ),
              ),
              const SizedBox(height: 16),
              SizedBox(
                width: double.infinity,
                child: FilledButton(
                  style: FilledButton.styleFrom(
                    backgroundColor: AppTheme.primary(context),
                    foregroundColor: AppTheme.onPrimary(context),
                    padding: const EdgeInsets.symmetric(vertical: 14),
                    shape: const StadiumBorder(),
                  ),
                  onPressed: () async {
                    if (bodyCtrl.text.trim().isEmpty) return;
                    Navigator.pop(ctx);
                    final item = await widget.controller.simulateIncomingSms(
                      sender: senderCtrl.text,
                      body: bodyCtrl.text,
                    );
                    if (!mounted) return;
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        backgroundColor: AppTheme.primary(context),
                        content: Text(
                          'وصلت رسالة من ${item.sender} • ${AppTheme.labelForStatus(item.analysis.status)} (${item.analysis.riskScore}%)',
                          style: TextStyle(
                            color: AppTheme.onPrimary(context),
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                    );
                  },
                  child: const Text(
                    'استقبال وفحص فوري',
                    style: TextStyle(fontWeight: FontWeight.w700),
                  ),
                ),
              ),
            ],
          ),
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    final c = widget.controller;
    final items = _filteredMessages;
    final threatCount = c.scamCount + c.suspiciousCount;

    return Scaffold(
      backgroundColor: AppTheme.bg(context),
      body: SafeArea(
        bottom: false,
        child: Column(
          children: [
            // Bayyin Shared App Header (Prism Logo + Title + Active Pill + Contrast Toggle)
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 14, 20, 12),
              child: Column(
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Row(
                        children: [
                          if (widget.showBackButton) ...[
                            InkWell(
                              onTap: () => Navigator.of(context).pop(),
                              borderRadius: BorderRadius.circular(999),
                              child: Container(
                                width: 34,
                                height: 34,
                                decoration: BoxDecoration(
                                  color: AppTheme.surfaceContainer(context),
                                  shape: BoxShape.circle,
                                ),
                                child: Icon(
                                  Icons.arrow_back_rounded,
                                  size: 19,
                                  color: AppTheme.onSurface(context),
                                ),
                              ),
                            ),
                            const SizedBox(width: 8),
                          ],
                          const BayyinLogo(size: 28, compact: true),
                          const SizedBox(width: 8),
                          Text(
                            'الرسائل الذكية',
                            style: AppTheme.headlineStyle(context, fontSize: 20),
                          ),
                        ],
                      ),
                      Row(
                        children: [
                          // Protection Status Pill
                          Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 11,
                              vertical: 5,
                            ),
                            decoration: BoxDecoration(
                              color: c.api.isServerOnline
                                  ? AppTheme.safeContainer(context)
                                  : BayyinPalette.cautionContainer,
                              borderRadius: BorderRadius.circular(999),
                            ),
                            child: Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Container(
                                  width: 7,
                                  height: 7,
                                  decoration: BoxDecoration(
                                    color: c.api.isServerOnline
                                        ? BayyinPalette.safe
                                        : BayyinPalette.caution,
                                    shape: BoxShape.circle,
                                  ),
                                ),
                                const SizedBox(width: 6),
                                Text(
                                  c.api.isServerOnline
                                      ? 'الحماية نشطة'
                                      : 'حماية محلية',
                                  style: TextStyle(
                                    fontSize: 11.5,
                                    fontWeight: FontWeight.w700,
                                    color: c.api.isServerOnline
                                        ? AppTheme.onSafeContainer(context)
                                        : BayyinPalette.onCautionContainer,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(width: 8),
                          // Simulate SMS quick button
                          InkWell(
                            onTap: _showSimulateDialog,
                            borderRadius: BorderRadius.circular(999),
                            child: Container(
                              width: 36,
                              height: 36,
                              decoration: BoxDecoration(
                                color: AppTheme.surfaceContainer(context),
                                shape: BoxShape.circle,
                              ),
                              child: Icon(
                                Icons.add_rounded,
                                size: 20,
                                color: AppTheme.onSurface(context),
                              ),
                            ),
                          ),
                          const SizedBox(width: 6),
                          // Contrast Light/Dark Toggle
                          InkWell(
                            onTap: c.toggleTheme,
                            borderRadius: BorderRadius.circular(999),
                            child: Container(
                              width: 36,
                              height: 36,
                              decoration: BoxDecoration(
                                color: AppTheme.surfaceContainer(context),
                                shape: BoxShape.circle,
                              ),
                              child: Icon(
                                Icons.contrast_rounded,
                                size: 18,
                                color: AppTheme.onSurface(context),
                              ),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                  const SizedBox(height: 14),

                  // Search Pill Input (Stitch Input Field Kit)
                  TextField(
                    onChanged: (v) => setState(() => _searchQuery = v),
                    decoration: InputDecoration(
                      hintText: 'ابحث عن مرسل، رمز تحقق، أو رسالة...',
                      prefixIcon: Icon(
                        Icons.search_rounded,
                        color: AppTheme.onSurfaceVariant(context),
                      ),
                      filled: true,
                      fillColor: AppTheme.surfaceLow(context),
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 12,
                      ),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(999),
                        borderSide: BorderSide.none,
                      ),
                      enabledBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(999),
                        borderSide: BorderSide.none,
                      ),
                      focusedBorder: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(999),
                        borderSide: BorderSide(
                          color: AppTheme.primary(context),
                          width: 1.5,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),

                  // Horizontal Pill Filter Tabs (الكل | شخصي | OTP | مشبوه | محظور)
                  SizedBox(
                    height: 38,
                    child: ListView(
                      scrollDirection: Axis.horizontal,
                      children: [
                        _BayyinTabPill(
                          label: 'الكل',
                          selected: _selectedFilter == 'ALL',
                          onTap: () => setState(() => _selectedFilter = 'ALL'),
                        ),
                        _BayyinTabPill(
                          label: 'شخصي',
                          selected: _selectedFilter == 'PERSONAL',
                          onTap: () =>
                              setState(() => _selectedFilter = 'PERSONAL'),
                        ),
                        _BayyinTabPill(
                          label: 'OTP',
                          selected: _selectedFilter == 'OTP',
                          onTap: () => setState(() => _selectedFilter = 'OTP'),
                        ),
                        _BayyinTabPill(
                          label: 'مشبوه',
                          badgeCount: threatCount,
                          selected: _selectedFilter == 'SUSPICIOUS',
                          onTap: () =>
                              setState(() => _selectedFilter = 'SUSPICIOUS'),
                        ),
                        _BayyinTabPill(
                          label: 'محظور',
                          selected: _selectedFilter == 'BLOCKED',
                          onTap: () =>
                              setState(() => _selectedFilter = 'BLOCKED'),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),

            // Message Stream
            Expanded(
              child: c.isLoading
                  ? Center(
                      child: CircularProgressIndicator(
                        color: AppTheme.primary(context),
                      ),
                    )
                  : items.isEmpty
                      ? Center(
                          child: Text(
                            'لا توجد رسائل في هذا التصنيف',
                            style: TextStyle(
                              color: AppTheme.onSurfaceVariant(context),
                            ),
                          ),
                        )
                      : ListView.separated(
                          padding: const EdgeInsets.fromLTRB(20, 4, 20, 110),
                          itemCount: items.length,
                          separatorBuilder: (_, _) => const SizedBox(height: 12),
                          itemBuilder: (context, index) {
                            final msg = items[index];
                            return _BayyinMessageCard(
                              item: msg,
                              timeLabel: _formatTime(msg.timestamp),
                              otpFormatted: msg.analysis.otpCode != null
                                  ? _formatOtpSpaced(msg.analysis.otpCode!)
                                  : null,
                              onTap: () {
                                Navigator.push(
                                  context,
                                  MaterialPageRoute(
                                    builder: (_) => MessageDetailScreen(
                                      messageId: msg.id,
                                      controller: c,
                                    ),
                                  ),
                                );
                              },
                            );
                          },
                        ),
            ),
          ],
        ),
      ),
    );
  }
}

class _BayyinTabPill extends StatelessWidget {
  final String label;
  final int? badgeCount;
  final bool selected;
  final VoidCallback onTap;

  const _BayyinTabPill({
    required this.label,
    this.badgeCount,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final bg = selected
        ? AppTheme.primary(context)
        : AppTheme.surfaceContainer(context);
    final fg = selected
        ? AppTheme.onPrimary(context)
        : AppTheme.onSurfaceVariant(context);

    return Padding(
      padding: const EdgeInsets.only(left: 8),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(999),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 120),
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          decoration: BoxDecoration(
            color: bg,
            borderRadius: BorderRadius.circular(999),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                label,
                style: TextStyle(
                  fontSize: 12.5,
                  fontWeight: FontWeight.w600,
                  color: fg,
                ),
              ),
              if (badgeCount != null && badgeCount! > 0) ...[
                const SizedBox(width: 6),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 1),
                  decoration: BoxDecoration(
                    color: BayyinPalette.accent,
                    borderRadius: BorderRadius.circular(999),
                  ),
                  child: Directionality(
                    textDirection: TextDirection.ltr,
                    child: Text(
                      '$badgeCount',
                      style: AppTheme.monoStyle(
                        context,
                        fontSize: 11,
                        color: Colors.white,
                      ),
                    ),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

class _BayyinMessageCard extends StatelessWidget {
  final SmsMessageItem item;
  final String timeLabel;
  final String? otpFormatted;
  final VoidCallback onTap;

  const _BayyinMessageCard({
    required this.item,
    required this.timeLabel,
    this.otpFormatted,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final effectiveStatus =
        item.isUserVerifiedSafe ? 'SAFE' : item.analysis.status;
    final isPersonal = effectiveStatus == 'SAFE';

    final avatarBg = isPersonal
        ? AppTheme.surfaceHigh(context)
        : AppTheme.statusContainerColor(context, effectiveStatus);
    final avatarFg = isPersonal
        ? AppTheme.onSurface(context)
        : AppTheme.statusOnContainerColor(context, effectiveStatus);

    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(20),
      child: Opacity(
        opacity: item.isBlocked ? 0.72 : 1.0,
        child: Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: isPersonal
                ? AppTheme.surfaceLow(context)
                : AppTheme.cardSurface(context),
            borderRadius: BorderRadius.circular(20),
            boxShadow: isPersonal
                ? null
                : [
                    BoxShadow(
                      color: Colors.black.withValues(
                        alpha: AppTheme.isDark(context) ? 0.25 : 0.04,
                      ),
                      blurRadius: 12,
                      offset: const Offset(0, 3),
                    ),
                  ],
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      color: avatarBg,
                      shape: BoxShape.circle,
                    ),
                    child: Center(
                      child: item.isBlocked
                          ? Icon(Icons.block_rounded, size: 20, color: avatarFg)
                          : (isPersonal && item.sender.isNotEmpty
                              ? Text(
                                  item.sender.characters.first,
                                  style: AppTheme.headlineStyle(
                                    context,
                                    fontSize: 15,
                                    color: avatarFg,
                                  ),
                                )
                              : Icon(
                                  AppTheme.iconForStatus(effectiveStatus),
                                  size: 20,
                                  color: avatarFg,
                                )),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          item.sender,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: AppTheme.headlineStyle(
                            context,
                            fontSize: 14.5,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                        Directionality(
                          textDirection: TextDirection.ltr,
                          child: Text(
                            timeLabel,
                            style: AppTheme.monoStyle(
                              context,
                              fontSize: 11.5,
                              fontWeight: FontWeight.w500,
                              color: AppTheme.onSurfaceVariant(context),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  if (item.isBlocked)
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 10,
                        vertical: 4,
                      ),
                      decoration: BoxDecoration(
                        color: AppTheme.surfaceHigh(context),
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Text(
                        'محظور',
                        style: TextStyle(
                          fontSize: 11.5,
                          fontWeight: FontWeight.w600,
                          color: AppTheme.onSurfaceVariant(context),
                        ),
                      ),
                    )
                  else
                    StatusBadge(
                      status: effectiveStatus,
                      riskScore: item.analysis.riskScore,
                      compact: true,
                    ),
                ],
              ),
              const SizedBox(height: 10),

              // Inline OTP Quick Box (Exact Stitch 03. Smart SMS Inbox card!)
              if (effectiveStatus == 'OTP' && otpFormatted != null)
                InkWell(
                  onTap: () {
                    Clipboard.setData(
                      ClipboardData(text: item.analysis.otpCode!),
                    );
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        backgroundColor: AppTheme.primary(context),
                        content: Text(
                          'تم نسخ رمز التحقق بأمان: ${item.analysis.otpCode}',
                          style: TextStyle(color: AppTheme.onPrimary(context)),
                        ),
                      ),
                    );
                  },
                  borderRadius: BorderRadius.circular(12),
                  child: Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 12,
                      vertical: 10,
                    ),
                    decoration: BoxDecoration(
                      color: AppTheme.surfaceLow(context),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          'رمز التحقق لمرة واحدة',
                          style: TextStyle(
                            fontSize: 12.5,
                            color: AppTheme.onSurfaceVariant(context),
                          ),
                        ),
                        Row(
                          children: [
                            Directionality(
                              textDirection: TextDirection.ltr,
                              child: Text(
                                otpFormatted!,
                                style: AppTheme.monoStyle(
                                  context,
                                  fontSize: 15,
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                            ),
                            const SizedBox(width: 8),
                            Icon(
                              Icons.content_copy_rounded,
                              size: 16,
                              color: AppTheme.onSurfaceVariant(context),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                )
              else
                Text(
                  item.body,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontSize: 13.5,
                    height: 1.55,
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
