import 'package:flutter/material.dart';

import '../services/sms_controller.dart';
import '../theme/app_theme.dart';
import 'home_shell.dart';

/// 01. Splash Screen (بَيِّن) — Direct implementation of Google Stitch Screen 01.
class SplashScreen extends StatefulWidget {
  final SmsController controller;

  const SplashScreen({super.key, required this.controller});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen>
    with SingleTickerProviderStateMixin {
  late final AnimationController _enterCtrl;
  late final Animation<double> _fade;
  late final Animation<double> _scale;

  @override
  void initState() {
    super.initState();
    _enterCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 700),
    )..forward();

    _fade = CurvedAnimation(parent: _enterCtrl, curve: Curves.easeOutCubic);
    _scale = Tween<double>(begin: 0.94, end: 1.0).animate(
      CurvedAnimation(parent: _enterCtrl, curve: Curves.easeOutCubic),
    );

    Future.delayed(const Duration(milliseconds: 1700), () {
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        PageRouteBuilder(
          transitionDuration: const Duration(milliseconds: 320),
          pageBuilder: (_, _, _) => HomeShell(controller: widget.controller),
          transitionsBuilder: (_, anim, _, child) =>
              FadeTransition(opacity: anim, child: child),
        ),
      );
    });
  }

  @override
  void dispose() {
    _enterCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF0B0D0C),
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [Color(0xFF0A0D0C), Color(0xFF101714), Color(0xFF090B0A)],
          ),
        ),
        child: SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              // Top bar: v2.4 • AR-NLP + Contrast Theme Switcher
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Directionality(
                    textDirection: TextDirection.ltr,
                    child: Text(
                      'v2.4 • AR-NLP',
                      style: AppTheme.monoStyle(
                        context,
                        fontSize: 12,
                        fontWeight: FontWeight.w500,
                        color: AppTheme.onSurfaceVariant(context),
                      ),
                    ),
                  ),
                  InkWell(
                    onTap: widget.controller.toggleTheme,
                    borderRadius: BorderRadius.circular(999),
                    child: Container(
                      width: 38,
                      height: 38,
                      decoration: BoxDecoration(
                        color: AppTheme.surfaceContainer(context),
                        shape: BoxShape.circle,
                      ),
                      child: Icon(
                        Icons.contrast_rounded,
                        size: 19,
                        color: AppTheme.onSurface(context),
                      ),
                    ),
                  ),
                ],
              ),

              // Centerpiece: Optical Prism Mark + بَيِّن Wordmark
              FadeTransition(
                opacity: _fade,
                child: ScaleTransition(
                  scale: _scale,
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      ClipRRect(
                        borderRadius: BorderRadius.circular(32),
                        child: Image.asset(
                          'assets/icon/bayyin_logo_squircle.png',
                          width: 158,
                          height: 158,
                          fit: BoxFit.cover,
                        ),
                      ),
                      const SizedBox(height: 18),
                      Text(
                        'بَيِّن',
                        style: AppTheme.headlineStyle(
                          context,
                          fontSize: 32,
                          fontWeight: FontWeight.w700,
                          color: Colors.white,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Directionality(
                        textDirection: TextDirection.ltr,
                        child: Text(
                          'BAYYIN',
                          style: AppTheme.monoStyle(
                            context,
                            fontSize: 15,
                            fontWeight: FontWeight.w700,
                            letterSpacing: 3.4,
                            color: const Color(0xFF34D399),
                          ),
                        ),
                      ),
                      const SizedBox(height: 10),
                      Directionality(
                        textDirection: TextDirection.ltr,
                        child: Text(
                          'See Through Every Message.',
                          textAlign: TextAlign.center,
                          style: AppTheme.monoStyle(
                            context,
                            fontSize: 12.5,
                            fontWeight: FontWeight.w500,
                            color: const Color(0xFFA7F3D0),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),

              // Bottom initialization bar
              Column(
                children: [
                  SizedBox(
                    width: 160,
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(999),
                      child: LinearProgressIndicator(
                        minHeight: 4,
                        backgroundColor: const Color(0xFF18241E),
                        valueColor: const AlwaysStoppedAnimation<Color>(
                          Color(0xFF10B981),
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(
                        Icons.memory_rounded,
                        size: 16,
                        color: BayyinPalette.safe,
                      ),
                      const SizedBox(width: 6),
                      Text(
                        'محرك التحليل اللغوي يعمل بدقة 99.4% (83K+ AR-NLP)',
                        style: TextStyle(
                          fontSize: 12,
                          color: AppTheme.onSurfaceVariant(context),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                ],
              ),
            ],
          ),
        ),
      ),
      ),
    );
  }
}
