"""
Single Universal Engine — Khai thị Kim Quang Thừa (Nhánh 15 - Trợ lý Hoàng Thiên).
Xuất ảnh thẻ khai thị ngắn gọn, bám sát Thanh Quy Đạo Tràng Kim Quang Thừa:
- Nền giấy ngà kem ấm thanh tịnh, viền hoa văn nhẹ nhàng bên trái (không khung kẻ cứng).
- Lồng tôn ảnh Tôn Sư Thái Ất Cứu Khổ Cứu Nạn Phật hoặc Sư phụ Hư Không Bảo Hoa Quang Phật
  ẩn mờ mềm mại (ethereal watermark) ở bên phải.
- Thuần túy nội dung khai thị (không chèn tiêu đề hay dòng chân trang thừa), chữ mực đen chân phương chuẩn dấu tiếng Việt.
"""

import argparse
import datetime
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[2]
MODULE_DIR = REPO_ROOT / "TROLYTHIEN" / "15_KHAI_THI_KQT"
INPUT_DIR = MODULE_DIR / "Dau_vao"
DEFAULT_BG_FLORAL = INPUT_DIR / "Nen_Giay_Hoa_Van.png"
DEFAULT_IMG_THAI_AT = INPUT_DIR / "Thai_At_Cuu_Kho_Cuu_Nan_Phat.jpg"
DEFAULT_IMG_HU_KHONG = INPUT_DIR / "Hu_Khong_Bao_Hoa_Quang_Phat.jpg"
DEFAULT_IMG_A_DI_DA = INPUT_DIR / "A_Di_Da_Phat.jpg"

W, H = 1600, 1280


def _wrap_text(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def _draw_justified(draw, line, x, y, max_w, font, color, font_size, is_last):
    words = line.split()
    if is_last or len(words) <= 1:
        draw.text((x, y), line, font=font, fill=color)
        return
    widths = [draw.textbbox((0, 0), w, font=font)[2] - draw.textbbox((0, 0), w, font=font)[0] for w in words]
    space_w = (max_w - sum(widths)) / (len(words) - 1)
    if space_w > font_size * 0.72:
        draw.text((x, y), line, font=font, fill=color)
        return
    cx = float(x)
    for idx, w in enumerate(words):
        draw.text((int(round(cx)), y), w, font=font, fill=color)
        cx += widths[idx] + space_w


def _make_ivory_parchment(w, h):
    bg = Image.new("RGB", (w, h), (250, 245, 234))
    px = bg.load()
    rng = random.Random(1111)
    for y in range(h):
        ty = y / max(1, h - 1)
        for x in range(w):
            tx = x / max(1, w - 1)
            grain = rng.randint(-2, 2)
            r = max(0, min(255, int(251 - 5 * tx - 4 * ty) + grain))
            g = max(0, min(255, int(246 - 6 * tx - 5 * ty) + grain))
            b = max(0, min(255, int(234 - 8 * tx - 6 * ty) + grain))
            px[x, y] = (r, g, b)
    return bg


def _build_base_canvas(w, h, bg_floral_path: Path = None):
    """Build warm ivory parchment canvas with delicate floral border on the left."""
    canvas = _make_ivory_parchment(w, h)
    floral_path = Path(bg_floral_path) if bg_floral_path else DEFAULT_BG_FLORAL
    if floral_path.exists():
        fl_img = Image.open(floral_path).convert("RGB")
        # Resize preserving height, take the delicate left floral strip (~17% of source width)
        fh = h
        fw_full = int(fl_img.size[0] * (fh / fl_img.size[1]))
        fl_res = fl_img.resize((fw_full, fh), Image.Resampling.LANCZOS)
        strip_w = min(int(w * 0.175), fw_full)
        strip = fl_res.crop((0, 0, strip_w, fh))

        # Smoothly feather the right edge of the floral strip into the warm parchment
        mask = Image.new("L", (strip_w, fh), 255)
        mdraw = ImageDraw.Draw(mask)
        fade = int(strip_w * 0.28)
        for xx in range(strip_w - fade, strip_w):
            alpha = int(255 * (strip_w - xx) / max(1, fade))
            mdraw.line([(xx, 0), (xx, fh)], fill=alpha)
        canvas.paste(strip, (0, 0), mask)
    return canvas


def _build_feathered_watermark(im_res, opacity=0.22, remove_black_bg=False):
    soft = ImageEnhance.Color(im_res).enhance(0.68)
    soft = ImageEnhance.Contrast(soft).enhance(0.90)
    rgba = soft.convert("RGBA")
    tw, th = rgba.size
    px = rgba.load()

    fl = int(tw * 0.30)
    fr = int(tw * 0.08)
    ft = int(th * 0.08)
    fb = int(th * 0.10)

    for yy in range(th):
        ay = 1.0
        if yy < ft:
            ay = yy / max(1, ft)
        elif yy > th - fb:
            ay = (th - yy) / max(1, fb)
        for xx in range(tw):
            ax = 1.0
            if xx < fl:
                ax = (xx / max(1, fl)) ** 1.45
            elif xx > tw - fr:
                ax = (tw - xx) / max(1, fr)

            r, g, b, _ = px[xx, yy]
            bg_alpha = 1.0
            if remove_black_bg:
                lum = max(r, g, b)
                if lum <= 18:
                    bg_alpha = 0.0
                elif lum < 55:
                    bg_alpha = (lum - 18) / (55 - 18)

            final_a = int(255 * opacity * max(0.0, min(1.0, ax * ay * bg_alpha)))
            px[xx, yy] = (r, g, b, final_a)

    r_ch, g_ch, b_ch, a_ch = rgba.split()
    a_ch = a_ch.filter(ImageFilter.GaussianBlur(radius=2.2))
    return Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))


def _render_text_block(draw, paragraphs, closing_prefix, closing_bold, x_left, max_w, text_color, footer_text=""):
    for font_size in (48, 45, 42, 39, 36):
        font_reg = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", font_size)
        font_bold = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", font_size)
        line_h = int(font_size * 1.44)
        para_gap = int(font_size * 0.96)
        wrapped = [_wrap_text(draw, p, font_reg, max_w) for p in paragraphs]
        closing_full = f"{closing_prefix}{closing_bold}".strip()
        closing_lines = _wrap_text(draw, closing_full, font_bold, max_w) if closing_full else []
        total_lines = sum(len(ls) for ls in wrapped) + (max(1, len(closing_lines)) if closing_full else 0)
        total_h = total_lines * line_h + len(wrapped) * para_gap
        if total_h <= H - 220 or font_size == 36:
            break

    y = (H - total_h) // 2 - (18 if footer_text else 0)

    for lines in wrapped:
        for i, line in enumerate(lines):
            _draw_justified(draw, line, x_left, y, max_w, font_reg, text_color, font_size, i == len(lines) - 1)
            y += line_h
        y += para_gap

    if closing_prefix or closing_bold:
        pw = draw.textbbox((0, 0), closing_prefix, font=font_reg)[2] - draw.textbbox((0, 0), closing_prefix, font=font_reg)[0] if closing_prefix else 0
        bw = draw.textbbox((0, 0), closing_bold, font=font_bold)[2] - draw.textbbox((0, 0), closing_bold, font=font_bold)[0] if closing_bold else 0
        if pw + bw <= max_w:
            if closing_prefix:
                draw.text((x_left, y), closing_prefix, font=font_reg, fill=text_color)
            if closing_bold:
                draw.text((x_left + pw, y), closing_bold, font=font_bold, fill=text_color)
        else:
            if closing_prefix:
                for line in _wrap_text(draw, closing_prefix.strip(), font_reg, max_w):
                    draw.text((x_left, y), line, font=font_reg, fill=text_color)
                    y += line_h
            if closing_bold:
                for line in _wrap_text(draw, closing_bold.strip(), font=font_bold, fill=text_color):
                    draw.text((x_left, y), line, font=font_bold, fill=text_color)
                    y += line_h

    if footer_text:
        font_footer = ImageFont.truetype(r"C:\Windows\Fonts\timesi.ttf", 30)
        draw.text((x_left, H - 96), footer_text, font=font_footer, fill=(108, 92, 74))


def render_card(
    deity: str,
    paragraphs: list,
    closing_prefix: str,
    closing_bold: str,
    out_path: Path,
    deity_image: Path = None,
    bg_floral_path: Path = None,
    opacity: float = 0.22,
    footer_text: str = "",
):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    deity = (deity or "thai_at").strip().lower()

    bg = _build_base_canvas(W, H, bg_floral_path=bg_floral_path).convert("RGBA")

    if deity in ("thai_at", "thaiat", "ton_su"):
        img_path = Path(deity_image) if deity_image else DEFAULT_IMG_THAI_AT
        im = Image.open(img_path).convert("RGB")
        iw, ih = im.size
        im_crop = im.crop((0, 0, iw, int(ih * 0.90)))
        target_h = int(H * 0.90)
        target_w = int(im_crop.size[0] * (target_h / im_crop.size[1]))
        im_res = im_crop.resize((target_w, target_h), Image.Resampling.LANCZOS)
        wm = _build_feathered_watermark(im_res, opacity=opacity, remove_black_bg=True)
        bg.alpha_composite(wm, (W - target_w + 15, (H - target_h) // 2))
    elif deity in ("hu_khong", "hukhong", "su_phu"):
        img_path = Path(deity_image) if deity_image else DEFAULT_IMG_HU_KHONG
        im = Image.open(img_path).convert("RGB")
        iw, ih = im.size
        im_crop = im.crop((0, int(ih * 0.03), iw, int(ih * 0.895)))
        target_h = int(H * 0.91)
        target_w = int(im_crop.size[0] * (target_h / im_crop.size[1]))
        im_res = im_crop.resize((target_w, target_h), Image.Resampling.LANCZOS)
        wm = _build_feathered_watermark(im_res, opacity=opacity, remove_black_bg=False)
        bg.alpha_composite(wm, (W - target_w + 25, (H - target_h) // 2))
    elif deity in ("a_di_da", "adida", "di_da", "tu_phu"):
        img_path = Path(deity_image) if deity_image else DEFAULT_IMG_A_DI_DA
        im = Image.open(img_path).convert("RGB")
        iw, ih = im.size
        # Clean stray corner cloud artifacts at top-right & top-left while preserving circular halo
        px = im.load()
        cx, cy = iw * 0.495, ih * 0.245
        r_halo_sq = (iw * 0.315) ** 2
        for yy in range(int(ih * 0.24)):
            for xx in range(iw):
                if (xx > iw * 0.68 or xx < iw * 0.06) and ((xx - cx) ** 2 + (yy - cy) ** 2 > r_halo_sq):
                    px[xx, yy] = (0, 0, 0)
        target_h = int(H * 0.90)
        target_w = int(iw * (target_h / ih))
        im_res = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        wm = _build_feathered_watermark(im_res, opacity=opacity, remove_black_bg=True)
        bg.alpha_composite(wm, (W - target_w + 20, (H - target_h) // 2))
    elif deity in ("none", "khong"):
        pass
    else:
        raise ValueError(f"Unsupported deity style: {deity}. Use 'thai_at', 'hu_khong', 'a_di_da', or 'none'.")

    final_img = bg.convert("RGB")
    draw = ImageDraw.Draw(final_img)

    # Clean, unadorned classic dark ink typography between the left floral border and right watermark
    _render_text_block(
        draw,
        paragraphs,
        closing_prefix,
        closing_bold,
        x_left=245,
        max_w=735,
        text_color=(26, 22, 18),
        footer_text=footer_text,
    )

    final_img.save(out_path, quality=95)
    print(f"SAVED: {out_path}")
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Khai thị Kim Quang Thừa — Image Card Engine")
    parser.add_argument("--json", dest="json_path", help="Path to JSON file containing a card object or list of cards")
    parser.add_argument("--out-dir", dest="out_dir", help="Output directory (default: TROLYTHIEN/15_KHAI_THI_KQT/Ket_qua/[DD.MM])")
    parser.add_argument("--deity", default="thai_at", choices=["thai_at", "hu_khong", "a_di_da", "none"], help="Deity watermark on the right")
    parser.add_argument("--opacity", type=float, default=0.22, help="Watermark opacity (default: 0.22)")
    parser.add_argument("--filename", default="Khai_Thi_KQT.png", help="Output PNG filename (single card mode)")
    parser.add_argument("--para", action="append", default=[], help="Paragraph text (repeatable)")
    parser.add_argument("--closing-prefix", default="", help="Normal prefix of closing line")
    parser.add_argument("--closing-bold", default="", help="Bold emphasis part of closing line")
    parser.add_argument("--footer", default="", help="Optional subtle bottom attribution (e.g. 'Trích khai thị từ Kim Quang Thừa')")
    args = parser.parse_args()

    today_str = datetime.datetime.now().strftime("%d.%m")
    out_dir = Path(args.out_dir) if args.out_dir else (MODULE_DIR / "Ket_qua" / today_str)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.json_path:
        with open(args.json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        items = data if isinstance(data, list) else [data]
        for idx, item in enumerate(items, 1):
            fname = item.get("filename") or f"Khai_Thi_KQT_{idx:02d}.png"
            render_card(
                deity=item.get("deity", "thai_at"),
                paragraphs=item.get("paragraphs", []),
                closing_prefix=item.get("closing_prefix", ""),
                closing_bold=item.get("closing_bold", ""),
                out_path=out_dir / fname,
                opacity=float(item.get("opacity", args.opacity)),
                footer_text=item.get("footer", args.footer),
            )
    else:
        if not args.para:
            raise SystemExit("Provide either --json or at least one --para argument.")
        render_card(
            deity=args.deity,
            paragraphs=args.para,
            closing_prefix=args.closing_prefix,
            closing_bold=args.closing_bold,
            out_path=out_dir / args.filename,
            opacity=args.opacity,
            footer_text=args.footer,
        )


if __name__ == "__main__":
    main()
