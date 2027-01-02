"""Bộ quét kỹ thuật tất định (Lớp 1 - Python) cho tác vụ Duyệt KHBD (Tab 8).

Mục tiêu:
- Chạy 100% cục bộ bằng Python (pymupdf + python-docx) TRƯỚC KHI gọi AI (ACLI).
- Quét toàn bộ 100% tệp .pdf / .docx trong nguồn đầu vào theo thứ tự cố định.
- Tính mã băm SHA-256, đếm chính xác lỗi font công thức/ký hiệu góc kèm số trang,
  kiểm tra mã/nội dung Khung Năng lực số (NLS) và định dạng In đậm + In nghiêng thực tế,
  kiểm tra Header/Footer và trích danh mục bài học.
- Xuất tệp khóa kết quả `ket_qua_quet_cung.json` (không chứa timestamp biến thiên để
  chạy lại trên cùng bộ tệp luôn cho kết quả giống hệt nhau 100%).
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


# Các ký tự lỗi font công thức MathType / ký hiệu góc / mã hóa hỏng thường gặp khi xuất PDF/Word
_BAD_FONT_CHARS: set[str] = {
    "\u0307",  # COMBINING DOT ABOVE (thường gặp do vỡ dấu góc / ký hiệu toán)
    "\u0308",  # COMBINING DIAERESIS
    "\u22a5",  # UP TACK ⊥ bị dính sai chỗ như D⊥, A⊥ (kiểm tra ngữ cảnh bên dưới)
    "\u00b5",  # MICRO SIGN µ lỗi font
    "\u0227",  # ȧ
    "\u1e41",  # ṁ
    "\u1e8b",  # ẋ
    "\u1e8f",  # ẏ
    "\uf0d0",  # Symbol PUA ∠ bị lỗi
    "\uf0d1",  # Symbol PUA
    "\uf0b0",  # Symbol PUA °
    "\ufffd",  # REPLACEMENT CHARACTER 
}

# Các ký tự luôn coi là nghi lỗi font mã hóa (LOẠI BỎ hoàn toàn U+FFFD và PUA \uf0xx
# vì PDF xuất từ MathType/Symbol thiếu ToUnicode CMap luôn trích xuất ra U+FFFD dù hiển thị 100% bình thường!)
_ALWAYS_BAD_CHARS: set[str] = {
    "\u0307",
    "\u0308",
    "\u00b5",
    "\u0227",
    "\u1e41",
    "\u1e8b",
    "\u1e8f",
}

# Mẫu ⊥ dính liền vào chữ cái không có khoảng trắng (VD: D⊥, A⊥, góc bị vỡ thành ký hiệu vuông góc)
_CORRUPT_PERP_RE = re.compile(r"[A-Za-zÀ-ỹ]\u22a5|\u22a5[A-Za-zÀ-ỹ]")

# Mẫu mã Năng lực số (VD: 1.1.TC1a, 2.3.TC2b, 5.2.TC1...)
_NLS_CODE_RE = re.compile(r"\b\d+\.\d+\.TC\d[a-z]?\b", re.IGNORECASE)
_NLS_KEYWORD_RE = re.compile(
    r"(năng\s+lực\s+số|khung\s+năng\s+lực\s+số|\bmã\s*nls\b|\bnls\s*:)",
    re.IGNORECASE,
)

# Mẫu nhận diện tiêu đề bài học / chủ đề / tiết
_LESSON_RE = re.compile(
    r"(?:^|\s)((?:BÀI|CHỦ\s*ĐỀ|CHƯƠNG|ÔN\s*TẬP|KIỂM\s*TRA)\s*(?:\d+|[IVX]+)?\s*[:.\-–]?\s*[^\n]{3,90})",
    re.IGNORECASE,
)

# Các tiền tố tệp kết quả xuất ra (bỏ qua nếu thư mục xuất trùng thư mục đầu vào)
_SKIP_PREFIXES = (
    "~$",
    "bien_ban_",
    "cap_nhat_he_thong_",
    "phieu_nhan_xet_",
    "ket_qua_",
    "so_theo_doi_",
)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _should_skip_file(path: Path) -> bool:
    name_low = path.name.lower()
    if any(name_low.startswith(p) for p in _SKIP_PREFIXES):
        return True
    return False


def _collect_target_files(input_path: Path) -> list[Path]:
    if not input_path.exists():
        return []
    if input_path.is_file():
        if input_path.suffix.lower() in {".pdf", ".docx"} and not _should_skip_file(input_path):
            return [input_path]
        return []
    found: list[Path] = []
    for p in input_path.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".pdf", ".docx"} and not _should_skip_file(p):
            found.append(p)
    found.sort(key=lambda x: str(x.relative_to(input_path)).lower().replace("\\", "/"))
    return found


def _find_font_errors_in_text(text: str) -> list[str]:
    """Trả về danh sách mã ký tự lỗi font phát hiện được trong 1 dòng/đoạn."""
    codes: list[str] = []
    for ch in text:
        if ch in _ALWAYS_BAD_CHARS:
            code = f"U+{ord(ch):04X}"
            if code not in codes:
                codes.append(code)
    if _CORRUPT_PERP_RE.search(text):
        if "U+22A5(dính chữ)" not in codes:
            codes.append("U+22A5(dính chữ)")
    return codes


def _clean_snippet(text: str, limit: int = 90) -> str:
    s = re.sub(r"\s+", " ", (text or "")).strip()
    return s[:limit] + ("…" if len(s) > limit else "")


def _audit_pdf(path: Path) -> dict[str, Any]:
    import pymupdf as fitz

    doc = fitz.open(str(path))
    page_count = len(doc)
    font_errors: list[dict[str, Any]] = []
    seen_err: set[tuple[int, str]] = set()

    nls_codes: set[str] = set()
    nls_mentions = 0
    nls_bold_italic_hits = 0
    nls_unformatted_pages: set[int] = set()
    nls_formatted_pages: set[int] = set()

    header_footer_hits = 0
    lessons: list[str] = []
    seen_lessons: set[str] = set()
    full_text_parts: list[str] = []

    try:
        for idx in range(page_count):
            page_no = idx + 1
            page = doc[idx]
            rect = page.rect
            top_cut = rect.height * 0.12
            bot_cut = rect.height * 0.88

            pdict = page.get_text("dict")
            page_has_hf = False

            for blk in pdict.get("blocks", []):
                if blk.get("type") != 0:
                    continue
                for line in blk.get("lines", []):
                    spans = line.get("spans", [])
                    if not spans:
                        continue
                    line_text = "".join(sp.get("text", "") for sp in spans).strip()
                    if not line_text:
                        continue
                    full_text_parts.append(line_text)

                    # 1. Header / Footer check
                    bbox = line.get("bbox", (0, 0, 0, 0))
                    if bbox[1] < top_cut or bbox[3] > bot_cut:
                        low = line_text.lower()
                        if any(k in low for k in ("trường", "giáo viên", "năm học", "trang", "tổ ", "khbd", "toán", "tin học")) or re.fullmatch(r"\d{1,3}", line_text):
                            page_has_hf = True

                    # 2. Lỗi font công thức / góc
                    bad_codes = _find_font_errors_in_text(line_text)
                    if bad_codes:
                        snip = _clean_snippet(line_text)
                        key = (page_no, snip)
                        if key not in seen_err:
                            seen_err.add(key)
                            font_errors.append({
                                "page": page_no,
                                "codes": bad_codes,
                                "snippet": snip,
                            })

                    # 3. Mã & nội dung Năng lực số (NLS) + kiểm tra Bold+Italic thực tế
                    found_codes = [m.group(0).upper() for m in _NLS_CODE_RE.finditer(line_text)]
                    has_nls_kw = bool(_NLS_KEYWORD_RE.search(line_text))
                    if found_codes or has_nls_kw:
                        nls_mentions += 1
                        for c in found_codes:
                            nls_codes.add(c)
                        line_has_bi = False
                        for sp in spans:
                            st = (sp.get("text") or "").strip()
                            if not st:
                                continue
                            flags = int(sp.get("flags", 0))
                            fname = (sp.get("font") or "").lower()
                            is_bold = bool(flags & 16) or ("bold" in fname) or ("black" in fname) or ("demi" in fname)
                            is_italic = bool(flags & 2) or ("italic" in fname) or ("oblique" in fname)
                            if is_bold and is_italic:
                                line_has_bi = True
                                break
                        if line_has_bi:
                            nls_bold_italic_hits += 1
                            nls_formatted_pages.add(page_no)
                        else:
                            nls_unformatted_pages.add(page_no)

                    # 4. Tiêu đề bài học
                    if len(lessons) < 25 and len(line_text) <= 110:
                        m_les = _LESSON_RE.match(line_text)
                        if m_les:
                            cand = _clean_snippet(line_text, 95)
                            if cand.lower() not in seen_lessons:
                                seen_lessons.add(cand.lower())
                                lessons.append(f"Tr.{page_no}: {cand}")

            if page_has_hf:
                header_footer_hits += 1
    finally:
        doc.close()

    joined = "\n".join(full_text_parts).lower()
    cv5512_markers = {
        "muc_tieu": "mục tiêu" in joined,
        "thiet_bi": "thiết bị" in joined,
        "tien_trinh": "tiến trình" in joined,
        "hoat_dong": "hoạt động" in joined,
    }
    return {
        "page_count": page_count,
        "font_error_count": len(font_errors),
        "font_errors": font_errors[:30],
        "nls_mentions": nls_mentions,
        "nls_codes": sorted(nls_codes),
        "nls_bold_italic_hits": nls_bold_italic_hits,
        "nls_formatted_pages": sorted(nls_formatted_pages),
        "nls_unformatted_pages": sorted(nls_unformatted_pages),
        "has_header_footer": header_footer_hits > 0,
        "header_footer_pages": header_footer_hits,
        "cv5512_markers": cv5512_markers,
        "lessons_detected": lessons,
    }


def _para_bold_italic(para) -> bool:
    """Kiểm tra đoạn văn bản .docx có run nào vừa in đậm vừa in nghiêng không."""
    p_style_bold = bool(getattr(getattr(para.style, "font", None), "bold", False))
    p_style_italic = bool(getattr(getattr(para.style, "font", None), "italic", False))
    for run in para.runs:
        if not (run.text or "").strip():
            continue
        b = run.bold if run.bold is not None else p_style_bold
        it = run.italic if run.italic is not None else p_style_italic
        if b and it:
            return True
    return False


def _audit_docx(path: Path) -> dict[str, Any]:
    from docx import Document

    doc = Document(str(path))
    all_paras = list(doc.paragraphs)
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                all_paras.extend(cell.paragraphs)

    font_errors: list[dict[str, Any]] = []
    seen_err: set[str] = set()
    nls_codes: set[str] = set()
    nls_mentions = 0
    nls_bold_italic_hits = 0
    nls_unformatted_locs: list[int] = []
    nls_formatted_locs: list[int] = []
    lessons: list[str] = []
    seen_lessons: set[str] = set()
    full_text_parts: list[str] = []

    for idx, p in enumerate(all_paras, start=1):
        txt = (p.text or "").strip()
        if not txt:
            continue
        full_text_parts.append(txt)

        bad_codes = _find_font_errors_in_text(txt)
        if bad_codes:
            snip = _clean_snippet(txt)
            if snip not in seen_err:
                seen_err.add(snip)
                font_errors.append({
                    "page": f"Đoạn {idx}",
                    "codes": bad_codes,
                    "snippet": snip,
                })

        found_codes = [m.group(0).upper() for m in _NLS_CODE_RE.finditer(txt)]
        has_nls_kw = bool(_NLS_KEYWORD_RE.search(txt))
        if found_codes or has_nls_kw:
            nls_mentions += 1
            for c in found_codes:
                nls_codes.add(c)
            if _para_bold_italic(p):
                nls_bold_italic_hits += 1
                nls_formatted_locs.append(idx)
            else:
                nls_unformatted_locs.append(idx)

        if len(lessons) < 25 and len(txt) <= 110:
            m_les = _LESSON_RE.match(txt)
            if m_les:
                cand = _clean_snippet(txt, 95)
                if cand.lower() not in seen_lessons:
                    seen_lessons.add(cand.lower())
                    lessons.append(cand)

    has_hf = False
    for sec in doc.sections:
        htxt = " ".join((p.text or "").strip() for p in sec.header.paragraphs).strip()
        ftxt = " ".join((p.text or "").strip() for p in sec.footer.paragraphs).strip()
        if htxt or ftxt:
            has_hf = True
            break

    joined = "\n".join(full_text_parts).lower()
    cv5512_markers = {
        "muc_tieu": "mục tiêu" in joined,
        "thiet_bi": "thiết bị" in joined,
        "tien_trinh": "tiến trình" in joined,
        "hoat_dong": "hoạt động" in joined,
    }
    return {
        "page_count": max(1, len(all_paras) // 35),
        "paragraph_count": len(all_paras),
        "font_error_count": len(font_errors),
        "font_errors": font_errors[:30],
        "nls_mentions": nls_mentions,
        "nls_codes": sorted(nls_codes),
        "nls_bold_italic_hits": nls_bold_italic_hits,
        "nls_formatted_pages": nls_formatted_locs[:15],
        "nls_unformatted_pages": nls_unformatted_locs[:15],
        "has_header_footer": has_hf,
        "header_footer_pages": 1 if has_hf else 0,
        "cv5512_markers": cv5512_markers,
        "lessons_detected": lessons,
    }


def _classify_subject_type(file_name: str, teacher_folder: str = "") -> str:
    """Phân loại nhóm tệp để không bắt lỗi oan nhãn NLS cho Phụ đạo / Bồi dưỡng / Tin học."""
    low = f"{teacher_folder} {file_name}".lower()
    if any(k in low for k in ("phụ đạo", "phu dao", "phu đạo", "bồi dưỡng", "boi duong", "hsg", "ôn thi", "on thi")):
        return "PHU_DAO_BOI_DUONG"
    if any(k in low for k in ("tin học", "tin hoc", "tinhọc", "tinhoc")):
        return "TIN_HOC"
    if any(k in low for k in ("hđtn", "hdtn", "hoạt động trải nghiệm")):
        return "HDTN"
    return "CHINH_KHOA"


def _compute_hard_verdict(metrics: dict[str, Any], subject_type: str = "CHINH_KHOA") -> tuple[str, list[str]]:
    """Tạo tín hiệu kỹ thuật Lớp 1 khách quan — KHÔNG tự ý trả hồ sơ oan vì lỗi trích xuất text MathType PDF hay chưa đối chiếu Phụ lục 3."""
    notes: list[str] = []
    fc = int(metrics.get("font_error_count", 0))
    nls_m = int(metrics.get("nls_mentions", 0))
    nls_bi = int(metrics.get("nls_bold_italic_hits", 0))

    # 1. Lỗi font công thức: KHÔNG BAO GIỜ tự khóa TRẢ HỒ SƠ chỉ dựa trên text extraction PDF
    # vì MathType/Symbol nhúng trong PDF thường trích xuất text sai dù hình ảnh hiển thị vẫn hoàn hảo.
    hard_status = "DA_DO_KY_THUAT"
    if fc >= 5:
        pages = sorted({str(e.get("page")) for e in metrics.get("font_errors", [])})
        notes.append(
            f"[NGHI LỖI FONT — {fc} vị trí text tại: {', '.join(pages[:10])}] → CHỈ LÀ TÍN HIỆU THAM KHẢO! "
            "TUYỆT ĐỐI KHÔNG tự trả hồ sơ nếu chưa mở ảnh trang PDF (get_pixmap) xác nhận hiển thị thực sự bị vỡ/không đọc được (tránh bắt oan công thức MathType)."
        )
    elif fc > 0:
        pages = sorted({str(e.get("page")) for e in metrics.get("font_errors", [])})
        notes.append(
            f"Có {fc} vị trí text lạ tại {', '.join(pages)} (có thể do trích xuất MathType PDF — không bắt lỗi nếu hiển thị bình thường)."
        )

    # 2. Nhãn Khung Năng lực số (NLS): PHẢI tôn trọng loại môn học & Phụ lục 3
    if subject_type == "PHU_DAO_BOI_DUONG":
        notes.append("Nhóm PHỤ ĐẠO / BỒI DƯỠNG: KHÔNG bắt buộc tích hợp Khung Năng lực số (NLS) — tuyệt đối không trả hồ sơ vì thiếu NLS.")
    elif subject_type == "TIN_HOC":
        notes.append("Môn TIN HỌC chính khóa (môn chủ đạo về Năng lực số): KHÔNG bắt buộc gắn nhãn chữ 'Năng lực số' in đậm nghiêng như môn Toán — đối chiếu theo Phụ lục 3 môn Tin học.")
    else:
        if nls_m == 0:
            notes.append(
                "Python đo được 0 vị trí ghi nhãn NLS trong tệp. AI BẮT BUỘC đối chiếu Phụ lục 3 cho đúng các bài trong tệp này: "
                "CHỈ kết luận thiếu NLS nếu Phụ lục 3 thực sự có phân bổ mã NLS cho ít nhất 1 bài trong đợt duyệt này mà GV không soạn; "
                "nếu các bài trong đợt này theo Phụ lục 3 KHÔNG phân bổ NLS (hoặc chỉ ôn tập/kiểm tra) thì ĐẠT, không được trả oan."
            )
        elif nls_bi == 0:
            notes.append(
                f"Có {nls_m} vị trí mã/nội dung NLS nhưng chưa định dạng In đậm + In nghiêng → Nếu nhắc lần đầu: DUYỆT KHÁ + nhắc sửa (chỉ trả nếu tháng trước đã nhắc rồi)."
            )
        else:
            notes.append(f"Đã có {nls_m} vị trí NLS (trong đó {nls_bi} vị trí có định dạng In đậm + In nghiêng).")

    if not metrics.get("has_header_footer", False):
        notes.append("Chưa thấy Header/Footer (tên trường/GV/số trang) → Nhắc bổ sung theo Phụ lục 4.")

    return hard_status, notes


def run_deterministic_khbd_audit(
    input_path: str | Path,
    output_dir: str | Path,
) -> tuple[Path | None, dict[str, Any], str]:
    """Quét toàn bộ tệp KHBD trong `input_path`, lưu `ket_qua_quet_cung.json` tại `output_dir`.

    Trả về `(json_path, report_dict, summary_for_prompt)`.
    """
    src = Path(input_path)
    out = Path(output_dir)
    files = _collect_target_files(src)

    records: list[dict[str, Any]] = []
    for fpath in files:
        rel = fpath.name if src.is_file() else str(fpath.relative_to(src)).replace("\\", "/")
        parts = rel.split("/")
        teacher_folder = parts[0] if len(parts) >= 2 else ""

        subject_type = _classify_subject_type(fpath.name, teacher_folder)
        rec: dict[str, Any] = {
            "relative_path": rel,
            "file_name": fpath.name,
            "teacher_folder": teacher_folder,
            "subject_type": subject_type,
            "ext": fpath.suffix.lower(),
            "sha256": _sha256_file(fpath),
        }
        try:
            if fpath.suffix.lower() == ".pdf":
                metrics = _audit_pdf(fpath)
            else:
                metrics = _audit_docx(fpath)
            verdict, reasons = _compute_hard_verdict(metrics, subject_type)
            rec.update(metrics)
            rec["hard_status"] = verdict
            rec["hard_reasons"] = reasons
        except Exception as exc:
            rec["error"] = str(exc)
            rec["hard_status"] = "LOI_DOC_TEP"
            rec["hard_reasons"] = [f"Không đọc được tệp bằng Python: {exc}"]
        records.append(rec)

    summary_counts = {
        "total_files": len(records),
        "LOI_FONT_NANG": sum(1 for r in records if r.get("hard_status") == "LOI_FONT_NANG"),
        "DA_DO_KY_THUAT": sum(1 for r in records if r.get("hard_status") == "DA_DO_KY_THUAT"),
        "LOI_DOC_TEP": sum(1 for r in records if r.get("hard_status") == "LOI_DOC_TEP"),
    }

    report: dict[str, Any] = {
        "schema_version": "khbd_audit_layer1_v1",
        "source_path": str(src.resolve()) if src.exists() else str(src),
        "summary": summary_counts,
        "files": records,
    }

    json_path: Path | None = None
    try:
        out.mkdir(parents=True, exist_ok=True)
        json_path = (out / "ket_qua_quet_cung.json").resolve()
        json_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
    except OSError:
        json_path = None

    # Dựng bảng tóm tắt ngắn gọn để nhúng trực tiếp vào prompt cho ACLI
    lines: list[str] = [
        f"TỔNG SỐ TỆP KHBD ĐÃ ĐO ĐẠC KỸ THUẬT LỚP 1 BẰNG PYTHON: {summary_counts['total_files']} tệp "
        f"(Lỗi font hàng loạt ≥ 5 chỗ: {summary_counts['LOI_FONT_NANG']} | Đã đo xong chờ AI thẩm định chuyên môn + đối chiếu Phụ lục 3: {summary_counts['DA_DO_KY_THUAT']})."
    ]
    if json_path is not None:
        lines.append(f"Tệp báo cáo đo đạc JSON đầy đủ (có trích dẫn nguyên văn từng lỗi & số trang): `{json_path}`")
    for idx, r in enumerate(records, start=1):
        st = r.get("hard_status", "?")
        stype = r.get("subject_type", "CHINH_KHOA")
        fc = r.get("font_error_count", 0)
        nls_m = r.get("nls_mentions", 0)
        nls_bi = r.get("nls_bold_italic_hits", 0)
        codes = ", ".join(r.get("nls_codes", [])[:6]) or "không có mã"
        reason_str = " ; ".join(r.get("hard_reasons", []))
        lines.append(
            f"  {idx}. [{st} | {stype}] `{r['relative_path']}` ({r.get('page_count', '?')} tr.) "
            f"| Lỗi font: {fc} | NLS: {nls_m} (đậm+nghiêng: {nls_bi}; mã: {codes}) | Ghi chú đo đạc: {reason_str}"
        )
    return json_path, report, "\n".join(lines)
