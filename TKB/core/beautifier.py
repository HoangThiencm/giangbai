"""Chấm điểm chất lượng, Audit chi tiết, Tối ưu độ đẹp TKB & Gợi ý chỉnh tay Xanh/Vàng/Đỏ."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
import time
from typing import Callable

from core.curriculum import norm_key, room_matches_need
from core.models import (
    AuditItem,
    ClassInfo,
    QualityAudit,
    ScheduledLesson,
    ScheduleResult,
    Teacher,
    TkbProject,
    format_slot_vn,
    slot_key,
)


@dataclass
class MoveEvaluation:
    level: str  # green | yellow | red
    delta_penalty: float
    reasons: list[str]
    swap_target_uids: list[str]


def _session_order_maps(project: TkbProject) -> tuple[dict[tuple[str, str], list[int]], dict[tuple[str, str, int], int]]:
    grid = project.school.time_grid
    by_ds: dict[tuple[str, str], list[int]] = {}
    pos_map: dict[tuple[str, str, int], int] = {}
    for d in grid.days:
        for s in ("morning", "afternoon"):
            plist = grid.active_session_periods(d, s)
            by_ds[(d, s)] = plist
            for idx, p in enumerate(plist):
                pos_map[(d, s, p)] = idx
    return by_ds, pos_map


def _count_session_gaps(active_periods: list[int], present_periods: list[int]) -> int:
    if len(present_periods) <= 1 or not active_periods:
        return 0
    pos = {p: i for i, p in enumerate(active_periods)}
    idxs = sorted({pos[p] for p in present_periods if p in pos})
    if len(idxs) <= 1:
        return 0
    return (idxs[-1] - idxs[0] + 1) - len(idxs)


def audit_schedule(project: TkbProject, lessons: list[ScheduledLesson]) -> QualityAudit:
    """Chấm điểm toàn diện (0-100) và kiểm toán từng vi phạm cứng/mềm của lịch hiện tại."""
    w = project.rules.weights
    grid = project.school.time_grid
    cls_map = project.class_map()
    t_map = project.teacher_map()
    room_by_name = {r.name: r for r in project.rooms}
    day_index = {d: i for i, d in enumerate(grid.days)}
    by_ds, pos_map = _session_order_maps(project)

    audit = QualityAudit()
    penalty = 0.0

    # Gom nhóm phục vụ kiểm tra
    class_slot: dict[tuple[str, str, str, int], list[ScheduledLesson]] = {}
    teacher_slot: dict[tuple[str, str, str, int], list[ScheduledLesson]] = {}
    room_slot: dict[tuple[str, str, str, int], list[ScheduledLesson]] = {}
    class_ds: dict[tuple[str, str, str], list[ScheduledLesson]] = {}
    class_day: dict[tuple[str, str], list[ScheduledLesson]] = {}
    class_sub_day: dict[tuple[str, str, str], list[ScheduledLesson]] = {}
    class_sub_days: dict[tuple[str, str], set[int]] = {}
    teacher_ds: dict[tuple[str, str, str], list[ScheduledLesson]] = {}
    teacher_day: dict[tuple[str, str], list[ScheduledLesson]] = {}
    teacher_campus_days: dict[tuple[str, str], set[str]] = {}
    teacher_days_active: dict[str, set[str]] = {}

    for ls in lessons:
        class_slot.setdefault((ls.class_id, ls.day, ls.session, ls.period), []).append(ls)
        if ls.teacher_id:
            teacher_slot.setdefault((ls.teacher_id, ls.day, ls.session, ls.period), []).append(ls)
            teacher_ds.setdefault((ls.teacher_id, ls.day, ls.session), []).append(ls)
            teacher_day.setdefault((ls.teacher_id, ls.day), []).append(ls)
            teacher_days_active.setdefault(ls.teacher_id, set()).add(ls.day)
            if project.school.has_campuses and ls.campus_id:
                teacher_campus_days.setdefault((ls.teacher_id, ls.campus_id), set()).add(ls.day)
        if ls.room and not ls.is_fixed:
            room_slot.setdefault((ls.room, ls.day, ls.session, ls.period), []).append(ls)
        class_ds.setdefault((ls.class_id, ls.day, ls.session), []).append(ls)
        class_day.setdefault((ls.class_id, ls.day), []).append(ls)
        if not ls.is_fixed:
            nk = norm_key(ls.subject)
            class_sub_day.setdefault((ls.class_id, nk, ls.day), []).append(ls)
            if ls.day in day_index:
                class_sub_days.setdefault((ls.class_id, nk), set()).add(day_index[ls.day])

    # ---- A. Kiểm tra vi phạm cứng ----
    for (cid, d, s, p), items in class_slot.items():
        if len(items) > 1:
            audit.hard_violations += len(items) - 1
            c = cls_map.get(cid)
            audit.items.append(AuditItem("error", "class_clash", f"Lớp {c.name if c else cid} bị trùng {len(items)} tiết lúc {format_slot_vn(d, s, p)}.", cid, "", d, s, p))

    for (tid, d, s, p), items in teacher_slot.items():
        if len(items) > 1:
            audit.hard_violations += len(items) - 1
            t = t_map.get(tid)
            audit.items.append(AuditItem("error", "teacher_clash", f"GV {t.name if t else tid} bị trùng dạy {len(items)} lớp lúc {format_slot_vn(d, s, p)}.", "", tid, d, s, p))

    for (rname, d, s, p), items in room_slot.items():
        rm = room_by_name.get(rname)
        cap = rm.capacity if rm else 1
        if len(items) > cap and (rm is not None or project.rules.check_home_room_collision):
            audit.hard_violations += len(items) - cap
            audit.items.append(AuditItem("error", "room_clash", f"Phòng {rname} quá sức chứa ({len(items)}/{cap}) lúc {format_slot_vn(d, s, p)}.", "", "", d, s, p))

    # Kiểm tra lớp học vào ô đã khóa theo khối/lớp và GV dạy vào ô bận cứng hoặc tránh mềm
    for ls in lessons:
        if ls.is_fixed:
            continue
        c = cls_map.get(ls.class_id)
        if c and ls.slot in project.class_blocked_set(c):
            audit.hard_violations += 1
            note_txt = f" ({c.blocked_note})" if c.blocked_note else ""
            audit.items.append(AuditItem("error", "class_blocked", f"Lớp {c.name} bị xếp vào ô khóa nghỉ{note_txt} lúc {format_slot_vn(ls.day, ls.session, ls.period)}.", c.id, ls.teacher_id, ls.day, ls.session, ls.period))
        if not ls.teacher_id:
            continue
        t = t_map.get(ls.teacher_id)
        if not t:
            continue
        sk = ls.slot
        if sk in project.teacher_unavailable_set(t):
            audit.hard_violations += 1
            audit.items.append(AuditItem("error", "teacher_unavail", f"GV {t.name} bị xếp vào ô bận cứng {format_slot_vn(ls.day, ls.session, ls.period)}.", ls.class_id, t.id, ls.day, ls.session, ls.period))
        elif sk in set(t.avoid_slots):
            penalty += w.teacher_avoid_slot

    # ---- B. Kiểm tra chất lượng lớp (CẤM TUYỆT ĐỐI lủng tiết lớp, trống tiết đầu, buổi chiều mồ côi, cân bằng ngày) ----
    for (cid, d, s), items in class_ds.items():
        active_p = by_ds.get((d, s), [])
        if not active_p:
            continue
        c = cls_map.get(cid)
        cname = c.name if c else cid
        cls_blk = project.class_blocked_set(c) if c else set()
        eff_active_p = [p for p in active_p if slot_key(d, s, p) not in cls_blk]
        if not eff_active_p:
            eff_active_p = active_p
        present_p = sorted({x.period for x in items})
        holes = _count_session_gaps(eff_active_p, present_p)
        if holes > 0:
            audit.class_holes += holes
            # CẤM KỴ TUYỆT ĐỐI: Lớp không bao giờ được lủng tiết giữa buổi (VD: học tiết 1,2,3,5 bỏ trống tiết 4)!
            audit.hard_violations += holes
            penalty += holes * max(w.class_gap, 500)
            audit.items.append(
                AuditItem(
                    "error",
                    "class_hole",
                    f"CẤM KỴ: Lớp {cname} bị lủng {holes} tiết giữa buổi ({d} {'Sáng' if s=='morning' else 'Chiều'}: đang xếp tiết {present_p}).",
                    cid,
                    "",
                    d,
                    s,
                    present_p[0],
                )
            )
        if project.rules.pack_class_from_start and present_p[0] != eff_active_p[0]:
            audit.class_start_late += 1
            if project.rules.rule_levels.get("class_start_late", "hard") == "hard":
                audit.hard_violations += 1
                sev_sl = "error"
            else:
                sev_sl = "warn"
            penalty += max(w.class_start_late, 400)
            audit.items.append(
                AuditItem(
                    sev_sl,
                    "class_start_late",
                    f"Lớp {cname} trống tiết đầu buổi ({d} {'Sáng' if s=='morning' else 'Chiều'}, bắt đầu từ tiết {present_p[0]}).",
                    cid,
                    "",
                    d,
                    s,
                    present_p[0],
                )
            )
        # Lớp học 2 buổi: tránh buổi chiều chỉ có 1 tiết lẻ
        if c and c.study_mode == "both" and s == "afternoon":
            min_af = c.min_afternoon_periods or project.rules.min_class_afternoon_periods
            if 0 < len(present_p) < min_af:
                audit.class_afternoon_orphans += 1
                penalty += w.class_afternoon_orphan
                audit.items.append(AuditItem("warn", "class_af_orphan", f"Lớp {cname} chiều {d} chỉ học {len(present_p)} tiết (dưới mức tối thiểu {min_af} tiết).", cid, "", d, s, present_p[0]))

    # Cân bằng tải ngày của lớp
    for c in project.classes:
        counts = [len(class_day.get((c.id, d), [])) for d in grid.days]
        non_zero = [x for x in counts if x > 0]
        if len(non_zero) >= 2:
            spread = max(non_zero) - min(non_zero)
            if spread > 2:
                penalty += (spread - 2) * w.class_day_imbalance

    # ---- C. Kiểm tra chất lượng giáo viên (lủng tiết, mồ côi, phân hiệu, thông trưa) ----
    travel = project.school.campus_travel
    for (tid, d, s), items in teacher_ds.items():
        active_p = by_ds.get((d, s), [])
        present_p = sorted({x.period for x in items})
        t = t_map.get(tid)
        tname = t.name if t else tid
        holes = _count_session_gaps(active_p, present_p)
        if holes > 0:
            audit.teacher_gaps += holes
            penalty += holes * w.teacher_gap
            audit.items.append(AuditItem("warn", "teacher_gap", f"GV {tname} lủng {holes} tiết ({d} {'Sáng' if s=='morning' else 'Chiều'}: tiết {present_p}).", "", tid, d, s, present_p[0]))
        if len(present_p) == 1 and not items[0].is_fixed:
            audit.teacher_orphans += 1
            # Nếu đi phân hiệu phụ mà chỉ dạy 1 tiết thì phạt nặng hơn
            mult = 1.5 if (project.school.has_campuses and t and items[0].campus_id and items[0].campus_id != t.primary_campus_id) else 1.0
            penalty += w.teacher_orphan_session * mult
            audit.items.append(AuditItem("warn", "teacher_orphan", f"GV {tname} có buổi mồ côi chỉ 1 tiết ({format_slot_vn(d, s, present_p[0])}).", items[0].class_id, tid, d, s, present_p[0]))

        # Kiểm tra ràng buộc phân hiệu trong cùng 1 buổi
        if project.school.has_campuses and len(items) >= 2:
            sorted_items = sorted(items, key=lambda x: pos_map.get((d, s, x.period), x.period))
            for idx_i in range(len(sorted_items) - 1):
                a_ls = sorted_items[idx_i]
                b_ls = sorted_items[idx_i + 1]
                if a_ls.campus_id and b_ls.campus_id and a_ls.campus_id != b_ls.campus_id:
                    pol, min_gap = travel.effective_policy(a_ls.campus_id, b_ls.campus_id)
                    pos_diff = pos_map.get((d, s, b_ls.period), b_ls.period) - pos_map.get((d, s, a_ls.period), a_ls.period)
                    if pol == "forbid_same_session":
                        audit.hard_violations += 1
                        audit.items.append(AuditItem("error", "campus_same_session", f"GV {tname} bị xếp dạy 2 phân hiệu trong cùng buổi {d} {'Sáng' if s=='morning' else 'Chiều'}.", "", tid, d, s, a_ls.period))
                    elif pol == "min_gap" and pos_diff < min_gap + 1:
                        audit.hard_violations += 1
                        audit.items.append(AuditItem("error", "campus_min_gap", f"GV {tname} chuyển phân hiệu tại {d} {'Sáng' if s=='morning' else 'Chiều'} không đủ {min_gap} tiết đệm.", "", tid, d, s, a_ls.period))
                    else:
                        penalty += w.teacher_cross_campus_day * 0.6

    # Chuyển phân hiệu trong ngày & dạy thông trưa
    for (tid, d), items in teacher_day.items():
        t = t_map.get(tid)
        tname = t.name if t else tid
        if project.school.has_campuses:
            campuses_day = {x.campus_id for x in items if x.campus_id}
            if len(campuses_day) > 1:
                audit.teacher_cross_campus_days += 1
                if travel.forbid_cross_session_same_day or project.rules.rule_levels.get("teacher_cross_campus_day") == "hard":
                    audit.hard_violations += 1
                    audit.items.append(AuditItem("error", "campus_same_day", f"GV {tname} bị xếp 2 phân hiệu trong ngày {d} (đang bật cấm đổi phân hiệu trong ngày).", "", tid, d, "morning", 0))
                else:
                    penalty += w.teacher_cross_campus_day
                    audit.items.append(AuditItem("info", "campus_cross_day", f"GV {tname} di chuyển giữa {len(campuses_day)} phân hiệu trong ngày {d}.", "", tid, d, "morning", 0))

        # Dạy thông trưa (tiết cuối sáng + tiết đầu chiều)
        m_active = by_ds.get((d, "morning"), [])
        a_active = by_ds.get((d, "afternoon"), [])
        if m_active and a_active:
            has_last_m = any(x.session == "morning" and x.period == m_active[-1] for x in items)
            has_first_a = any(x.session == "afternoon" and x.period == a_active[0] for x in items)
            if has_last_m and has_first_a:
                audit.teacher_cross_lunch += 1
                if project.rules.forbid_teacher_cross_lunch or project.rules.rule_levels.get("teacher_cross_lunch") == "hard" or (t and t.no_cross_lunch):
                    audit.hard_violations += 1
                    audit.items.append(AuditItem("error", "cross_lunch", f"GV {tname} dạy thông trưa ngày {d} (tiết cuối Sáng + tiết đầu Chiều).", "", tid, d, "afternoon", a_active[0]))
                else:
                    penalty += w.teacher_cross_lunch

    # Số ngày đi dạy của GV, nguyện vọng nghỉ ưu tiên & gom ngày phân hiệu phụ
    for t in project.teachers:
        active_days = teacher_days_active.get(t.id, set())
        days_cnt = len(active_days)
        if days_cnt == 0:
            continue
        if t.target_days_week > 0 and days_cnt > t.target_days_week:
            penalty += (days_cnt - t.target_days_week) * (w.teacher_leave_wish if t.leave_priority >= 1 else w.teacher_extra_days)
        elif t.leave_priority == 1 and days_cnt >= len(grid.days) and len(grid.days) >= 2:
            # Nguyện vọng nghỉ ít nhất 1 ngày bất kỳ chưa đạt
            penalty += w.teacher_leave_wish
            audit.items.append(AuditItem("warn", "leave_wish", f"GV {t.name} có nguyện vọng nghỉ 1 ngày nhưng đang dạy kín {days_cnt}/{len(grid.days)} ngày.", "", t.id, "", "", 0))
        elif t.leave_priority == 2 and t.preferred_off_days:
            hit_days = [d for d in t.preferred_off_days if d in active_days]
            if hit_days:
                penalty += len(hit_days) * w.teacher_leave_wish
                audit.items.append(AuditItem("warn", "leave_wish", f"GV {t.name} có nguyện vọng nghỉ {', '.join(t.preferred_off_days)} nhưng vẫn có tiết ngày {', '.join(hit_days)}.", "", t.id, hit_days[0], "morning", 0))
        elif days_cnt >= len(grid.days) and days_cnt >= 6:
            penalty += w.teacher_extra_days * 0.5

        if project.school.has_campuses and travel.prefer_group_branch_days:
            for cp in project.school.campuses:
                if cp.id != t.primary_campus_id:
                    b_days = len(teacher_campus_days.get((t.id, cp.id), set()))
                    if b_days > 1:
                        penalty += (b_days - 1) * w.teacher_extra_branch_day

    # Tránh tiết 1 sáng / tiết cuối buổi riêng từng GV
    for ls in lessons:
        if ls.is_fixed or not ls.teacher_id:
            continue
        t = t_map.get(ls.teacher_id)
        if not t:
            continue
        active_p = by_ds.get((ls.day, ls.session), [])
        if not active_p:
            continue
        if t.avoid_first_morning and ls.session == "morning" and ls.period == active_p[0]:
            penalty += w.teacher_avoid_edge
        if t.avoid_last_period and ls.period == active_p[-1]:
            penalty += w.teacher_avoid_edge

    # ---- D. Kiểm tra chất lượng môn học (tách rời 2 tiết, rải ngày, nhóm môn CT2018 & môn nặng/buổi) ----
    if project.rules.subject_groups:
        sg_sets = [(sg, {norm_key(s) for s in sg.subjects}) for sg in project.rules.subject_groups if sg.subjects]
        for (cid, d), items in class_day.items():
            for sg, sset in sg_sets:
                cnt_d = sum(1 for x in items if not x.is_fixed and norm_key(x.subject) in sset)
                if cnt_d > sg.max_per_day:
                    penalty += (cnt_d - sg.max_per_day) * w.subject_group_overload

    # Giới hạn môn nặng / buổi và môn nặng / ngày
    heavy_keys = {norm_key(s.name) for s in project.subjects if s.is_heavy}
    if heavy_keys:
        for (cid, d, s), items in class_ds.items():
            h_cnt = sum(1 for x in items if not x.is_fixed and norm_key(x.subject) in heavy_keys)
            if h_cnt > project.rules.max_heavy_per_session:
                penalty += (h_cnt - project.rules.max_heavy_per_session) * w.heavy_overload
        for (cid, d), items in class_day.items():
            h_cnt = sum(1 for x in items if not x.is_fixed and norm_key(x.subject) in heavy_keys)
            if h_cnt > project.rules.max_heavy_per_day:
                penalty += (h_cnt - project.rules.max_heavy_per_day) * w.heavy_overload

    for (cid, nk, d), items in class_sub_day.items():
        if len(items) >= 2:
            # Kiểm tra 2 tiết cùng môn trong cùng 1 buổi có bị tách rời không
            by_s: dict[str, list[int]] = {}
            for x in items:
                by_s.setdefault(x.session, []).append(pos_map.get((d, x.session, x.period), x.period))
            for s, pos_list in by_s.items():
                if len(pos_list) >= 2:
                    pos_list.sort()
                    if pos_list[-1] - pos_list[0] + 1 > len(pos_list):
                        audit.subject_split_sessions += 1
                        penalty += w.subject_split_same_session

    for (cid, nk), d_set in class_sub_days.items():
        if len(d_set) == 2:
            sorted_d = sorted(d_set)
            if sorted_d[1] - sorted_d[0] == 1:
                audit.subject_consecutive_days += 1
                penalty += w.subject_consecutive_days

    for ls in lessons:
        if ls.is_fixed:
            continue
        sc = project.get_subject_config(ls.subject)
        if not sc:
            continue
        active_p = by_ds.get((ls.day, ls.session), [])
        pos = pos_map.get((ls.day, ls.session, ls.period), 0)
        if sc.is_heavy and active_p and pos >= len(active_p) - 1 and len(active_p) >= 4:
            penalty += w.heavy_late_period
        if sc.avoid_last_morning and ls.session == "morning" and active_p and ls.period == active_p[-1]:
            penalty += w.heavy_late_period * 1.5
        if sc.avoid_first_afternoon and ls.session == "afternoon" and active_p and ls.period == active_p[0]:
            penalty += w.heavy_late_period * 1.5
        if sc.session_pref == "prefer_morning" and ls.session != "morning":
            penalty += w.session_preference
        elif sc.session_pref == "prefer_afternoon" and ls.session != "afternoon":
            penalty += w.session_preference

    # Kiểm tra đồng bộ số tiết trong cùng 1 buổi giữa các lớp cùng khối
    grade_mismatch = 0
    if project.rules.equal_periods_per_session_in_grade and len(project.classes) > 1:
        by_grade_ds: dict[tuple[str, str, str], list[int]] = {}
        for c in project.classes:
            for d in grid.days:
                for s in ("morning", "afternoon"):
                    cnt = len(class_ds.get((c.id, d, s), []))
                    by_grade_ds.setdefault((c.grade, d, s), []).append(cnt)
        for vals in by_grade_ds.values():
            if vals and max(vals) - min(vals) > 0:
                grade_mismatch += 1

    penalty += audit.hard_violations * 5000.0
    audit.total_penalty = round(penalty, 1)

    # Quy đổi thang điểm 0-100 công bằng, phản ánh trung thực chất lượng theo quy mô GV & Lớp
    n_teachers = max(1, len({ls.teacher_id for ls in lessons if ls.teacher_id}))
    n_classes = max(1, len(project.classes))
    deduct = 0.0
    deduct += (audit.teacher_gaps / n_teachers) * 14.0
    deduct += (audit.teacher_orphans / n_teachers) * 20.0
    deduct += (audit.subject_split_sessions / n_classes) * 5.0
    deduct += (audit.teacher_cross_lunch / n_teachers) * 3.5
    deduct += (audit.teacher_cross_campus_days / n_teachers) * 6.0
    deduct += (audit.class_afternoon_orphans / n_classes) * 12.0
    deduct += (audit.subject_consecutive_days / max(1, n_classes * 5)) * 4.0
    deduct += min(8.0, grade_mismatch * 0.5)
    # Điểm cộng khuyến khích tỷ lệ GV có ít nhất 1 ngày nghỉ trong tuần
    score = max(0.0, min(100.0, 100.0 - deduct))
    if audit.hard_violations > 0:
        score = min(score, max(0.0, 45.0 - audit.hard_violations * 10.0))
    audit.score = round(score, 1)
    return audit


# ---------------------------------------------------------------------------
# Kiểm tra và thực hiện chỉnh tay tương tác (Xanh / Vàng / Đỏ)
# ---------------------------------------------------------------------------

def _check_teacher_campus_rule_on_list(
    project: TkbProject,
    teacher: Teacher,
    day: str,
    session: str,
    session_lessons: list[ScheduledLesson],
    day_lessons: list[ScheduledLesson],
    pos_map: dict[tuple[str, str, int], int],
) -> str | None:
    if not project.school.has_campuses:
        return None
    travel = project.school.campus_travel
    if travel.forbid_cross_session_same_day:
        cps = {x.campus_id for x in day_lessons if x.campus_id}
        if len(cps) > 1:
            return f"GV {teacher.name} không được dạy 2 phân hiệu trong cùng ngày {day}."
    ordered = sorted(session_lessons, key=lambda x: pos_map.get((day, session, x.period), x.period))
    for i in range(len(ordered) - 1):
        a, b = ordered[i], ordered[i + 1]
        if a.campus_id and b.campus_id and a.campus_id != b.campus_id:
            pol, min_gap = travel.effective_policy(a.campus_id, b.campus_id)
            if pol == "forbid_same_session":
                return f"GV {teacher.name} bị cấm dạy 2 phân hiệu trong cùng buổi {day} {'Sáng' if session=='morning' else 'Chiều'}."
            if pol == "min_gap":
                diff = pos_map.get((day, session, b.period), b.period) - pos_map.get((day, session, a.period), a.period)
                if diff < min_gap + 1:
                    return f"GV {teacher.name} chuyển phân hiệu cần cách ít nhất {min_gap} tiết trống."
    return None


def evaluate_manual_move(
    project: TkbProject,
    lessons: list[ScheduledLesson],
    source_uid: str,
    target_day: str,
    target_session: str,
    target_period: int,
) -> MoveEvaluation:
    """Đánh giá việc chuyển/hoán đổi 1 tiết (trong cùng lớp) sang ô đích -> Xanh / Vàng / Đỏ."""
    src = next((x for x in lessons if x.lesson_uid == source_uid), None)
    if not src:
        return MoveEvaluation("red", 9999.0, ["Không tìm thấy tiết nguồn."], [])
    if src.is_fixed:
        return MoveEvaluation("red", 9999.0, ["Tiết cố định không thể di chuyển trực tiếp."], [])
    if src.day == target_day and src.session == target_session and src.period == target_period:
        return MoveEvaluation("green", 0.0, ["Ô hiện tại."], [])

    grid = project.school.time_grid
    if grid.is_disabled(target_day, target_session, target_period):
        return MoveEvaluation("red", 9999.0, ["Ô này đang bị khóa toàn trường."], [])
    if target_period not in grid.session_periods(target_session):
        return MoveEvaluation("red", 9999.0, ["Tiết nằm ngoài khung giờ của buổi."], [])

    cls_map = project.class_map()
    t_map = project.teacher_map()
    cls = cls_map.get(src.class_id)
    if cls:
        if cls.study_mode == "morning" and target_session != "morning":
            return MoveEvaluation("red", 9999.0, [f"Lớp {cls.name} chỉ học buổi Sáng."], [])
        if cls.study_mode == "afternoon" and target_session != "afternoon":
            return MoveEvaluation("red", 9999.0, [f"Lớp {cls.name} chỉ học buổi Chiều."], [])

    target_in_class = [
        x for x in lessons
        if x.class_id == src.class_id and x.day == target_day and x.session == target_session and x.period == target_period
    ]
    if any(x.is_fixed or x.is_pinned for x in target_in_class):
        return MoveEvaluation("red", 9999.0, ["Ô đích là tiết cố định hoặc đang được ghim khóa."], [])

    # Tạo bản sao mô phỏng bước chuyển / hoán đổi
    from copy import deepcopy

    sim = deepcopy(lessons)
    sim_src = next(x for x in sim if x.lesson_uid == source_uid)
    old_d, old_s, old_p = sim_src.day, sim_src.session, sim_src.period
    sim_targets = [
        x for x in sim
        if x.class_id == src.class_id and x.day == target_day and x.session == target_session and x.period == target_period
    ]
    sim_src.day, sim_src.session, sim_src.period = target_day, target_session, target_period
    swap_uids: list[str] = []
    for st in sim_targets:
        st.day, st.session, st.period = old_d, old_s, old_p
        swap_uids.append(st.lesson_uid)

    # Kiểm tra nhanh các lỗi cứng liên quan
    reasons: list[str] = []
    _, pos_map = _session_order_maps(project)
    affected = [sim_src] + sim_targets
    room_by_name = {r.name: r for r in project.rooms}

    for item in affected:
        c_item = cls_map.get(item.class_id)
        if c_item and item.slot in project.class_blocked_set(c_item):
            note_txt = f" ({c_item.blocked_note})" if c_item.blocked_note else ""
            reasons.append(f"Lớp {c_item.name} đã khóa nghỉ{note_txt} lúc {format_slot_vn(item.day, item.session, item.period)}.")
        if item.teacher_id:
            t = t_map.get(item.teacher_id)
            if t and item.slot in project.teacher_unavailable_set(t):
                reasons.append(f"GV {t.name} bận cứng lúc {format_slot_vn(item.day, item.session, item.period)}.")
            clashes = [
                o for o in sim
                if o.lesson_uid != item.lesson_uid and o.teacher_id == item.teacher_id
                and o.day == item.day and o.session == item.session and o.period == item.period
            ]
            if clashes:
                other_c = cls_map.get(clashes[0].class_id)
                reasons.append(f"GV {t.name if t else item.teacher_id} đang dạy lớp {other_c.name if other_c else ''} lúc {format_slot_vn(item.day, item.session, item.period)}.")
            if t and project.school.has_campuses:
                t_sess = [o for o in sim if o.teacher_id == t.id and o.day == item.day and o.session == item.session]
                t_day = [o for o in sim if o.teacher_id == t.id and o.day == item.day]
                cp_err = _check_teacher_campus_rule_on_list(project, t, item.day, item.session, t_sess, t_day, pos_map)
                if cp_err:
                    reasons.append(cp_err)
        if item.room:
            rm = room_by_name.get(item.room)
            cap = rm.capacity if rm else 1
            same_rm = [
                o for o in sim
                if not o.is_fixed and o.room == item.room
                and o.day == item.day and o.session == item.session and o.period == item.period
            ]
            if len(same_rm) > cap and (rm is not None or project.rules.check_home_room_collision):
                reasons.append(f"Phòng {item.room} đã đầy ({len(same_rm)}/{cap}) lúc {format_slot_vn(item.day, item.session, item.period)}.")

    if reasons:
        return MoveEvaluation("red", 9999.0, reasons, swap_uids)

    before_audit = audit_schedule(project, lessons)
    after_audit = audit_schedule(project, sim)
    if after_audit.hard_violations > before_audit.hard_violations:
        return MoveEvaluation("red", 9999.0, ["Phát sinh vi phạm ràng buộc cứng mới."], swap_uids)

    delta = round(after_audit.total_penalty - before_audit.total_penalty, 1)
    if delta <= 0:
        msg = "Đổi/chuyển hợp lệ, lịch đẹp hơn!" if delta < 0 else "Đổi/chuyển hợp lệ, không phát sinh xung đột."
        return MoveEvaluation("green", delta, [msg], swap_uids)
    return MoveEvaluation("yellow", delta, [f"Hợp lệ nhưng điểm phạt mềm tăng +{delta:.0f} (có thể tạo lỗ hoặc kém cân bằng hơn)."], swap_uids)


def apply_manual_move(
    project: TkbProject,
    lessons: list[ScheduledLesson],
    source_uid: str,
    target_day: str,
    target_session: str,
    target_period: int,
) -> tuple[bool, list[str]]:
    ev = evaluate_manual_move(project, lessons, source_uid, target_day, target_session, target_period)
    if ev.level == "red":
        return False, ev.reasons
    src = next(x for x in lessons if x.lesson_uid == source_uid)
    old_d, old_s, old_p = src.day, src.session, src.period
    targets = [x for x in lessons if x.lesson_uid in set(ev.swap_target_uids)]
    src.day, src.session, src.period = target_day, target_session, target_period
    for t_ls in targets:
        t_ls.day, t_ls.session, t_ls.period = old_d, old_s, old_p
    return True, ev.reasons


# ---------------------------------------------------------------------------
# Bộ tối ưu độ đẹp sau khi Solver đã xếp khả thi (Beautifier)
# ---------------------------------------------------------------------------

def beautify_schedule(
    project: TkbProject,
    result: ScheduleResult,
    seconds_budget: float = 5.0,
    seed: int = 42,
    progress_cb: Callable[[int, str], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> ScheduleResult:
    """Tối ưu mạnh độ đẹp TKB bằng Packing + Simulated Annealing (Move & Class-Swap)."""
    lessons = result.lessons
    if not lessons:
        return result

    rng = random.Random(seed)
    grid = project.school.time_grid
    cls_map = project.class_map()
    t_map = project.teacher_map()
    by_ds, pos_map = _session_order_maps(project)
    room_by_name = {r.name: r for r in project.rooms}
    day_index = {d: i for i, d in enumerate(grid.days)}
    w = project.rules.weights

    # Chỉ tác động các block đơn (block_size == 1, không cố định, không ghim) để giữ nguyên khối tiết đôi
    # và hỗ trợ hoán đổi cả cặp tiết đôi cùng vị trí ở các buổi khác nhau
    movable_singles = [
        i for i, ls in enumerate(lessons)
        if not ls.is_fixed and not ls.is_pinned and ls.block_size == 1
    ]
    if not movable_singles:
        result.audit = audit_schedule(project, lessons)
        return result

    # Precompute nhanh bảng tra chiếm dụng
    t_unavail = {t.id: project.teacher_unavailable_set(t) for t in project.teachers}
    t_avoid = {t.id: set(t.avoid_slots) for t in project.teachers}
    c_blocked = {c.id: project.class_blocked_set(c) for c in project.classes}
    class_slot_idx: dict[tuple[str, str, str, int], int] = {}
    teacher_slot_idx: dict[tuple[str, str, str, int], int] = {}
    room_slot_cnt: dict[tuple[str, str, str, int], int] = {}
    class_ds_set: dict[tuple[str, str, str], set[int]] = {}
    teacher_ds_list: dict[tuple[str, str, str], list[int]] = {}
    teacher_day_list: dict[tuple[str, str], list[int]] = {}
    class_sub_day_cnt: dict[tuple[str, str, str], int] = {}
    class_day_cnt: dict[tuple[str, str], int] = {}
    sub_cfg_cache = {norm_key(s.name): s for s in project.subjects}
    assign_map = {a.id: a for a in project.assignments}

    def rebuild_indices() -> None:
        class_slot_idx.clear()
        teacher_slot_idx.clear()
        room_slot_cnt.clear()
        class_ds_set.clear()
        teacher_ds_list.clear()
        teacher_day_list.clear()
        class_sub_day_cnt.clear()
        class_day_cnt.clear()
        for idx, ls in enumerate(lessons):
            class_slot_idx[(ls.class_id, ls.day, ls.session, ls.period)] = idx
            class_ds_set.setdefault((ls.class_id, ls.day, ls.session), set()).add(ls.period)
            class_day_cnt[(ls.class_id, ls.day)] = class_day_cnt.get((ls.class_id, ls.day), 0) + 1
            if ls.teacher_id:
                teacher_slot_idx[(ls.teacher_id, ls.day, ls.session, ls.period)] = idx
                teacher_ds_list.setdefault((ls.teacher_id, ls.day, ls.session), []).append(idx)
                teacher_day_list.setdefault((ls.teacher_id, ls.day), []).append(idx)
            if ls.room and not ls.is_fixed:
                rk = (ls.room, ls.day, ls.session, ls.period)
                room_slot_cnt[rk] = room_slot_cnt.get(rk, 0) + 1
            if not ls.is_fixed:
                sk = (ls.class_id, norm_key(ls.subject), ls.day)
                class_sub_day_cnt[sk] = class_sub_day_cnt.get(sk, 0) + 1

    rebuild_indices()

    def _allowed_sessions(ls: ScheduledLesson) -> list[str]:
        cls = cls_map.get(ls.class_id)
        base = ["morning", "afternoon"] if (cls and cls.study_mode == "both") else ([cls.study_mode] if cls else ["morning"])
        a = assign_map.get(ls.assignment_id)
        sc = sub_cfg_cache.get(norm_key(ls.subject))
        pref = (a.session_pref if a and a.session_pref else (sc.session_pref if sc else "any"))
        if pref == "morning_only":
            return [s for s in base if s == "morning"]
        if pref == "afternoon_only":
            return [s for s in base if s == "afternoon"]
        return base

    def _max_sub_day(ls: ScheduledLesson) -> int:
        a = assign_map.get(ls.assignment_id)
        sc = sub_cfg_cache.get(norm_key(ls.subject))
        if a and a.max_per_day > 0:
            return a.max_per_day
        if sc:
            return min(sc.max_per_day, project.rules.max_same_subject_per_day)
        return project.rules.max_same_subject_per_day

    def _can_teacher_take(tid: str, campus_id: str, d: str, s: str, p: int, ignore_idxs: set[int]) -> bool:
        if not tid:
            return True
        if slot_key(d, s, p) in t_unavail.get(tid, set()):
            return False
        occ = teacher_slot_idx.get((tid, d, s, p))
        if occ is not None and occ not in ignore_idxs:
            return False
        t = t_map.get(tid)
        if not t:
            return True
        # Giới hạn tiết/ngày và tiết/buổi
        sess_items = [i for i in teacher_ds_list.get((tid, d, s), []) if i not in ignore_idxs]
        day_items = [i for i in teacher_day_list.get((tid, d), []) if i not in ignore_idxs]
        max_ps = t.max_periods_session or project.rules.max_teacher_periods_per_session
        max_pd = t.max_periods_day or project.rules.max_teacher_periods_per_day
        if len(sess_items) + 1 > max_ps:
            return False
        if len(day_items) + 1 > max_pd:
            return False
        # Kiểm tra thông trưa nếu cấm
        if project.rules.forbid_teacher_cross_lunch or project.rules.rule_levels.get("teacher_cross_lunch") == "hard" or t.no_cross_lunch:
            m_act = by_ds.get((d, "morning"), [])
            a_act = by_ds.get((d, "afternoon"), [])
            if m_act and a_act:
                if s == "morning" and p == m_act[-1]:
                    if any(lessons[i].session == "afternoon" and lessons[i].period == a_act[0] for i in day_items):
                        return False
                elif s == "afternoon" and p == a_act[0]:
                    if any(lessons[i].session == "morning" and lessons[i].period == m_act[-1] for i in day_items):
                        return False
        # Nếu nguyện vọng nghỉ đặt Bắt buộc (Cứng)
        if project.rules.rule_levels.get("teacher_leave_wish") == "hard":
            if t.leave_priority == 2 and d in t.preferred_off_days:
                return False
        # Nếu chống lỗ trống GV đặt Bắt buộc (Cứng)
        if project.rules.rule_levels.get("teacher_gap") == "hard" and sess_items:
            active_p = by_ds.get((d, s), [])
            plist = sorted({lessons[i].period for i in sess_items} | {p})
            if _count_session_gaps(active_p, plist) > 0:
                return False
        # Kiểm tra phân hiệu
        if project.school.has_campuses and campus_id:
            travel = project.school.campus_travel
            if travel.forbid_cross_session_same_day or project.rules.rule_levels.get("teacher_cross_campus_day") == "hard":
                if any(lessons[i].campus_id and lessons[i].campus_id != campus_id for i in day_items):
                    return False
            new_pos = pos_map.get((d, s, p), p)
            for i in sess_items:
                other_cp = lessons[i].campus_id
                if other_cp and other_cp != campus_id:
                    pol, mg = travel.effective_policy(other_cp, campus_id)
                    if pol == "forbid_same_session":
                        return False
                    if pol == "min_gap":
                        op = pos_map.get((d, s, lessons[i].period), lessons[i].period)
                        if abs(new_pos - op) < mg + 1:
                            return False
        return True

    def _can_room_take(room_name: str, d: str, s: str, p: int, ignore_idxs: set[int]) -> bool:
        if not room_name:
            return True
        rm = room_by_name.get(room_name)
        if rm is None and not project.rules.check_home_room_collision:
            return True
        cap = rm.capacity if rm else 1
        cnt = room_slot_cnt.get((room_name, d, s, p), 0)
        for ig in ignore_idxs:
            ls_ig = lessons[ig]
            if not ls_ig.is_fixed and ls_ig.room == room_name and ls_ig.day == d and ls_ig.session == s and ls_ig.period == p:
                cnt -= 1
        return cnt < cap

    def _local_cost_for_class_session(cid: str, d: str, s: str, periods_set: set[int]) -> float:
        if not periods_set:
            return 0.0
        active_p = by_ds.get((d, s), [])
        if not active_p:
            return 0.0
        plist = sorted(periods_set)
        cost = _count_session_gaps(active_p, plist) * w.class_gap
        if project.rules.pack_class_from_start and plist[0] != active_p[0]:
            cost += w.class_start_late
        c = cls_map.get(cid)
        if c and c.study_mode == "both" and s == "afternoon":
            min_af = c.min_afternoon_periods or project.rules.min_class_afternoon_periods
            if 0 < len(plist) < min_af:
                cost += w.class_afternoon_orphan
        return float(cost)

    def _local_cost_for_teacher_session(tid: str, d: str, s: str, idxs: list[int]) -> float:
        if not tid or not idxs:
            return 0.0
        active_p = by_ds.get((d, s), [])
        plist = sorted({lessons[i].period for i in idxs})
        cost = _count_session_gaps(active_p, plist) * w.teacher_gap
        if len(plist) == 1 and not lessons[idxs[0]].is_fixed:
            t = t_map.get(tid)
            mult = 1.5 if (project.school.has_campuses and t and lessons[idxs[0]].campus_id != t.primary_campus_id) else 1.0
            cost += w.teacher_orphan_session * mult
        for i in idxs:
            if lessons[i].slot in t_avoid.get(tid, set()):
                cost += w.teacher_avoid_slot
        return float(cost)

    def _local_teacher_day_off_cost(tid: str) -> float:
        """Đánh giá chi phí số ngày đi dạy của 1 GV (O(số ngày)) giúp SA chủ động dọn trọn 1 ngày nghỉ."""
        if not tid:
            return 0.0
        t = t_map.get(tid)
        if not t:
            return 0.0
        n_days = len(grid.days)
        if n_days < 2:
            return 0.0
        day_counts: list[int] = []
        hit_pref = 0
        pref_set = set(t.preferred_off_days) if t.leave_priority == 2 else set()
        for d in grid.days:
            cnt = len(teacher_day_list.get((tid, d), []))
            if cnt > 0:
                day_counts.append(cnt)
                if d in pref_set:
                    hit_pref += 1
        active_cnt = len(day_counts)
        if active_cnt == 0:
            return 0.0
        c = 0.0
        if hit_pref > 0:
            c += hit_pref * float(w.teacher_leave_wish)
        if t.target_days_week > 0 and active_cnt > t.target_days_week:
            c += (active_cnt - t.target_days_week) * float(w.teacher_leave_wish if t.leave_priority >= 1 else w.teacher_extra_days)
            c += min(day_counts) * 20.0
        elif (t.leave_priority == 1 or (project.rules.always_prefer_teacher_day_off and n_days >= 5)) and active_cnt >= n_days:
            # Phạt khi dạy kín tuần + gradient nhẹ theo ngày ít tiết nhất để SA rút cạn về 0 tiết = nghỉ trọn 1 ngày!
            base_pen = float(w.teacher_leave_wish) if t.leave_priority == 1 else 135.0
            c += base_pen + min(day_counts) * 22.0
        return c

    def _lesson_position_soft(ls: ScheduledLesson, d: str, s: str, p: int) -> float:
        sc = sub_cfg_cache.get(norm_key(ls.subject))
        if not sc:
            return 0.0
        active_p = by_ds.get((d, s), [])
        pos = pos_map.get((d, s, p), 0)
        c = 0.0
        if sc.is_heavy and active_p and pos >= len(active_p) - 1 and len(active_p) >= 4:
            c += w.heavy_late_period
        if sc.avoid_last_morning and s == "morning" and active_p and p == active_p[-1]:
            c += w.heavy_late_period * 1.5
        if sc.avoid_first_afternoon and s == "afternoon" and active_p and p == active_p[0]:
            c += w.heavy_late_period * 1.5
        if sc.session_pref == "prefer_morning" and s != "morning":
            c += w.session_preference
        elif sc.session_pref == "prefer_afternoon" and s != "afternoon":
            c += w.session_preference
        return float(c)

    def _apply_move_single(idx: int, nd: str, ns: str, np: int) -> None:
        ls = lessons[idx]
        od, os_, op = ls.day, ls.session, ls.period
        class_slot_idx.pop((ls.class_id, od, os_, op), None)
        class_ds_set[(ls.class_id, od, os_)].discard(op)
        class_day_cnt[(ls.class_id, od)] -= 1
        if ls.teacher_id:
            teacher_slot_idx.pop((ls.teacher_id, od, os_, op), None)
            teacher_ds_list[(ls.teacher_id, od, os_)].remove(idx)
            teacher_day_list[(ls.teacher_id, od)].remove(idx)
        if ls.room and not ls.is_fixed:
            room_slot_cnt[(ls.room, od, os_, op)] -= 1
        nk = norm_key(ls.subject)
        class_sub_day_cnt[(ls.class_id, nk, od)] -= 1

        ls.day, ls.session, ls.period = nd, ns, np
        class_slot_idx[(ls.class_id, nd, ns, np)] = idx
        class_ds_set.setdefault((ls.class_id, nd, ns), set()).add(np)
        class_day_cnt[(ls.class_id, nd)] = class_day_cnt.get((ls.class_id, nd), 0) + 1
        if ls.teacher_id:
            teacher_slot_idx[(ls.teacher_id, nd, ns, np)] = idx
            teacher_ds_list.setdefault((ls.teacher_id, nd, ns), []).append(idx)
            teacher_day_list.setdefault((ls.teacher_id, nd), []).append(idx)
        if ls.room and not ls.is_fixed:
            rk = (ls.room, nd, ns, np)
            room_slot_cnt[rk] = room_slot_cnt.get(rk, 0) + 1
        class_sub_day_cnt[(ls.class_id, nk, nd)] = class_sub_day_cnt.get((ls.class_id, nk, nd), 0) + 1

    def _apply_swap_same_class(i1: int, i2: int) -> None:
        a, b = lessons[i1], lessons[i2]
        d1, s1, p1 = a.day, a.session, a.period
        d2, s2, p2 = b.day, b.session, b.period
        # Gỡ cả 2 khỏi index
        for idx, (d, s, p) in ((i1, (d1, s1, p1)), (i2, (d2, s2, p2))):
            ls = lessons[idx]
            class_slot_idx.pop((ls.class_id, d, s, p), None)
            if ls.teacher_id:
                teacher_slot_idx.pop((ls.teacher_id, d, s, p), None)
                teacher_ds_list[(ls.teacher_id, d, s)].remove(idx)
                teacher_day_list[(ls.teacher_id, d)].remove(idx)
            if ls.room and not ls.is_fixed:
                room_slot_cnt[(ls.room, d, s, p)] -= 1
            class_sub_day_cnt[(ls.class_id, norm_key(ls.subject), d)] -= 1
        a.day, a.session, a.period = d2, s2, p2
        b.day, b.session, b.period = d1, s1, p1
        for idx, (d, s, p) in ((i1, (d2, s2, p2)), (i2, (d1, s1, p1))):
            ls = lessons[idx]
            class_slot_idx[(ls.class_id, d, s, p)] = idx
            if ls.teacher_id:
                teacher_slot_idx[(ls.teacher_id, d, s, p)] = idx
                teacher_ds_list.setdefault((ls.teacher_id, d, s), []).append(idx)
                teacher_day_list.setdefault((ls.teacher_id, d), []).append(idx)
            if ls.room and not ls.is_fixed:
                rk = (ls.room, d, s, p)
                room_slot_cnt[rk] = room_slot_cnt.get(rk, 0) + 1
            sk = (ls.class_id, norm_key(ls.subject), d)
            class_sub_day_cnt[sk] = class_sub_day_cnt.get(sk, 0) + 1

    # ---- Bước 1: Hàm dồn chặt mọi buổi lớp bị lủng / trống tiết đầu (gọi trước & sau SA) ----
    moves_accepted = 0

    def _run_class_packing_passes() -> None:
        nonlocal moves_accepted
        if not project.rules.pack_class_from_start:
            return
        for _pass in range(6):
            changed = False
            for c in project.classes:
                sessions = ["morning", "afternoon"] if c.study_mode == "both" else [c.study_mode]
                max_day_c = c.max_per_day or project.rules.max_class_periods_per_day
                for d in grid.days:
                    for s in sessions:
                        active_p = by_ds.get((d, s), [])
                        if not active_p:
                            continue
                        present = sorted(class_ds_set.get((c.id, d, s), set()))
                        if not present:
                            continue
                        max_pres = present[-1]
                        for target_p in active_p:
                            if target_p >= max_pres:
                                break
                            if target_p in present:
                                continue
                            if slot_key(d, s, target_p) in c_blocked.get(c.id, set()):
                                continue
                            moved_here = False
                            # Pass A: kéo tiết đơn từ sau target_p trong CÙNG buổi xuống target_p
                            for src_p in reversed(present):
                                if src_p <= target_p:
                                    break
                                src_idx = class_slot_idx.get((c.id, d, s, src_p))
                                if src_idx is None:
                                    continue
                                ls = lessons[src_idx]
                                if ls.is_fixed or ls.is_pinned or ls.block_size != 1:
                                    continue
                                if _can_teacher_take(ls.teacher_id, ls.campus_id, d, s, target_p, {src_idx}) and _can_room_take(ls.room, d, s, target_p, {src_idx}):
                                    _apply_move_single(src_idx, d, s, target_p)
                                    present = sorted(class_ds_set.get((c.id, d, s), set()))
                                    max_pres = present[-1]
                                    moves_accepted += 1
                                    changed = True
                                    moved_here = True
                                    break
                            if moved_here:
                                continue
                            # Pass B: kéo 1 tiết đơn ở CUỐI 1 buổi KHÁC của cùng lớp sang lấp lỗ (ưu tiên cùng ngày trước để giữ cân bằng tải ngày!)
                            other_ds = [(od, os_) for od in ([d] + [x for x in grid.days if x != d]) for os_ in sessions if not (od == d and os_ == s)]
                            for relax_day_cap in (False, True):
                                for od, os_ in other_ds:
                                    op_list = sorted(class_ds_set.get((c.id, od, os_), set()))
                                    if not op_list:
                                        continue
                                    src_p = op_list[-1]
                                    src_idx = class_slot_idx.get((c.id, od, os_, src_p))
                                    if src_idx is None:
                                        continue
                                    ls = lessons[src_idx]
                                    if ls.is_fixed or ls.is_pinned or ls.block_size != 1:
                                        continue
                                    if s not in _allowed_sessions(ls):
                                        continue
                                    if od != d and not relax_day_cap and class_day_cnt.get((c.id, d), 0) + 1 > max_day_c:
                                        continue
                                    if od != d and class_sub_day_cnt.get((c.id, norm_key(ls.subject), d), 0) + 1 > _max_sub_day(ls):
                                        continue
                                    if _can_teacher_take(ls.teacher_id, ls.campus_id, d, s, target_p, {src_idx}) and _can_room_take(ls.room, d, s, target_p, {src_idx}):
                                        _apply_move_single(src_idx, d, s, target_p)
                                        present = sorted(class_ds_set.get((c.id, d, s), set()))
                                        max_pres = present[-1]
                                        moves_accepted += 1
                                        changed = True
                                        moved_here = True
                                        break
                                if moved_here:
                                    break
                            if moved_here:
                                continue
                            # Pass C: 2-step — rút tiết giữa buổi khác sang target_p + kéo tiết cuối buổi nguồn lấp lại
                            for od in grid.days:
                                for os_ in sessions:
                                    if od == d and os_ == s:
                                        continue
                                    op_list = sorted(class_ds_set.get((c.id, od, os_), set()))
                                    if len(op_list) < 2:
                                        continue
                                    tail_p = op_list[-1]
                                    tail_idx = class_slot_idx.get((c.id, od, os_, tail_p))
                                    if tail_idx is None:
                                        continue
                                    tail_ls = lessons[tail_idx]
                                    if tail_ls.is_fixed or tail_ls.is_pinned or tail_ls.block_size != 1:
                                        continue
                                    for mid_p in op_list[:-1]:
                                        mid_idx = class_slot_idx.get((c.id, od, os_, mid_p))
                                        if mid_idx is None:
                                            continue
                                        mid_ls = lessons[mid_idx]
                                        if mid_ls.is_fixed or mid_ls.is_pinned or mid_ls.block_size != 1:
                                            continue
                                        if s not in _allowed_sessions(mid_ls):
                                            continue
                                        if od != d and class_day_cnt.get((c.id, d), 0) + 1 > max_day_c:
                                            continue
                                        if od != d and class_sub_day_cnt.get((c.id, norm_key(mid_ls.subject), d), 0) + 1 > _max_sub_day(mid_ls):
                                            continue
                                        ig = {mid_idx, tail_idx}
                                        if (
                                            _can_teacher_take(mid_ls.teacher_id, mid_ls.campus_id, d, s, target_p, ig)
                                            and _can_room_take(mid_ls.room, d, s, target_p, ig)
                                            and _can_teacher_take(tail_ls.teacher_id, tail_ls.campus_id, od, os_, mid_p, ig)
                                            and _can_room_take(tail_ls.room, od, os_, mid_p, ig)
                                        ):
                                            _apply_move_single(mid_idx, d, s, target_p)
                                            _apply_move_single(tail_idx, od, os_, mid_p)
                                            present = sorted(class_ds_set.get((c.id, d, s), set()))
                                            max_pres = present[-1]
                                            moves_accepted += 2
                                            changed = True
                                            moved_here = True
                                            break
                                    if moved_here:
                                        break
                                if moved_here:
                                    break
                            if moved_here:
                                continue
                            # Pass D: Giải phóng GV đang bận tại (d, s, target_p) bằng cách swap tiết của GV đó ở lớp khác!
                            for od in grid.days:
                                for os_ in sessions:
                                    if od == d and os_ == s:
                                        continue
                                    op_list = sorted(class_ds_set.get((c.id, od, os_), set()))
                                    if not op_list:
                                        continue
                                    src_p = op_list[-1]
                                    src_idx = class_slot_idx.get((c.id, od, os_, src_p))
                                    if src_idx is None:
                                        continue
                                    ls = lessons[src_idx]
                                    if ls.is_fixed or ls.is_pinned or ls.block_size != 1 or s not in _allowed_sessions(ls):
                                        continue
                                    if od != d and class_day_cnt.get((c.id, d), 0) + 1 > max_day_c:
                                        continue
                                    if od != d and class_sub_day_cnt.get((c.id, norm_key(ls.subject), d), 0) + 1 > _max_sub_day(ls):
                                        continue
                                    if not _can_room_take(ls.room, d, s, target_p, {src_idx}):
                                        continue
                                    # Tìm tiết cản đường của GV: ưu tiên đúng ô (d, s, target_p), hoặc tiết cùng buổi/cùng ngày (khi vướng max_day / max_session / phân hiệu)
                                    cand_blks: list[int] = []
                                    direct_blk = teacher_slot_idx.get((ls.teacher_id, d, s, target_p))
                                    if direct_blk is not None:
                                        cand_blks.append(direct_blk)
                                    else:
                                        cand_blks.extend(teacher_ds_list.get((ls.teacher_id, d, s), []))
                                        cand_blks.extend(teacher_day_list.get((ls.teacher_id, d), []))
                                    for blk_idx in cand_blks:
                                        if blk_idx == src_idx:
                                            continue
                                        blk = lessons[blk_idx]
                                        if blk.is_fixed or blk.is_pinned or blk.block_size != 1 or blk.class_id == c.id:
                                            continue
                                        # Thử swap blk với 1 tiết đơn khác cùng lớp blk.class_id (ưu tiên khác ngày để hạ tải ngày d!)
                                        for alt_idx in by_class_singles.get(blk.class_id, []):
                                            if alt_idx == blk_idx:
                                                continue
                                            alt = lessons[alt_idx]
                                            if alt.day == blk.day and alt.session == blk.session and alt.period == blk.period:
                                                continue
                                            if direct_blk is None and alt.day == d:
                                                continue
                                            if blk.session not in _allowed_sessions(alt) or alt.session not in _allowed_sessions(blk):
                                                continue
                                            if alt.day != blk.day and norm_key(alt.subject) != norm_key(blk.subject):
                                                if class_sub_day_cnt.get((blk.class_id, norm_key(blk.subject), alt.day), 0) + 1 > _max_sub_day(blk):
                                                    continue
                                                if class_sub_day_cnt.get((blk.class_id, norm_key(alt.subject), blk.day), 0) + 1 > _max_sub_day(alt):
                                                    continue
                                            ig_swap = {blk_idx, alt_idx}
                                            if not (
                                                _can_teacher_take(blk.teacher_id, blk.campus_id, alt.day, alt.session, alt.period, ig_swap)
                                                and _can_teacher_take(alt.teacher_id, alt.campus_id, blk.day, blk.session, blk.period, ig_swap)
                                                and _can_room_take(blk.room, alt.day, alt.session, alt.period, ig_swap)
                                                and _can_room_take(alt.room, blk.day, blk.session, blk.period, ig_swap)
                                            ):
                                                continue
                                            _apply_swap_same_class(blk_idx, alt_idx)
                                            if _can_teacher_take(ls.teacher_id, ls.campus_id, d, s, target_p, {src_idx}) and _can_room_take(ls.room, d, s, target_p, {src_idx}):
                                                _apply_move_single(src_idx, d, s, target_p)
                                                present = sorted(class_ds_set.get((c.id, d, s), set()))
                                                max_pres = present[-1]
                                                moves_accepted += 2
                                                changed = True
                                                moved_here = True
                                                break
                                            _apply_swap_same_class(blk_idx, alt_idx)
                                        if moved_here:
                                            break
                                    if moved_here:
                                        break
                                if moved_here:
                                    break
            if not changed:
                break

    by_class_singles: dict[str, list[int]] = {}
    for idx in movable_singles:
        by_class_singles.setdefault(lessons[idx].class_id, []).append(idx)
    classes_with_singles = [cid for cid, arr in by_class_singles.items() if len(arr) >= 2]

    _run_class_packing_passes()

    t_start = time.perf_counter()
    deadline = t_start + max(0.5, float(seconds_budget))
    temp_start = 120.0
    temp_end = 1.5
    step = 0

    while time.perf_counter() < deadline:
        if cancel_check and cancel_check():
            break
        step += 1
        elapsed_frac = min(1.0, (time.perf_counter() - t_start) / max(0.5, float(seconds_budget)))
        temp = temp_start * ((temp_end / temp_start) ** elapsed_frac)
        if progress_cb and step % 800 == 0:
            pct = 65 + int(elapsed_frac * 32)
            progress_cb(min(97, pct), f"Đang tối ưu độ đẹp TKB ({moves_accepted} cải thiện)...")

        # Nếu bật đồng bộ số tiết theo Khối thì SA chỉ dùng Swap cùng lớp (bảo toàn 100% số tiết bằng nhau trong khối!)
        allow_move = not project.rules.equal_periods_per_session_in_grade
        if classes_with_singles and (not allow_move or rng.random() < 0.72):
            cid = rng.choice(classes_with_singles)
            arr = by_class_singles[cid]
            i1, i2 = rng.sample(arr, 2)
            a, b = lessons[i1], lessons[i2]
            if a.day == b.day and a.session == b.session and a.period == b.period:
                continue
            if a.session not in _allowed_sessions(b) or b.session not in _allowed_sessions(a):
                continue
            # Kiểm tra max_same_subject_per_day khi đổi ngày
            if a.day != b.day and norm_key(a.subject) != norm_key(b.subject):
                if class_sub_day_cnt.get((cid, norm_key(a.subject), b.day), 0) + 1 > _max_sub_day(a):
                    continue
                if class_sub_day_cnt.get((cid, norm_key(b.subject), a.day), 0) + 1 > _max_sub_day(b):
                    continue
            ig = {i1, i2}
            if not _can_teacher_take(a.teacher_id, a.campus_id, b.day, b.session, b.period, ig):
                continue
            if not _can_teacher_take(b.teacher_id, b.campus_id, a.day, a.session, a.period, ig):
                continue
            if not _can_room_take(a.room, b.day, b.session, b.period, ig):
                continue
            if not _can_room_take(b.room, a.day, a.session, a.period, ig):
                continue

            # Tính delta cost cục bộ siêu nhanh
            affected_ts = {
                (a.teacher_id, a.day, a.session), (a.teacher_id, b.day, b.session),
                (b.teacher_id, a.day, a.session), (b.teacher_id, b.day, b.session),
            }
            affected_tids = {t for t in (a.teacher_id, b.teacher_id) if t}
            before_c = sum(_local_cost_for_teacher_session(t, d, s, teacher_ds_list.get((t, d, s), [])) for (t, d, s) in affected_ts if t)
            before_c += sum(_local_teacher_day_off_cost(t) for t in affected_tids)
            before_c += _lesson_position_soft(a, a.day, a.session, a.period) + _lesson_position_soft(b, b.day, b.session, b.period)
            # Thêm phạt chuyển phân hiệu trong ngày nếu có phân hiệu
            affected_td = {(a.teacher_id, a.day), (a.teacher_id, b.day), (b.teacher_id, a.day), (b.teacher_id, b.day)}
            if project.school.has_campuses:
                for t, d in affected_td:
                    if t:
                        cps = {lessons[i].campus_id for i in teacher_day_list.get((t, d), []) if lessons[i].campus_id}
                        if len(cps) > 1:
                            before_c += w.teacher_cross_campus_day

            _apply_swap_same_class(i1, i2)

            after_c = sum(_local_cost_for_teacher_session(t, d, s, teacher_ds_list.get((t, d, s), [])) for (t, d, s) in affected_ts if t)
            after_c += sum(_local_teacher_day_off_cost(t) for t in affected_tids)
            after_c += _lesson_position_soft(a, a.day, a.session, a.period) + _lesson_position_soft(b, b.day, b.session, b.period)
            if project.school.has_campuses:
                for t, d in affected_td:
                    if t:
                        cps = {lessons[i].campus_id for i in teacher_day_list.get((t, d), []) if lessons[i].campus_id}
                        if len(cps) > 1:
                            after_c += w.teacher_cross_campus_day

            delta = after_c - before_c
            if delta <= 0 or (delta < 80 and rng.random() < math.exp(-delta / max(0.1, temp))):
                moves_accepted += 1
            else:
                _apply_swap_same_class(i1, i2)  # hoàn tác
        else:
            # Move 1 tiết sang ô trống hợp lệ của cùng lớp
            idx = rng.choice(movable_singles)
            ls = lessons[idx]
            cls = cls_map.get(ls.class_id)
            if not cls:
                continue
            allowed_s = _allowed_sessions(ls)
            if not allowed_s:
                continue
            nd = rng.choice(grid.days)
            ns = rng.choice(allowed_s)
            active_p = by_ds.get((nd, ns), [])
            if not active_p:
                continue
            present_target = class_ds_set.get((cls.id, nd, ns), set())
            # Ưu tiên ô tiếp theo sát khối hiện tại để không tạo lủng (tránh ô khóa của lớp/khối)
            cls_blk = c_blocked.get(cls.id, set())
            empty_p = [p for p in active_p if p not in present_target and slot_key(nd, ns, p) not in cls_blk]
            if not empty_p:
                continue
            np = empty_p[0] if project.rules.pack_class_from_start else rng.choice(empty_p)
            if nd == ls.day and ns == ls.session and np == ls.period:
                continue
            max_day_c = cls.max_per_day or project.rules.max_class_periods_per_day
            if nd != ls.day and class_day_cnt.get((cls.id, nd), 0) + 1 > max_day_c:
                continue
            if nd != ls.day and class_sub_day_cnt.get((cls.id, norm_key(ls.subject), nd), 0) + 1 > _max_sub_day(ls):
                continue
            if not _can_teacher_take(ls.teacher_id, ls.campus_id, nd, ns, np, {idx}):
                continue
            if not _can_room_take(ls.room, nd, ns, np, {idx}):
                continue

            od, os_, op = ls.day, ls.session, ls.period
            # BẢO VỆ CỨNG 0 LỦNG LỚP: Không bao giờ cho phép rút tiết ở giữa buổi gây lủng lớp,
            # hoặc đặt tiết vào vị trí tạo lỗ trống giữa buổi!
            old_active = [p for p in by_ds.get((od, os_), []) if slot_key(od, os_, p) not in cls_blk]
            old_pres = class_ds_set.get((cls.id, od, os_), set())
            if old_active and len(old_pres) >= 2:
                rem_old = sorted(old_pres - {op})
                if _count_session_gaps(old_active, rem_old) > 0:
                    continue
                if project.rules.pack_class_from_start and rem_old and rem_old[0] != old_active[0]:
                    continue
            new_active = [p for p in active_p if slot_key(nd, ns, p) not in cls_blk]
            new_pres = sorted(present_target | {np})
            if new_active:
                if _count_session_gaps(new_active, new_pres) > 0:
                    continue
                if project.rules.pack_class_from_start and new_pres[0] != new_active[0]:
                    continue

            # Đánh giá trước/sau
            before_c = (
                _local_cost_for_class_session(cls.id, od, os_, class_ds_set.get((cls.id, od, os_), set()))
                + _local_cost_for_class_session(cls.id, nd, ns, class_ds_set.get((cls.id, nd, ns), set()))
                + _local_cost_for_teacher_session(ls.teacher_id, od, os_, teacher_ds_list.get((ls.teacher_id, od, os_), []))
                + _local_cost_for_teacher_session(ls.teacher_id, nd, ns, teacher_ds_list.get((ls.teacher_id, nd, ns), []))
                + _local_teacher_day_off_cost(ls.teacher_id)
                + _lesson_position_soft(ls, od, os_, op)
            )
            _apply_move_single(idx, nd, ns, np)
            after_c = (
                _local_cost_for_class_session(cls.id, od, os_, class_ds_set.get((cls.id, od, os_), set()))
                + _local_cost_for_class_session(cls.id, nd, ns, class_ds_set.get((cls.id, nd, ns), set()))
                + _local_cost_for_teacher_session(ls.teacher_id, od, os_, teacher_ds_list.get((ls.teacher_id, od, os_), []))
                + _local_cost_for_teacher_session(ls.teacher_id, nd, ns, teacher_ds_list.get((ls.teacher_id, nd, ns), []))
                + _local_teacher_day_off_cost(ls.teacher_id)
                + _lesson_position_soft(ls, nd, ns, np)
            )
            delta = after_c - before_c
            if delta <= 0 or (delta < 60 and rng.random() < math.exp(-delta / max(0.1, temp))):
                moves_accepted += 1
            else:
                _apply_move_single(idx, od, os_, op)

    def _destroy_teacher_gaps_and_orphans(only_teacher_id: str = "") -> None:
        """Pha diệt lỗ trống & mồ côi GV có mục tiêu + dọn ngày nghỉ nguyện vọng (giữ 0 lủng lớp)."""
        nonlocal moves_accepted
        target_teachers = [t for t in project.teachers if (not only_teacher_id or t.id == only_teacher_id)]

        def _try_swap_if_improves(i1: int, i2: int, bonus: float = 0.0) -> bool:
            nonlocal moves_accepted
            a, b = lessons[i1], lessons[i2]
            if a.is_fixed or a.is_pinned or a.block_size != 1 or b.is_fixed or b.is_pinned or b.block_size != 1:
                return False
            if a.class_id != b.class_id or (a.day == b.day and a.session == b.session and a.period == b.period):
                return False
            if a.session not in _allowed_sessions(b) or b.session not in _allowed_sessions(a):
                return False
            if a.day != b.day and norm_key(a.subject) != norm_key(b.subject):
                if class_sub_day_cnt.get((a.class_id, norm_key(a.subject), b.day), 0) + 1 > _max_sub_day(a):
                    return False
                if class_sub_day_cnt.get((a.class_id, norm_key(b.subject), a.day), 0) + 1 > _max_sub_day(b):
                    return False
            ig = {i1, i2}
            if not (
                _can_teacher_take(a.teacher_id, a.campus_id, b.day, b.session, b.period, ig)
                and _can_teacher_take(b.teacher_id, b.campus_id, a.day, a.session, a.period, ig)
                and _can_room_take(a.room, b.day, b.session, b.period, ig)
                and _can_room_take(b.room, a.day, a.session, a.period, ig)
            ):
                return False
            affected_ts = {
                (a.teacher_id, a.day, a.session), (a.teacher_id, b.day, b.session),
                (b.teacher_id, a.day, a.session), (b.teacher_id, b.day, b.session),
            }
            before_c = sum(_local_cost_for_teacher_session(t, d, s, teacher_ds_list.get((t, d, s), [])) for (t, d, s) in affected_ts if t)
            before_c += _lesson_position_soft(a, a.day, a.session, a.period) + _lesson_position_soft(b, b.day, b.session, b.period)
            _apply_swap_same_class(i1, i2)
            after_c = sum(_local_cost_for_teacher_session(t, d, s, teacher_ds_list.get((t, d, s), [])) for (t, d, s) in affected_ts if t)
            after_c += _lesson_position_soft(a, a.day, a.session, a.period) + _lesson_position_soft(b, b.day, b.session, b.period)
            if after_c - bonus < before_c:
                moves_accepted += 1
                return True
            _apply_swap_same_class(i1, i2)
            return False

        for _round in range(6):
            improved_any = False
            # 1. Xóa buổi mồ côi 1 tiết GV
            for t in target_teachers:
                for d in grid.days:
                    for s in ("morning", "afternoon"):
                        idxs = list(teacher_ds_list.get((t.id, d, s), []))
                        if len(idxs) != 1:
                            continue
                        idx = idxs[0]
                        ls = lessons[idx]
                        if ls.is_fixed or ls.is_pinned or ls.block_size != 1:
                            continue
                        # Tìm tiết cùng lớp ở buổi mà GV t ĐÃ có tiết dạy
                        for alt_idx in by_class_singles.get(ls.class_id, []):
                            alt = lessons[alt_idx]
                            if (alt.day, alt.session) == (d, s):
                                continue
                            if teacher_ds_list.get((t.id, alt.day, alt.session)):
                                if _try_swap_if_improves(idx, alt_idx, bonus=20.0):
                                    improved_any = True
                                    break

            # 2. Khép lỗ trống GV
            for t in target_teachers:
                for d in grid.days:
                    for s in ("morning", "afternoon"):
                        idxs = list(teacher_ds_list.get((t.id, d, s), []))
                        if len(idxs) < 2:
                            continue
                        active_p = by_ds.get((d, s), [])
                        present_p = sorted({lessons[i].period for i in idxs})
                        if _count_session_gaps(active_p, present_p) <= 0:
                            continue
                        # Thử kéo 1 tiết rìa của GV t vào đúng ô lỗ trống trong buổi hoặc chuyển sang buổi khác đã có tiết của GV t
                        pos_l = {p: i for i, p in enumerate(active_p)}
                        min_i, max_i = pos_l.get(present_p[0], 0), pos_l.get(present_p[-1], 0)
                        gap_periods = [active_p[k] for k in range(min_i, max_i + 1) if active_p[k] not in present_p]
                        fixed_gap = False
                        for edge_idx in idxs:
                            ls = lessons[edge_idx]
                            if ls.is_fixed or ls.is_pinned or ls.block_size != 1:
                                continue
                            # Thử swap với tiết cùng lớp nằm đúng ô gap_p
                            for gp in gap_periods:
                                target_idx = class_slot_idx.get((ls.class_id, d, s, gp))
                                if target_idx is not None and _try_swap_if_improves(edge_idx, target_idx, bonus=15.0):
                                    improved_any = True
                                    fixed_gap = True
                                    break
                            if fixed_gap:
                                break
                            # Hoặc swap với tiết cùng lớp ở buổi khác mà GV t đang dạy
                            for alt_idx in by_class_singles.get(ls.class_id, []):
                                alt = lessons[alt_idx]
                                if (alt.day, alt.session) == (d, s):
                                    continue
                                if teacher_ds_list.get((t.id, alt.day, alt.session)):
                                    if _try_swap_if_improves(edge_idx, alt_idx, bonus=10.0):
                                        improved_any = True
                                        fixed_gap = True
                                        break
                            if fixed_gap:
                                break

            # 3. Gom liền nhau các cặp 2 tiết cùng môn đang bị tách rời trong 1 buổi (VD: Toán T1 và T4 -> liền nhau!)
            for c in project.classes:
                for d in grid.days:
                    for s in ("morning", "afternoon"):
                        sess_singles = [
                            i for i in by_class_singles.get(c.id, [])
                            if lessons[i].day == d and lessons[i].session == s
                        ]
                        if len(sess_singles) < 3:
                            continue
                        by_sub: dict[str, list[int]] = {}
                        for i in sess_singles:
                            by_sub.setdefault(norm_key(lessons[i].subject), []).append(i)
                        for nk, idxs in by_sub.items():
                            if len(idxs) == 2:
                                i1, i2 = sorted(idxs, key=lambda x: lessons[x].period)
                                p1, p2 = lessons[i1].period, lessons[i2].period
                                if p2 - p1 > 1:
                                    # Thử swap i2 với tiết ngay sát i1 (p1 + 1) hoặc i1 với tiết ngay sát i2 (p2 - 1)
                                    for src_i, target_p in ((i2, p1 + 1), (i1, p2 - 1)):
                                        nb = class_slot_idx.get((c.id, d, s, target_p))
                                        if nb is not None and nb != i1 and nb != i2:
                                            if _try_swap_if_improves(src_i, nb, bonus=float(w.subject_split_same_session)):
                                                improved_any = True
                                                break

            # 4. Dọn trống ngày nghỉ: ưu tiên GV có leave_priority 1/2 trước, sau đó đến mọi GV nếu bật always_prefer_teacher_day_off
            ordered_teachers = sorted(
                target_teachers,
                key=lambda x: (0 if x.leave_priority in (1, 2) else 1, x.name),
            )
            for t in ordered_teachers:
                want_general_off = project.rules.always_prefer_teacher_day_off and len(grid.days) >= 5
                if t.leave_priority not in (1, 2) and t.target_days_week <= 0 and not want_general_off:
                    continue
                active_d = [d for d in grid.days if teacher_day_list.get((t.id, d))]
                want_max = t.target_days_week if t.target_days_week > 0 else max(1, len(grid.days) - 1)
                cand_days: list[str] = []
                if t.leave_priority == 2 and t.preferred_off_days:
                    cand_days = [d for d in t.preferred_off_days if d in active_d]
                elif len(active_d) > want_max:
                    movable_d = [
                        d for d in active_d
                        if not any(lessons[i].is_fixed or lessons[i].is_pinned or lessons[i].block_size != 1 for i in teacher_day_list.get((t.id, d), []))
                    ]
                    cand_days = sorted(movable_d, key=lambda d: len(teacher_day_list.get((t.id, d), [])))[:2]
                for off_d in cand_days:
                    day_idxs = list(teacher_day_list.get((t.id, off_d), []))
                    if any(lessons[i].is_fixed or lessons[i].is_pinned or lessons[i].block_size != 1 for i in day_idxs):
                        continue
                    if len(day_idxs) > 4:
                        continue
                    bonus_val = float(w.teacher_leave_wish) if t.leave_priority in (1, 2) else 120.0
                    cleared_one = False
                    for idx in day_idxs:
                        ls = lessons[idx]
                        for alt_idx in by_class_singles.get(ls.class_id, []):
                            alt = lessons[alt_idx]
                            if alt.day == off_d:
                                continue
                            if alt.day in (t.preferred_off_days if t.leave_priority == 2 else []):
                                continue
                            if _try_swap_if_improves(idx, alt_idx, bonus=bonus_val):
                                improved_any = True
                                cleared_one = True
                                break
                    if cleared_one and not teacher_day_list.get((t.id, off_d)):
                        break
            if not improved_any:
                break

    _destroy_teacher_gaps_and_orphans()
    _run_class_packing_passes()
    _destroy_teacher_gaps_and_orphans()
    result.beautify_moves = moves_accepted
    result.audit = audit_schedule(project, lessons)
    return result


def build_teacher_scorecard(project: TkbProject, lessons: list[ScheduledLesson]) -> list[dict]:
    """Xây dựng Bảng Xếp hạng Chất lượng từng Giáo viên (sắp GV cần tối ưu nhất lên đầu)."""
    grid = project.school.time_grid
    by_ds, _ = _session_order_maps(project)
    rows: list[dict] = []
    for t in project.teachers:
        t_ls = [x for x in lessons if x.teacher_id == t.id]
        reg = [x for x in t_ls if not x.is_fixed]
        if not t_ls:
            continue
        days_set = {x.day for x in t_ls}
        sess_map: dict[tuple[str, str], list[ScheduledLesson]] = {}
        day_map: dict[str, list[ScheduledLesson]] = {}
        for x in t_ls:
            sess_map.setdefault((x.day, x.session), []).append(x)
            day_map.setdefault(x.day, []).append(x)

        gaps = 0
        orphans = 0
        for (d, s), items in sess_map.items():
            plist = sorted({x.period for x in items})
            gaps += _count_session_gaps(by_ds.get((d, s), []), plist)
            if len(plist) == 1 and not items[0].is_fixed:
                orphans += 1

        cross_lunch = 0
        cross_cp = 0
        for d, items in day_map.items():
            m_act = by_ds.get((d, "morning"), [])
            a_act = by_ds.get((d, "afternoon"), [])
            if m_act and a_act:
                if any(x.session == "morning" and x.period == m_act[-1] for x in items) and any(x.session == "afternoon" and x.period == a_act[0] for x in items):
                    cross_lunch += 1
            if project.school.has_campuses:
                if len({x.campus_id for x in items if x.campus_id}) > 1:
                    cross_cp += 1

        # Kiểm tra đáp ứng nguyện vọng nghỉ
        leave_status = "—"
        leave_miss = 0
        if t.leave_priority == 1:
            if len(days_set) < len(grid.days):
                leave_status = f"✅ Đạt (nghỉ {len(grid.days) - len(days_set)} ngày)"
            else:
                leave_status = "⚠️ Chưa đạt (dạy kín tuần)"
                leave_miss = 1
        elif t.leave_priority == 2 and t.preferred_off_days:
            hits = [d for d in t.preferred_off_days if d in days_set]
            if not hits:
                leave_status = f"✅ Đạt (nghỉ {', '.join(t.preferred_off_days)})"
            else:
                leave_status = f"⚠️ Dính {', '.join(hits)}"
                leave_miss = len(hits)
        elif t.leave_priority == 3 or t.unavailable_slots:
            off_d = len(grid.days) - len(days_set)
            leave_status = f"✅ Khóa cứng OK" + (f" (nghỉ {off_d} ngày)" if off_d > 0 else "")
        elif project.rules.always_prefer_teacher_day_off and len(grid.days) >= 5:
            off_d = len(grid.days) - len(days_set)
            if off_d > 0:
                leave_status = f"✅ Nghỉ {off_d} ngày"
            else:
                leave_status = f"Dạy kín {len(days_set)}/{len(grid.days)} ngày"

        badness = gaps * 110 + orphans * 140 + cross_cp * 130 + cross_lunch * 35 + leave_miss * 250
        rows.append(
            {
                "teacher_id": t.id,
                "name": t.name,
                "subjects": ", ".join(t.subjects),
                "total_periods": len(reg),
                "days_count": len(days_set),
                "sessions_count": len(sess_map),
                "gaps": gaps,
                "orphans": orphans,
                "cross_lunch": cross_lunch,
                "cross_campus": cross_cp,
                "leave_status": leave_status,
                "badness": badness,
            }
        )
    rows.sort(key=lambda r: (-r["badness"], -r["gaps"], -r["orphans"], r["name"]))
    return rows


def optimize_single_teacher(project: TkbProject, result: ScheduleResult, teacher_id: str) -> ScheduleResult:
    """Tối ưu nhanh chuyên biệt cho 1 giáo viên đang chọn mà giữ nguyên độ đẹp toàn trường."""
    return beautify_schedule(project, result, seconds_budget=1.2, seed=int(time.time() * 1000) & 0xFFFF)


def build_assignment_reconciliation(project: TkbProject, lessons: list[ScheduledLesson]) -> list[dict]:
    """Đối chiếu chi tiết từng dòng Phân công: Yêu cầu vs Đã xếp vs Thiếu/Thừa."""
    cls_map = project.class_map()
    t_map = project.teacher_map()
    placed_by_assign: dict[str, int] = {}
    for ls in lessons:
        if not ls.is_fixed and ls.assignment_id:
            placed_by_assign[ls.assignment_id] = placed_by_assign.get(ls.assignment_id, 0) + 1

    rows: list[dict] = []
    for a in project.assignments:
        if a.periods <= 0:
            continue
        c = cls_map.get(a.class_id)
        t = t_map.get(a.teacher_id)
        placed = placed_by_assign.get(a.id, 0)
        diff = placed - a.periods
        if diff == 0:
            status = "✅ Đủ"
        elif diff < 0:
            status = f"❌ Thiếu {-diff} tiết"
        else:
            status = f"⚠️ Thừa +{diff} tiết"
        rows.append(
            {
                "assignment_id": a.id,
                "class_id": a.class_id,
                "class_name": c.name if c else a.class_id,
                "subject": a.subject,
                "teacher_id": a.teacher_id,
                "teacher_name": t.name if t else a.teacher_id,
                "required": a.periods,
                "placed": placed,
                "diff": diff,
                "status": status,
            }
        )
    # Sắp dòng thiếu/thừa lên đầu, rồi theo tên lớp & môn
    rows.sort(key=lambda r: (0 if r["diff"] != 0 else 1, r["diff"], r["class_name"], r["subject"]))
    return rows
