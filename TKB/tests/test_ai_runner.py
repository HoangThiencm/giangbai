"""Kiểm thử tự động cầu nối 'Dùng AI xếp TKB' (core/ai_runner.py)."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.ai_runner import build_ai_tkb_prompt, find_agy, validate_ai_output
from core.sample_data import build_demo_two_shifts_16
from core.solver import solve_schedule
from core.storage import save_project


def test_ai_runner_contract() -> None:
    agy = find_agy()
    print(f"agy.exe detected: {agy or '(chưa cài trên PATH)'}")

    proj = build_demo_two_shifts_16()
    proj.rules.random_seed = 77
    proj.rules.beautify_seconds = 1
    res = solve_schedule(proj)
    assert res.is_complete

    with tempfile.TemporaryDirectory() as td:
        in_p = Path(td) / "in.tkb.json"
        out_p = Path(td) / "out.tkb.json"
        prompt = build_ai_tkb_prompt(in_p, out_p, "Ưu tiên cô GV Toán 1 nghỉ thứ 2")
        assert "audit_schedule" in prompt and "Ưu tiên cô GV Toán 1" in prompt

        # 1. Trường hợp AI trả về nghiệm hợp lệ -> phải PASS kiểm định độc lập
        proj_ok = build_demo_two_shifts_16()
        proj_ok.result = res
        save_project(proj_ok, out_p)
        ok, validated, msg = validate_ai_output(proj, out_p)
        assert ok and validated is not None and validated.audit.hard_violations == 0, msg

        # 2. Trường hợp AI trả về lịch bị trùng GV (cố tình làm hỏng 2 tiết thường) -> phải CHẶN tuyệt đối!
        reg = [x for x in res.lessons if not x.is_fixed and x.teacher_id]
        reg[0].day = reg[1].day
        reg[0].session = reg[1].session
        reg[0].period = reg[1].period
        reg[0].teacher_id = reg[1].teacher_id
        proj_ok.result = res
        save_project(proj_ok, out_p)
        ok_bad, _, msg_bad = validate_ai_output(proj, out_p)
        assert not ok_bad, "Phải chặn kết quả AI khi có lỗi cứng trùng lịch!"
        print(f"[PASS] AI Runner contract & independent hard-gate validation (blocked bad output: {msg_bad})")


if __name__ == "__main__":
    test_ai_runner_contract()
    print("test_ai_runner: ALL PASS")
