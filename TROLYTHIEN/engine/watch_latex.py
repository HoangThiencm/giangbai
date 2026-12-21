"""
Theo dõi file main.tex: mỗi khi lưu (Ctrl+S trong Antigravity),
tự động biên dịch bằng XeLaTeX và cập nhật file PDF đích.

Cách chạy:
    python TROLYTHIEN/engine/watch_latex.py <đường_dẫn_main.tex> [đường_dẫn_file_pdf_đích]
"""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


def compile_tex(tex_path: Path, out_pdf: Path):
    tex_dir = tex_path.parent
    tmp_dir = Path("TROLYTHIEN/TEMP/latex_watch").resolve()
    tmp_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    # Bảo đảm MiKTeX có trong PATH
    miktex_bin = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "MiKTeX" / "miktex" / "bin" / "x64"
    if miktex_bin.exists() and str(miktex_bin) not in env.get("PATH", ""):
        env["PATH"] = str(miktex_bin) + os.pathsep + env.get("PATH", "")

    print(f"[{time.strftime('%H:%M:%S')}] Đang biên dịch {tex_path.name} bằng XeLaTeX...")
    cmd = [
        "xelatex",
        "-interaction=nonstopmode",
        f"-output-directory={tmp_dir}",
        tex_path.name,
    ]
    r1 = subprocess.run(cmd, cwd=tex_dir, env=env, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    r2 = subprocess.run(cmd, cwd=tex_dir, env=env, capture_output=True, text=True, encoding="utf-8", errors="ignore")

    built_pdf = tmp_dir / f"{tex_path.stem}.pdf"
    if built_pdf.exists() and r2.returncode == 0:
        shutil.copy2(built_pdf, out_pdf)
        print(f"[{time.strftime('%H:%M:%S')}] ✅ Thành công -> {out_pdf}")
    else:
        print(f"[{time.strftime('%H:%M:%S')}] ❌ Lỗi biên dịch (rc={r2.returncode}). Xem log tại {tmp_dir / (tex_path.stem + '.log')}")


def main():
    if len(sys.argv) < 2:
        print("Sử dụng: python TROLYTHIEN/engine/watch_latex.py <main.tex> [output.pdf]")
        sys.exit(1)

    tex_path = Path(sys.argv[1]).resolve()
    if not tex_path.exists():
        print(f"Không tìm thấy file: {tex_path}")
        sys.exit(1)

    out_pdf = Path(sys.argv[2]).resolve() if len(sys.argv) >= 3 else tex_path.with_suffix(".pdf")
    print(f"👀 Đang theo dõi {tex_path} (nhấn Ctrl+C để dừng)...")
    last_mtime = 0.0

    while True:
        try:
            mtime = tex_path.stat().st_mtime
            if mtime != last_mtime:
                last_mtime = mtime
                compile_tex(tex_path, out_pdf)
            time.sleep(1.0)
        except KeyboardInterrupt:
            print("\nĐã dừng theo dõi.")
            break


if __name__ == "__main__":
    main()
