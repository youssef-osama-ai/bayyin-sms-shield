import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../services/sms_controller.dart';
import 'analytics_screen.dart';
import 'home_dashboard_screen.dart';
import 'scanner_screen.dart';
import 'settings_screen.dart';

/// BAYYIN App Shell — Obsidian Carbon & Security Emerald Bottom Navigation Bar
class HomeShell extends StatefulWidget {
  final SmsController controller;

  const HomeShell({super.key, required this.controller});

  @override
  State<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends State<HomeShell> {
  int _index = 0;

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: widget.controller,
      builder: (context, _) {
        final pages = [
          HomeDashboardScreen(
            controller: widget.controller,
            onOpenSettings: () => setState(() => _index = 3),
            onOpenScanner: () => setState(() => _index = 2),
          ),
          AnalyticsScreen(controller: widget.controller),
          ScannerScreen(controller: widget.controller),
          SettingsScreen(controller: widget.controller),
        ];

        final navItems = const [
          (icon: Icons.home_rounded, label: 'الرئيسية'),
          (icon: Icons.bar_chart_rounded, label: 'الإحصائيات'),
          (icon: Icons.verified_user_outlined, label: 'الفحص اليدوي'),
          (icon: Icons.menu_rounded, label: 'المزيد'),
        ];

        return Scaffold(
          backgroundColor: const Color(0xFF0B0D0C),
          body: IndexedStack(index: _index, children: pages),
          bottomNavigationBar: Container(
            decoration: BoxDecoration(
              color: const Color(0xFF111513),
              border: Border(
                top: BorderSide(
                  color: const Color(0xFF10B981).withValues(alpha: 0.18),
                ),
              ),
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withValues(alpha: 0.45),
                  blurRadius: 18,
                  offset: const Offset(0, -4),
                ),
              ],
            ),
            child: SafeArea(
              top: false,
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 8),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceAround,
                  children: List.generate(navItems.length, (i) {
                    final item = navItems[i];
                    final selected = i == _index;
                    final color = selected
                        ? const Color(0xFF34D399)
                        : const Color(0xFF9CA39E);

                    return Expanded(
                      child: InkWell(
                        onTap: () => setState(() => _index = i),
                        borderRadius: BorderRadius.circular(14),
                        child: Padding(
                          padding: const EdgeInsets.symmetric(vertical: 4),
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Container(
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 14,
                                  vertical: 4,
                                ),
                                decoration: BoxDecoration(
                                  color: selected
                                      ? const Color(0xFF10B981)
                                          .withValues(alpha: 0.16)
                                      : Colors.transparent,
                                  borderRadius: BorderRadius.circular(999),
                                ),
                                child: Icon(
                                  item.icon,
                                  size: 22,
                                  color: color,
                                ),
                              ),
                              const SizedBox(height: 3),
                              Text(
                                item.label,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: GoogleFonts.notoSansArabic(
                                  fontSize: 11,
                                  fontWeight: selected
                                      ? FontWeight.w700
                                      : FontWeight.w500,
                                  color: color,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    );
                  }),
                ),
              ),
            ),
          ),
        );
      },
    );
  }
}
