"""
Tạo trang HTML Preview / Review 1-click (offline, đơn tệp)
để đối chiếu từng trang giữa PDF tham chiếu từ Word và PDF biên dịch từ LaTeX.

Sử dụng:
    python TROLYTHIEN/engine/tao_preview_latex.py \
        --latex-pdf path/to/output.pdf \
        --ref-pdf path/to/word_ref.pdf \
        --out-html path/to/preview_doi_chieu.html \
        --title "Tên tài liệu"
"""

import argparse
import base64
import html
import json
import os
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("ERROR: Thiếu thư viện PyMuPDF (fitz). Cài bằng: pip install pymupdf", file=sys.stderr)
    sys.exit(1)


def render_pdf_to_base64_pages(pdf_path: str, dpi: int = 150) -> list[dict]:
    """Render từng trang PDF sang PNG base64 để nhúng trực tiếp vào HTML offline."""
    pages = []
    if not pdf_path or not os.path.exists(pdf_path):
        return pages
    doc = fitz.open(pdf_path)
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    for idx, page in enumerate(doc):
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img_bytes = pix.tobytes("png")
        b64 = base64.b64encode(img_bytes).decode("ascii")
        pages.append({
            "page": idx + 1,
            "width": pix.width,
            "height": pix.height,
            "data_uri": f"data:image/png;base64,{b64}",
        })
    doc.close()
    return pages


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Review Đối Chiếu: __TITLE__</title>
<style>
  :root {
    --bg: #0f172a;
    --panel: #1e293b;
    --border: #334155;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --green: #22c55e;
    --amber: #f59e0b;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
  }
  header {
    background: var(--panel);
    border-bottom: 1px solid var(--border);
    padding: 10px 16px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    justify-content: space-between;
  }
  .title-group {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .title-group h1 {
    font-size: 15px;
    margin: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 340px;
  }
  .badge {
    font-size: 12px;
    padding: 3px 8px;
    border-radius: 999px;
    background: #0ea5e922;
    color: var(--accent);
    border: 1px solid #0ea5e955;
    white-space: nowrap;
  }
  .controls {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
  button, a.btn {
    background: #334155;
    color: var(--text);
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 6px 11px;
    font-size: 13px;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    transition: background 0.15s;
  }
  button:hover, a.btn:hover { background: #475569; }
  button.active {
    background: #0284c7;
    border-color: #38bdf8;
    color: #fff;
    font-weight: 600;
  }
  a.btn.primary {
    background: #16a34a;
    border-color: #22c55e;
    color: #fff;
    font-weight: 600;
  }
  a.btn.primary:hover { background: #15803d; }
  .page-nav {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #0f172a;
    padding: 3px 8px;
    border-radius: 6px;
    border: 1px solid var(--border);
    font-size: 13px;
  }
  main {
    flex: 1;
    overflow: auto;
    padding: 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .side-by-side {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 18px;
    width: 100%;
    max-width: 1500px;
    align-items: start;
  }
  .single-view {
    display: flex;
    justify-content: center;
    width: 100%;
  }
  .pane {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }
  .pane-header {
    padding: 8px 12px;
    font-size: 13px;
    font-weight: 600;
    border-bottom: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #172033;
  }
  .pane-header.word { color: #fbbf24; }
  .pane-header.latex { color: #4ade80; }
  .img-wrap {
    padding: 12px;
    background: #0b1120;
    display: flex;
    justify-content: center;
    overflow: auto;
  }
  .img-wrap img {
    background: #fff;
    box-shadow: 0 8px 24px rgba(0,0,0,0.45);
    display: block;
    max-width: 100%;
    height: auto;
    transform-origin: top center;
  }
  .empty-page {
    padding: 60px 20px;
    color: var(--muted);
    text-align: center;
    font-size: 14px;
  }
  /* Slider overlay mode */
  .slider-container {
    position: relative;
    display: inline-block;
    background: #fff;
    box-shadow: 0 8px 28px rgba(0,0,0,0.5);
    user-select: none;
    overflow: hidden;
  }
  .slider-container img.base-img {
    display: block;
    max-width: 100%;
    height: auto;
  }
  .slider-overlay {
    position: absolute;
    top: 0;
    left: 0;
    height: 100%;
    width: 50%;
    overflow: hidden;
    border-right: 3px solid #38bdf8;
  }
  .slider-overlay img {
    display: block;
    max-width: none;
    height: 100%;
  }
  .slider-range-bar {
    margin-top: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
    background: var(--panel);
    padding: 8px 14px;
    border-radius: 8px;
    border: 1px solid var(--border);
    font-size: 13px;
  }
  .slider-range-bar input[type="range"] { width: 280px; }
  footer {
    background: var(--panel);
    border-top: 1px solid var(--border);
    padding: 8px 16px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    justify-content: space-between;
  }
  .note-box {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: 1;
    min-width: 280px;
  }
  .note-box input {
    flex: 1;
    background: #0f172a;
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
  }
  .toast {
    position: fixed;
    bottom: 64px;
    right: 20px;
    background: #16a34a;
    color: #fff;
    padding: 8px 14px;
    border-radius: 8px;
    font-size: 13px;
    display: none;
    box-shadow: 0 4px 16px rgba(0,0,0,0.4);
  }
</style>
</head>
<body>
<header>
  <div class="title-group">
    <h1>📄 __TITLE__</h1>
    <span class="badge" id="pageSummary"></span>
  </div>
  <div class="controls">
    <button id="btnSide" class="active" onclick="setMode('side')">⚖️ Song song</button>
    <button id="btnLatex" onclick="setMode('latex')">📘 Chỉ PDF LaTeX</button>
    <button id="btnSlider" onclick="setMode('slider')">🎚️ Soi trượt</button>
    <div class="page-nav">
      <button onclick="changePage(-1)" title="Trang trước (←)">◀</button>
      <span id="pageIndicator">Trang 1 / 1</span>
      <button onclick="changePage(1)" title="Trang sau (→)">▶</button>
    </div>
    <button onclick="changeZoom(-15)">−</button>
    <span id="zoomLabel" style="font-size:13px;min-width:42px;text-align:center;">100%</span>
    <button onclick="changeZoom(15)">+</button>
    <a class="btn primary" href="__PDF_HREF__" target="_blank">📄 Mở PDF LaTeX</a>
  </div>
</header>

<main id="viewport"></main>

<footer>
  <div class="note-box">
    <span style="font-size:13px;color:var(--muted);white-space:nowrap;">📝 Ghi chú sửa trang <strong id="notePageNum">1</strong>:</span>
    <input id="noteInput" type="text" placeholder="Ví dụ: Trang 1 bảng hơi lệch phải, công thức câu 3 cần căn giữa..." oninput="saveNote()">
  </div>
  <div style="display:flex;gap:8px;align-items:center;">
    <button onclick="copyAllNotes()">📋 Copy tất cả ghi chú gửi Trợ lý Thiên</button>
  </div>
</footer>
<div class="toast" id="toast">Đã copy ghi chú! Dán vào chat để Trợ lý Thiên sửa ngay.</div>

<script>
const WORD_PAGES = __WORD_PAGES_JSON__;
const LATEX_PAGES = __LATEX_PAGES_JSON__;
const MAX_PAGES = Math.max(WORD_PAGES.length, LATEX_PAGES.length, 1);

let currentPage = 1;
let currentMode = WORD_PAGES.length > 0 ? 'side' : 'latex';
let zoomPct = 100;
const notes = {};

function init() {
  const summary = WORD_PAGES.length > 0
    ? `Word: ${WORD_PAGES.length} trang | LaTeX: ${LATEX_PAGES.length} trang`
    : `LaTeX: ${LATEX_PAGES.length} trang (không có PDF tham chiếu)`;
  document.getElementById('pageSummary').textContent = summary;
  if (WORD_PAGES.length === 0) {
    document.getElementById('btnSide').style.display = 'none';
    document.getElementById('btnSlider').style.display = 'none';
  }
  updateModeButtons();
  render();
}

function updateModeButtons() {
  document.getElementById('btnSide').classList.toggle('active', currentMode === 'side');
  document.getElementById('btnLatex').classList.toggle('active', currentMode === 'latex');
  document.getElementById('btnSlider').classList.toggle('active', currentMode === 'slider');
}

function setMode(mode) {
  currentMode = mode;
  updateModeButtons();
  render();
}

function changePage(delta) {
  const next = currentPage + delta;
  if (next >= 1 && next <= MAX_PAGES) {
    currentPage = next;
    render();
  }
}

function changeZoom(delta) {
  zoomPct = Math.max(50, Math.min(200, zoomPct + delta));
  document.getElementById('zoomLabel').textContent = zoomPct + '%';
  render();
}

function saveNote() {
  const val = document.getElementById('noteInput').value.trim();
  if (val) notes[currentPage] = val;
  else delete notes[currentPage];
}

function copyAllNotes() {
  const keys = Object.keys(notes).map(Number).sort((a,b) => a - b);
  let text = '';
  if (keys.length === 0) {
    text = 'Đã review PDF LaTeX: Bố cục đạt yêu cầu.';
  } else {
    text = 'Nhờ Trợ lý Thiên chỉnh lại các điểm sau trong bản LaTeX:\n' +
      keys.map(p => `- Trang ${p}: ${notes[p]}`).join('\n');
  }
  navigator.clipboard.writeText(text).then(() => {
    const t = document.getElementById('toast');
    t.style.display = 'block';
    setTimeout(() => t.style.display = 'none', 2600);
  });
}

function render() {
  document.getElementById('pageIndicator').textContent = `Trang ${currentPage} / ${MAX_PAGES}`;
  document.getElementById('notePageNum').textContent = currentPage;
  document.getElementById('noteInput').value = notes[currentPage] || '';

  const vp = document.getElementById('viewport');
  const wPage = WORD_PAGES[currentPage - 1];
  const lPage = LATEX_PAGES[currentPage - 1];
  const imgStyle = `width: ${zoomPct}%;`;

  if (currentMode === 'side') {
    vp.innerHTML = `
      <div class="side-by-side">
        <div class="pane">
          <div class="pane-header word"><span>📝 Bản gốc Word (Tham chiếu)</span><span>Trang ${currentPage}/${WORD_PAGES.length}</span></div>
          <div class="img-wrap">
            ${wPage ? `<img src="${wPage.data_uri}" style="${imgStyle}" alt="Word page ${currentPage}">` : `<div class="empty-page">Không có trang ${currentPage} trong bản Word gốc</div>`}
          </div>
        </div>
        <div class="pane">
          <div class="pane-header latex"><span>📘 PDF biên dịch từ LaTeX</span><span>Trang ${currentPage}/${LATEX_PAGES.length}</span></div>
          <div class="img-wrap">
            ${lPage ? `<img src="${lPage.data_uri}" style="${imgStyle}" alt="LaTeX page ${currentPage}">` : `<div class="empty-page">Không có trang ${currentPage} trong bản LaTeX</div>`}
          </div>
        </div>
      </div>`;
  } else if (currentMode === 'latex') {
    vp.innerHTML = `
      <div class="single-view">
        <div class="pane" style="max-width: 960px; width: 100%;">
          <div class="pane-header latex"><span>📘 PDF biên dịch từ LaTeX</span><span>Trang ${currentPage}/${LATEX_PAGES.length}</span></div>
          <div class="img-wrap">
            ${lPage ? `<img src="${lPage.data_uri}" style="${imgStyle}" alt="LaTeX page ${currentPage}">` : `<div class="empty-page">Không có trang ${currentPage}</div>`}
          </div>
        </div>
      </div>`;
  } else if (currentMode === 'slider') {
    if (!wPage || !lPage) {
      vp.innerHTML = `<div class="empty-page">Cần có đủ cả trang Word và trang LaTeX ở trang ${currentPage} để dùng chế độ Soi trượt.</div>`;
      return;
    }
    const baseWidth = Math.round(720 * (zoomPct / 100));
    vp.innerHTML = `
      <div class="slider-container" style="width:${baseWidth}px;">
        <img class="base-img" src="${lPage.data_uri}" style="width:${baseWidth}px;" alt="LaTeX">
        <div class="slider-overlay" id="sliderOverlay" style="width:50%;">
          <img src="${wPage.data_uri}" style="width:${baseWidth}px;" alt="Word">
        </div>
      </div>
      <div class="slider-range-bar">
        <span style="color:#fbbf24;">📝 Trái: Word gốc</span>
        <input type="range" min="0" max="100" value="50" oninput="document.getElementById('sliderOverlay').style.width = this.value + '%'">
        <span style="color:#4ade80;">📘 Phải: PDF LaTeX</span>
      </div>`;
  }
}

document.addEventListener('keydown', (e) => {
  if (document.activeElement && document.activeElement.tagName === 'INPUT') return;
  if (e.key === 'ArrowLeft') changePage(-1);
  if (e.key === 'ArrowRight') changePage(1);
});

init();
</script>
</body>
</html>
"""


def build_preview_html(latex_pdf: str, out_html: str, ref_pdf: str = "", title: str = "", dpi: int = 150) -> str:
    latex_pdf_path = Path(latex_pdf).resolve()
    out_html_path = Path(out_html).resolve()
    out_html_path.parent.mkdir(parents=True, exist_ok=True)

    word_pages = render_pdf_to_base64_pages(ref_pdf, dpi=dpi) if ref_pdf else []
    latex_pages = render_pdf_to_base64_pages(str(latex_pdf_path), dpi=dpi)

    rel_pdf = os.path.relpath(latex_pdf_path, out_html_path.parent).replace("\\", "/")
    doc_title = title or latex_pdf_path.stem

    content = (
        HTML_TEMPLATE
        .replace("__TITLE__", html.escape(doc_title))
        .replace("__PDF_HREF__", html.escape(rel_pdf))
        .replace("__WORD_PAGES_JSON__", json.dumps(word_pages))
        .replace("__LATEX_PAGES_JSON__", json.dumps(latex_pages))
    )
    out_html_path.write_text(content, encoding="utf-8")
    return str(out_html_path)


def main():
    parser = argparse.ArgumentParser(description="Tạo file preview_doi_chieu.html so sánh Word vs LaTeX PDF.")
    parser.add_argument("--latex-pdf", required=True, help="Đường dẫn PDF biên dịch từ LaTeX")
    parser.add_argument("--ref-pdf", default="", help="Đường dẫn PDF tham chiếu xuất từ Word (tùy chọn)")
    parser.add_argument("--out-html", required=True, help="Đường dẫn file HTML đầu ra")
    parser.add_argument("--title", default="", help="Tiêu đề hiển thị")
    parser.add_argument("--dpi", type=int, default=150, help="Độ phân giải ảnh render (mặc định 150)")
    args = parser.parse_args()

    out = build_preview_html(args.latex_pdf, args.out_html, args.ref_pdf, args.title, args.dpi)
    print(f"OK: Đã tạo preview tại {out}")


if __name__ == "__main__":
    main()
