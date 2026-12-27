"""Kiểm thử toàn diện 8 kịch bản Solver, Beautifier, Diagnostics và Chỉnh tay TKB."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.beautifier import apply_manual_move, audit_schedule, build_teacher_scorecard, evaluate_manual_move
from core.diagnostics import run_diagnostics
from core.models import FixedSlot, LinkedLessonGroup, PinnedLesson, SubjectGroupRule, slot_key
from core.sample_data import (
    build_demo_large_30,
    build_demo_two_sessions_branch_12,
    build_demo_two_shifts_16,
)
from core.solver import solve_portfolio, solve_schedule
from core.storage import load_project, save_project


def test_scenario_1_two_shifts_16() -> None:
    proj = build_demo_two_shifts_16()
    proj.rules.random_seed = 101
    proj.rules.beautify_seconds = 2
    res = solve_schedule(proj)
    assert res.is_complete, f"Demo 1 chưa xếp đủ: {res.placed_periods}/{res.total_required_periods}"
    assert res.audit.hard_violations == 0, f"Lỗi cứng Demo 1: {res.audit.items}"
    assert res.audit.class_holes == 0 and res.audit.class_start_late == 0, f"Lớp bị lủng/trống tiết đầu: holes={res.audit.class_holes}, late={res.audit.class_start_late}"
    print(f"[PASS] Kịch bản 1 (2 ca 16 lớp): {res.placed_periods}/{res.total_required_periods}t, score={res.audit.score}, t_gaps={res.audit.teacher_gaps}, t_orph={res.audit.teacher_orphans}, {res.elapsed_ms}ms")


def test_scenario_2_two_sessions_2campuses_s14_c710() -> None:
    proj = build_demo_two_sessions_branch_12()
    proj.rules.random_seed = 202
    proj.rules.beautify_seconds = 2
    res = solve_schedule(proj)
    assert res.is_complete, f"Demo 2 chưa xếp đủ: {res.placed_periods}/{res.total_required_periods}"
    assert res.audit.hard_violations == 0, f"Lỗi cứng Demo 2: {[i.message for i in res.audit.items if i.severity=='error']}"
    assert res.audit.class_holes == 0 and res.audit.class_start_late == 0
    # Xác nhận chỉ số tiết đúng Sáng 1..4 và Chiều 7..10, không có tiết nào rơi vào Chiều T4 bị khóa
    for ls in res.lessons:
        if ls.session == "morning":
            assert 1 <= ls.period <= 4, f"Sai tiết sáng: {ls.period}"
        else:
            assert 7 <= ls.period <= 10, f"Sai tiết chiều: {ls.period}"
            assert ls.day != "T4", "Vi phạm ô khóa Chiều T4!"
    print(f"[PASS] Kịch bản 2 (2 buổi + 2 phân hiệu, Sáng 1-4 Chiều 7-10): {res.placed_periods}/{res.total_required_periods}t, score={res.audit.score}, cross_cp={res.audit.teacher_cross_campus_days}, {res.elapsed_ms}ms")


def test_scenario_3_custom_grid_s15_c610_min_gap() -> None:
    proj = build_demo_two_sessions_branch_12()
    proj.school.time_grid.apply_preset("s1_5_c6_10")
    # Giữ Chào cờ T2S1 và Sinh hoạt T6C10
    proj.school.time_grid.fixed_slots = [
        FixedSlot(id="fx1", label="Chào cờ", day="T2", session="morning", period=1, scope="all", use_homeroom_teacher=False),
        FixedSlot(id="fx2", label="Sinh hoạt lớp", day="T6", session="afternoon", period=10, scope="all", use_homeroom_teacher=True),
    ]
    proj.school.campus_travel.policy = "min_gap"
    proj.school.campus_travel.min_gap_periods = 1
    proj.rules.random_seed = 303
    proj.rules.beautify_seconds = 2
    res = solve_schedule(proj)
    assert res.is_complete
    assert res.audit.hard_violations == 0
    for ls in res.lessons:
        if ls.session == "morning":
            assert 1 <= ls.period <= 5
        else:
            assert 6 <= ls.period <= 10
    print(f"[PASS] Kịch bản 3 (2 phân hiệu min_gap=1, Sáng 1-5 Chiều 6-10): {res.placed_periods}/{res.total_required_periods}t, score={res.audit.score}, {res.elapsed_ms}ms")


def test_scenario_4_mixed_mode_and_pinned() -> None:
    proj = build_demo_two_sessions_branch_12()
    # Chuyển lớp 8A1, 9A1 sang chỉ học Sáng (trường hỗn hợp) với khối lượng vừa đủ buổi sáng
    proj.school.operating_mode = "mixed"
    proj.school.time_grid.apply_preset("s1_5_c6_10")
    proj.school.time_grid.days = ["T2", "T3", "T4", "T5", "T6", "T7"]
    proj.school.time_grid.disabled_slots = [slot_key("T7", "afternoon", p) for p in range(6, 11)]
    proj.school.time_grid.fixed_slots = [
        FixedSlot(id="fx1", label="Chào cờ", day="T2", session="morning", period=1, scope="all", use_homeroom_teacher=False),
    ]
    for c in proj.classes:
        if c.name in ("8A1", "9A1"):
            c.study_mode = "morning"
    proj.rules.random_seed = 404
    proj.rules.beautify_seconds = 1
    res1 = solve_schedule(proj)
    assert res1.is_complete and res1.audit.hard_violations == 0

    # Ghim 6 tiết từ kết quả 1 rồi xếp lại lần 2 -> 6 tiết ghim phải giữ nguyên 100% vị trí
    reg = [ls for ls in res1.lessons if not ls.is_fixed and ls.block_size == 1][:6]
    proj.pinned_lessons = [
        PinnedLesson(assignment_id=x.assignment_id, day=x.day, session=x.session, period=x.period, room=x.room)
        for x in reg
    ]
    proj.rules.random_seed = 999
    res2 = solve_schedule(proj)
    assert res2.is_complete and res2.audit.hard_violations == 0
    for pin in proj.pinned_lessons:
        matched = [
            ls for ls in res2.lessons
            if ls.assignment_id == pin.assignment_id and ls.day == pin.day and ls.session == pin.session and ls.period == pin.period
        ]
        assert matched, f"Tiết ghim bị dịch chuyển: {pin}"
    print(f"[PASS] Kịch bản 4 (Trường hỗn hợp + Ghim 6 tiết): giữ nguyên 6/6 tiết ghim, score={res2.audit.score}")


def test_scenario_5_large_30_classes() -> None:
    proj = build_demo_large_30()
    proj.rules.random_seed = 505
    proj.rules.beautify_seconds = 3
    res = solve_schedule(proj)
    assert res.is_complete, f"Demo 30 lớp chưa xếp đủ: {res.placed_periods}/{res.total_required_periods}"
    assert res.audit.hard_violations == 0, f"Lỗi cứng 30 lớp: {res.audit.hard_violations}"
    assert res.audit.class_holes == 0 and res.audit.class_start_late == 0
    print(f"[PASS] Kịch bản 5 (Trường lớn 30 lớp CT2018): {res.placed_periods}/{res.total_required_periods}t, score={res.audit.score}, t_gaps={res.audit.teacher_gaps}, {res.elapsed_ms}ms")


def test_scenario_6_diagnostics_infeasible() -> None:
    proj = build_demo_two_shifts_16()
    # Cố tình gán 2 lớp chung 1 GVCN cùng tiết SHL cố định
    proj.classes[0].homeroom_teacher_id = proj.teachers[0].id
    proj.classes[1].homeroom_teacher_id = proj.teachers[0].id
    # Cố tình tăng số tiết vượt dung lượng lớp
    proj.assignments[0].periods = 25
    rep = run_diagnostics(proj)
    assert not rep.ok
    cats = {e.category for e in rep.errors}
    assert "fixed" in cats and "class" in cats, f"Categories detected: {cats}"
    print(f"[PASS] Kịch bản 6 (Tiền kiểm phát hiện lỗi cứng): bắt {len(rep.errors)} lỗi ({', '.join(sorted(cats))})")


def test_scenario_7_manual_move_colors() -> None:
    proj = build_demo_two_shifts_16()
    proj.rules.random_seed = 707
    proj.rules.beautify_seconds = 1
    res = solve_schedule(proj)
    assert res.is_complete

    # Tìm 1 tiết đơn của lớp đầu tiên
    cid = proj.classes[0].id
    c_lessons = [ls for ls in res.lessons if ls.class_id == cid and not ls.is_fixed and ls.block_size == 1]
    src = c_lessons[0]
    # Kiểm tra ô cố định Chào cờ phải trả về ĐỎ
    ev_red = evaluate_manual_move(proj, res.lessons, src.lesson_uid, "T2", "morning", 1)
    assert ev_red.level == "red", f"Expected red on fixed slot, got {ev_red.level}"

    # Tìm ít nhất 1 ô Xanh hoặc Vàng để thực hiện đổi chỗ thành công
    moved = False
    for other in c_lessons[1:]:
        ev = evaluate_manual_move(proj, res.lessons, src.lesson_uid, other.day, other.session, other.period)
        if ev.level in ("green", "yellow"):
            ok, _ = apply_manual_move(proj, res.lessons, src.lesson_uid, other.day, other.session, other.period)
            assert ok
            after = audit_schedule(proj, res.lessons)
            assert after.hard_violations == 0
            moved = True
            break
    assert moved, "Không tìm được bước hoán đổi hợp lệ nào cho lớp 0"
    print("[PASS] Kịch bản 7 (Chỉnh tay gợi ý Xanh/Vàng/Đỏ & Hoán đổi 0 xung đột)")


def test_scenario_8_tranphu_real_with_hard_and_leave_wishes() -> None:
    """Benchmark thực chiến 25 lớp · 50 GV Trường THCS Trần Phú:
    - Thầy Thiên: Ràng buộc CỨNG chỉ dạy buổi Sáng Thứ 3 -> Thứ 6 (khóa cứng T2 + toàn bộ Chiều)
    - 6 GV có nguyện vọng ưu tiên nghỉ 1 ngày (leave_priority=1)
    - Nhóm môn CT2018 (KHTN + Sử-Địa <= 2 tiết/ngày)
    - Chạy Multi-Start Portfolio (3 phương án) + Teacher-Gap Destroyer
    """
    real_path = Path(__file__).resolve().parent.parent / "data" / "THCS_TranPhu_HK1_2026_2027.tkb.json"
    if not real_path.is_file():
        print("[SKIP] Chưa có file THCS_TranPhu_HK1_2026_2027.tkb.json")
        return
    proj = load_project(real_path)
    grid = proj.school.time_grid
    # 1. Cài đặt ràng buộc CỨNG cho Thầy Thiên: chỉ dạy Sáng T3..T6
    gv_thien = next(t for t in proj.teachers if t.name == "Thiên")
    hard_thien = set()
    for p in grid.session_periods("morning"):
        hard_thien.add(slot_key("T2", "morning", p))
    for d in grid.days:
        for p in grid.session_periods("afternoon"):
            hard_thien.add(slot_key(d, "afternoon", p))
    gv_thien.unavailable_slots = sorted(hard_thien)
    gv_thien.leave_priority = 3

    # 2. Cài đặt nguyện vọng ưu tiên nghỉ 1 ngày cho 6 GV tiêu biểu
    wish_names = ["Danh", "Bình", "Hải", "Vũ", "P_Dung", "Sáng"]
    for t in proj.teachers:
        if t.name in wish_names:
            t.leave_priority = 1

    # 3. Nhóm môn CT2018
    proj.rules.subject_groups = [
        SubjectGroupRule(name="KHTN", subjects=["Vật lí", "Hóa học", "Sinh học"], max_per_day=2),
        SubjectGroupRule(name="Sử-Địa", subjects=["Lịch sử", "Địa lí"], max_per_day=2),
    ]
    proj.rules.random_seed = 2026
    proj.rules.beautify_seconds = 3
    proj.rules.portfolio_runs = 3

    top = solve_portfolio(proj, runs=3, top_k=3)
    assert len(top) >= 1
    best = top[0]
    assert best.is_complete, f"THCS Trần Phú chưa xếp đủ: {best.placed_periods}/{best.total_required_periods}"
    assert best.audit.hard_violations == 0, f"Lỗi cứng: {[i.message for i in best.audit.items if i.severity=='error']}"
    assert best.audit.class_holes == 0 and best.audit.class_start_late == 0

    # Kiểm chứng 100% ràng buộc cứng của Thầy Thiên: chỉ dạy Sáng T3..T6!
    thien_ls = [x for x in best.lessons if x.teacher_id == gv_thien.id]
    assert len(thien_ls) == 17, f"Thầy Thiên phải đủ 17 tiết, got {len(thien_ls)}"
    for x in thien_ls:
        assert x.session == "morning", f"Thầy Thiên bị xếp buổi chiều: {x}"
        assert x.day in ("T3", "T4", "T5", "T6"), f"Thầy Thiên bị xếp vào {x.day}!"

    # Kiểm tra tỷ lệ đạt nguyện vọng nghỉ 1 ngày
    sc = build_teacher_scorecard(proj, best.lessons)
    wish_rows = [r for r in sc if r["name"] in wish_names]
    met_cnt = sum(1 for r in wish_rows if "✅" in r["leave_status"])
    assert met_cnt >= 5, f"Kỳ vọng ít nhất 5/6 GV đạt nguyện vọng nghỉ 1 ngày, thực tế: {met_cnt}/6 ({wish_rows})"

    # Lưu lại phương án đẹp nhất vào dự án THCS Trần Phú để User mở App xem ngay
    proj.result = best
    proj.portfolio = top
    save_project(proj, real_path)
    print(
        f"[PASS] Kịch bản 8 (THCS Trần Phú 25 lớp · 50 GV · Multi-Start Top-3): "
        f"score={best.audit.score}/100, t_gaps={best.audit.teacher_gaps}, t_orph={best.audit.teacher_orphans}, "
        f"Thầy Thiên 100% Sáng T3-T6, Nguyện vọng nghỉ đạt {met_cnt}/{len(wish_names)}"
    )


if __name__ == "__main__":
    test_scenario_1_two_shifts_16()
    test_scenario_2_two_sessions_2campuses_s14_c710()
    test_scenario_3_custom_grid_s15_c610_min_gap()
    test_scenario_4_mixed_mode_and_pinned()
    test_scenario_5_large_30_classes()
    test_scenario_6_diagnostics_infeasible()
    test_scenario_7_manual_move_colors()
    test_scenario_8_tranphu_real_with_hard_and_leave_wishes()
    print("test_solver_scenarios: ALL PASS")
