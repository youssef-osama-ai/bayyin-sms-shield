"""
Generate Official Bayyin (بَيِّن) Optical-Prism App Icon & Android Launcher Mipmaps
====================================================================================
Draws the exact Stitch Bayyin Optical-Prism mark on Matte Anodized Obsidian (#121413)
with Warm Alabaster diamond (#F9F9F7), inner facet (#949398), and Precision Crimson
(#E11D48) optical signal beam + focal dot, supersampled 4x for razor-sharp edges!

Outputs:
  - sms_shield_app/assets/icon/bayyin_icon_1024.png
  - sms_shield_app/android/app/src/main/res/mipmap-mdpi/ic_launcher.png (48x48)
  - sms_shield_app/android/app/src/main/res/mipmap-hdpi/ic_launcher.png (72x72)
  - sms_shield_app/android/app/src/main/res/mipmap-xhdpi/ic_launcher.png (96x96)
  - sms_shield_app/android/app/src/main/res/mipmap-xxhdpi/ic_launcher.png (144x144)
  - sms_shield_app/android/app/src/main/res/mipmap-xxxhdpi/ic_launcher.png (192x192)
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw


def draw_bayyin_icon(size: int) -> Image.Image:
    # Supersample 4x for crisp antialiased vector look
    s = size * 4
    img = Image.new("RGBA", (s, s), (18, 20, 19, 255))  # Matte Obsidian #121413
    draw = ImageDraw.Draw(img)

    # Subtle architectural inner card frame (#1A1C1B)
    pad = int(s * 0.08)
    rad = int(s * 0.22)
    draw.rounded_rectangle(
        [pad, pad, s - pad, s - pad],
        radius=rad,
        fill=(26, 28, 27, 255),
        outline=(56, 58, 56, 255),
        width=max(2, int(s * 0.008)),
    )

    # Coordinate mapper from Stitch 80x80 SVG space -> icon center
    margin = s * 0.14
    span = s - 2 * margin

    def pt(x: float, y: float) -> tuple[float, float]:
        return (margin + (x / 80.0) * span, margin + (y / 80.0) * span)

    # 1. Outer optical diamond prism: M40 10 L66 40 L40 70 L14 40 Z
    outer_pts = [pt(40, 10), pt(66, 40), pt(40, 70), pt(14, 40)]
    sw_outer = max(3, int(s * 0.036))
    for i in range(4):
        p1 = outer_pts[i]
        p2 = outer_pts[(i + 1) % 4]
        draw.line([p1, p2], fill=(249, 249, 247, 255), width=sw_outer)
    # Rounded joints at diamond vertices
    r_joint = sw_outer / 2.0
    for px, py in outer_pts:
        draw.ellipse(
            [px - r_joint, py - r_joint, px + r_joint, py + r_joint],
            fill=(249, 249, 247, 255),
        )

    # 2. Inner refraction facet: M40 18 L58 40 L40 62 (subtle architectural graphite)
    inner_pts = [pt(40, 18), pt(58, 40), pt(40, 62)]
    sw_inner = max(2, int(s * 0.018))
    draw.line([inner_pts[0], inner_pts[1]], fill=(92, 94, 96, 255), width=sw_inner)
    draw.line([inner_pts[1], inner_pts[2]], fill=(92, 94, 96, 255), width=sw_inner)

    # 3. Precision Crimson Optical Signal Beam: (21, 40) -> (59, 40) (#E11D48)
    crimson = (225, 29, 72, 255)
    b1, b2 = pt(22, 40), pt(58, 40)
    sw_beam = max(3, int(s * 0.032))
    draw.line([b1, b2], fill=crimson, width=sw_beam)
    rb = sw_beam / 2.0
    for px, py in (b1, b2):
        draw.ellipse([px - rb, py - rb, px + rb, py + rb], fill=crimson)

    # 4. Center Focal Dot (crisp surgical dot, no halo artifact)
    cx, cy = pt(40, 40)
    rc = s * 0.052
    draw.ellipse([cx - rc, cy - rc, cx + rc, cy + rc], fill=crimson)

    return img.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    app_root = Path(__file__).resolve().parent.parent
    master_out = app_root / "assets" / "icon" / "bayyin_icon_1024.png"
    master_out.parent.mkdir(parents=True, exist_ok=True)
    master = draw_bayyin_icon(1024)
    master.save(master_out, "PNG")
    print(f"Saved master Bayyin icon: {master_out}")

    res_dir = app_root / "android" / "app" / "src" / "main" / "res"
    densities = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    for folder, px in densities.items():
        target = res_dir / folder / "ic_launcher.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        icon = master.resize((px, px), Image.Resampling.LANCZOS)
        icon.save(target, "PNG")
        print(f"Saved Android icon ({px}x{px}): {target}")

    # Also update Web icons so web preview has the Bayyin logo too!
    web_icons = app_root / "web" / "icons"
    if web_icons.exists():
        for name, px in [("Icon-192.png", 192), ("Icon-512.png", 512), ("Icon-maskable-192.png", 192), ("Icon-maskable-512.png", 512)]:
            master.resize((px, px), Image.Resampling.LANCZOS).save(web_icons / name, "PNG")
        master.resize((64, 64), Image.Resampling.LANCZOS).save(app_root / "web" / "favicon.png", "PNG")
        print("Updated web icons and favicon with Bayyin logo.")


if __name__ == "__main__":
    main()
