"""Động cơ Xếp Thời khóa biểu Bitmask + MRV + Kempe Ejection Chain + LNS.

Hỗ trợ đầy đủ:
- Trường 1 điểm trường hoặc nhiều phân hiệu (cấm đổi buổi / đệm K tiết / cấm đổi ngày)
- Học 2 ca (dùng chung phòng giữa ca sáng/chiều), học 2 buổi/ngày, hoặc hỗn hợp theo lớp
- Lưới khung tiết tùy biến bất kỳ (Sáng 1-4 Chiều 7-10, Sáng 1-5 Chiều 6-10, khóa ô bất kỳ)
- Tiết cố định (Chào cờ, Sinh hoạt lớp gắn GVCN) & Tiết đã ghim (Pinned)
- Tiết đôi (block 2 tiết liền kề không cắt buổi), Phòng BM có sức chứa (capacity), Họp tổ CM, Lịch bận GV
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import random
import time
from typing import Callable

from core.beautifier import audit_schedule, beautify_schedule
from core.curriculum import norm_key, room_matches_need
from core.diagnostics import run_diagnostics
from core.models import (
    Assignment,
    ClassInfo,
    PinnedLesson,
    ScheduledLesson,
    ScheduleResult,
    Teacher,
    TkbProject,
    UnplacedLesson,
    new_id,
    parse_distribution_pattern,
    slot_key,
)


@dataclass
class _SlotMeta:
    idx: int
    day: str
    day_idx: int
    session: str
    period: int
    pos_in_session: int
    key: str
    next_adj_idx: int  # -1 nếu không có tiết liền kề sau trong cùng buổi
    is_last_morning: bool
    is_first_afternoon: bool
    is_late_period: bool


@dataclass
class _LessonBlock:
    block_idx: int
    block_id: str
    assignment_id: str
    class_id: str
    teacher_id: str
    subject: str
    subject_key: str
    campus_id: str
    size: int  # 1 hoặc 2 (tiết đôi)
    need_special_room: bool
    candidate_rooms: list[str]  # rỗng -> dùng phòng lớp
    allowed_sessions: list[str]
    max_per_day: int
    is_heavy: bool
    avoid_last_morning: bool
    avoid_first_afternoon: bool
    session_pref: str
    pinned: PinnedLesson | None = None


def _build_slot_index(project: TkbProject) -> tuple[list[_SlotMeta], dict[str, int], dict[tuple[str, str], list[int]]]:
    grid = project.school.time_grid
    slots: list[_SlotMeta] = []
    key_to_idx: dict[str, int] = {}
    ds_slots: dict[tuple[str, str], list[int]] = {}

    for d_idx, day in enumerate(grid.days):
        for session in ("morning", "afternoon"):
            active_p = grid.active_session_periods(day, session)
            breaks = set(grid.break_after_morning_periods if session == "morning" else grid.break_after_afternoon_periods)
            cur_idxs: list[int] = []
            for pos, period in enumerate(active_p):
                s_idx = len(slots)
                sk = slot_key(day, session, period)
                meta = _SlotMeta(
                    idx=s_idx,
                    day=day,
                    day_idx=d_idx,
                    session=session,
                    period=period,
                    pos_in_session=pos,
                    key=sk,
                    next_adj_idx=-1,
                    is_last_morning=(session == "morning" and pos == len(active_p) - 1),
                    is_first_afternoon=(session == "afternoon" and pos == 0),
                    is_late_period=(len(active_p) >= 4 and pos >= len(active_p) - 1),
                )
                slots.append(meta)
                key_to_idx[sk] = s_idx
                cur_idxs.append(s_idx)
            # Gắn con trỏ tiết liền kề cho tiết đôi (chỉ liền kề khi không nhảy qua ô bị tắt và không qua ra chơi chặn)
            for k in range(len(cur_idxs) - 1):
                s1 = slots[cur_idxs[k]]
                s2 = slots[cur_idxs[k + 1]]
                if s2.period == s1.period + 1 and s1.period not in breaks:
                    s1.next_adj_idx = s2.idx
            ds_slots[(day, session)] = cur_idxs
    return slots, key_to_idx, ds_slots


def _build_blocks(project: TkbProject) -> list[_LessonBlock]:
    cls_map = project.class_map()
    t_map = project.teacher_map()
    pins_by_assign: dict[str, list[PinnedLesson]] = {}
    for pin in project.pinned_lessons:
        pins_by_assign.setdefault(pin.assignment_id, []).append(pin)

    blocks: list[_LessonBlock] = []
    for a in project.assignments:
        if a.periods <= 0:
            continue
        cls = cls_map.get(a.class_id)
        teacher = t_map.get(a.teacher_id)
        if not cls or not teacher:
            continue
        sub_cfg = project.get_subject_config(a.subject)
        campus_id = cls.campus_id if project.school.has_campuses else ""
        # Xác định buổi được phép
        base_sessions = ["morning", "afternoon"] if cls.study_mode == "both" else [cls.study_mode]
        pref = a.session_pref or (sub_cfg.session_pref if sub_cfg else "any")
        if pref == "morning_only":
            allowed_sessions = [s for s in base_sessions if s == "morning"]
        elif pref == "afternoon_only":
            allowed_sessions = [s for s in base_sessions if s == "afternoon"]
        else:
            allowed_sessions = base_sessions

        # Xác định phòng BM ứng viên (đúng phân hiệu)
        need = a.room_need.strip() or (sub_cfg.room_type.strip() if sub_cfg else "")
        cand_rooms: list[str] = []
        if need:
            cand_rooms = [
                r.name for r in project.rooms
                if room_matches_need(r.subjects, r.name, need)
                and (not project.school.has_campuses or not campus_id or r.is_shared_campus or r.campus_id == campus_id)
            ]

        # Số cặp tiết đôi theo khuôn phân bổ (distribution_pattern) hoặc double_periods
        fallback_dbl = a.double_periods if a.double_periods >= 0 else (sub_cfg.double_periods if sub_cfg else 0)
        eff_pattern = a.distribution_pattern.strip() or (sub_cfg.distribution_pattern.strip() if sub_cfg else "")
        dbl, singles_count, pat_max_day = parse_distribution_pattern(eff_pattern, a.periods, fallback_dbl)
        max_pd = a.max_per_day or pat_max_day or (sub_cfg.max_per_day if sub_cfg else project.rules.max_same_subject_per_day)
        if a.max_per_day == 0 and pat_max_day == 0:
            max_pd = min(max_pd, project.rules.max_same_subject_per_day)
        if dbl > 0:
            max_pd = max(max_pd, 2)

        room_periods_left = (a.room_periods if a.room_periods > 0 else a.periods) if cand_rooms else 0
        assign_pins = list(pins_by_assign.get(a.id, []))

        # Tạo block cho tiết đã ghim trước
        remaining_dbl = dbl
        remaining_singles = singles_count
        for pin in assign_pins:
            bsize = 2 if (pin.is_double_start and remaining_dbl > 0) else 1
            if bsize == 2:
                remaining_dbl -= 1
            elif remaining_singles > 0:
                remaining_singles -= 1
            elif remaining_dbl > 0:
                remaining_dbl -= 1
                remaining_singles += 1
            else:
                continue
            use_rm = room_periods_left > 0
            if use_rm:
                room_periods_left = max(0, room_periods_left - bsize)
            blocks.append(
                _LessonBlock(
                    block_idx=len(blocks),
                    block_id=new_id("blk"),
                    assignment_id=a.id,
                    class_id=cls.id,
                    teacher_id=teacher.id,
                    subject=a.subject,
                    subject_key=norm_key(a.subject),
                    campus_id=campus_id,
                    size=bsize,
                    need_special_room=use_rm,
                    candidate_rooms=[pin.room] if pin.room else (cand_rooms if use_rm else [cls.home_room or cls.name]),
                    allowed_sessions=allowed_sessions,
                    max_per_day=max_pd,
                    is_heavy=sub_cfg.is_heavy if sub_cfg else False,
                    avoid_last_morning=sub_cfg.avoid_last_morning if sub_cfg else False,
                    avoid_first_afternoon=sub_cfg.avoid_first_afternoon if sub_cfg else False,
                    session_pref=pref,
                    pinned=pin,
                )
            )

        # Tạo các block tiết đôi còn lại
        for _ in range(remaining_dbl):
            use_rm = room_periods_left > 0
            if use_rm:
                room_periods_left = max(0, room_periods_left - 2)
            blocks.append(
                _LessonBlock(
                    block_idx=len(blocks),
                    block_id=new_id("blk"),
                    assignment_id=a.id,
                    class_id=cls.id,
                    teacher_id=teacher.id,
                    subject=a.subject,
                    subject_key=norm_key(a.subject),
                    campus_id=campus_id,
                    size=2,
                    need_special_room=use_rm,
                    candidate_rooms=cand_rooms if use_rm else [cls.home_room or cls.name],
                    allowed_sessions=allowed_sessions,
                    max_per_day=max_pd,
                    is_heavy=sub_cfg.is_heavy if sub_cfg else False,
                    avoid_last_morning=sub_cfg.avoid_last_morning if sub_cfg else False,
                    avoid_first_afternoon=sub_cfg.avoid_first_afternoon if sub_cfg else False,
                    session_pref=pref,
                )
            )

        # Tạo các block tiết đơn còn lại
        for _ in range(remaining_singles):
            use_rm = room_periods_left > 0
            if use_rm:
                room_periods_left = max(0, room_periods_left - 1)
            blocks.append(
                _LessonBlock(
                    block_idx=len(blocks),
                    block_id=new_id("blk"),
                    assignment_id=a.id,
                    class_id=cls.id,
                    teacher_id=teacher.id,
                    subject=a.subject,
                    subject_key=norm_key(a.subject),
                    campus_id=campus_id,
                    size=1,
                    need_special_room=use_rm,
                    candidate_rooms=cand_rooms if use_rm else [cls.home_room or cls.name],
                    allowed_sessions=allowed_sessions,
                    max_per_day=max_pd,
                    is_heavy=sub_cfg.is_heavy if sub_cfg else False,
                    avoid_last_morning=sub_cfg.avoid_last_morning if sub_cfg else False,
                    avoid_first_afternoon=sub_cfg.avoid_first_afternoon if sub_cfg else False,
                    session_pref=pref,
                )
            )
    return blocks


def _compute_grade_template_mask(
    project: TkbProject,
    slots: list[_SlotMeta],
    ds_slots: dict[tuple[str, str], list[int]],
    class_blocked_mask: dict[str, int],
    fixed_class_slots: dict[tuple[str, str, str], set[int]],
    pinned_class_slots: dict[str, set[int]],
) -> dict[str, int]:
    """Tính mặt nạ ô thừa theo chuẩn Khối để:
    1) Các lớp cùng khối có số tiết mỗi buổi BẰNG NHAU (cùng giờ tan học).
    2) Các ngày không khóa nghỉ xếp đều, dồn tiết/buổi trống về cuối tuần (T5, T6).
    3) Đảm bảo 0 lủng tiết lớp từ gốc!
    """
    rules = project.rules
    if not (rules.equal_periods_per_session_in_grade or rules.pack_empty_to_end_of_week):
        return {}
    grid = project.school.time_grid
    # Tổng số tiết cần xếp của từng lớp (gồm cả tiết cố định SHL/Chào cờ)
    req_by_cls: dict[str, int] = {c.id: 0 for c in project.classes}
    for a in project.assignments:
        if a.periods > 0 and a.class_id in req_by_cls:
            req_by_cls[a.class_id] += a.periods
    for c in project.classes:
        for d in grid.days:
            for s in ("morning", "afternoon"):
                req_by_cls[c.id] += len(fixed_class_slots.get((c.id, d, s), set()))

    # Gom nhóm lớp theo (grade, study_mode, blocked_mask, total_req) để cùng khối dùng 1 khuôn y hệt nhau
    extra_mask: dict[str, int] = {}
    cache_targets: dict[tuple[str, str, int, int], dict[tuple[str, str], int]] = {}

    for c in project.classes:
        c_blk = class_blocked_mask.get(c.id, 0)
        total_req = req_by_cls.get(c.id, 0)
        sessions = ["morning", "afternoon"] if c.study_mode == "both" else [c.study_mode]
        open_ds: dict[tuple[str, str], list[int]] = {}
        for d in grid.days:
            for s in sessions:
                avail = [si for si in ds_slots.get((d, s), []) if not (c_blk & (1 << si))]
                open_ds[(d, s)] = avail
        total_avail = sum(len(v) for v in open_ds.values())
        if total_req <= 0 or total_req >= total_avail:
            continue

        # Bảo vệ tối thiểu để bao phủ mọi tiết cố định (VD: SHL tiết cuối)
        min_ds: dict[tuple[str, str], int] = {}
        for (d, s), avail in open_ds.items():
            fset = fixed_class_slots.get((c.id, d, s), set())
            if not fset:
                min_ds[(d, s)] = 0
            else:
                last_pos = max((idx + 1 for idx, si in enumerate(avail) if si in fset), default=0)
                min_ds[(d, s)] = last_pos

        ckey = (c.grade if rules.equal_periods_per_session_in_grade else c.id, c.study_mode, c_blk, total_req)
        targets = cache_targets.get(ckey)
        if targets is None:
            targets = {k: min_ds.get(k, 0) for k in open_ds}
            if c.study_mode != "both":
                # 1 buổi/ngày: chia đều các ngày mở, dư dồn đầu tuần (tiết trống dồn cuối tuần)
                open_days = [d for d in grid.days if open_ds.get((d, sessions[0]))]
                rem = total_req - sum(targets.values())
                while rem > 0:
                    progressed = False
                    # Chọn các ngày có số tiết hiện tại nhỏ nhất, ưu tiên đầu tuần trước
                    min_v = min(
                        (targets[(d, sessions[0])] for d in open_days if targets[(d, sessions[0])] < len(open_ds[(d, sessions[0])])),
                        default=99,
                    )
                    for d in open_days:
                        k = (d, sessions[0])
                        if rem <= 0:
                            break
                        if targets[k] == min_v and targets[k] < len(open_ds[k]):
                            targets[k] += 1
                            rem -= 1
                            progressed = True
                    if not progressed:
                        break
            else:
                # 2 buổi/ngày:
                # - Các buổi chiều mở dùng đầy đủ (tránh buổi chiều 1 tiết), dồn buổi chiều trống về ngày cuối!
                # - Các buổi sáng mở chia đều 4-5 tiết/buổi, dồn tiết 5 trống về cuối tuần!
                m_days = [d for d in grid.days if open_ds.get((d, "morning"))]
                a_days = [d for d in grid.days if open_ds.get((d, "afternoon"))]
                m_cap = sum(len(open_ds[(d, "morning")]) for d in m_days)
                a_cap = sum(len(open_ds[(d, "afternoon")]) for d in a_days)
                # Số tiết buổi sáng lý tưởng: đều ~4-5 tiết/buổi (tối đa m_cap, tối thiểu total_req - a_cap)
                # Ưu tiên giữ các buổi chiều đầy trọn vẹn rồi dồn buổi chiều dư về cuối tuần
                min_af_used = max(0, total_req - m_cap)
                # Tính số buổi chiều đầy cần thiết sao cho buổi sáng gọn đều (VD: 31t -> 22 sáng + 9 chiều = 3 chiều x 3t)
                a_caps_list = [len(open_ds[(d, "afternoon")]) for d in a_days]
                chosen_a = 0
                best_a_sum = 0
                for cnt_a in range(len(a_days) + 1):
                    s_a = sum(a_caps_list[:cnt_a])
                    s_m = total_req - s_a
                    if s_a >= sum(min_ds.get((d, "afternoon"), 0) for d in a_days) and 0 <= s_m <= m_cap:
                        # Đủ chỗ cho sáng; dừng ngay khi trung bình buổi sáng <= (max_m - 0.5) (tức 4-5 tiết/sáng rất đẹp!)
                        chosen_a = cnt_a
                        best_a_sum = s_a
                        if m_days and (s_m / len(m_days)) <= max(4.4, (m_cap / len(m_days)) - 0.4):
                            break
                if best_a_sum < min_af_used:
                    best_a_sum = min(a_cap, min_af_used)
                # Điền buổi chiều từ đầu tuần (T2, T3, T4...), dồn buổi chiều trống về cuối tuần (T5, T6)
                rem_a = best_a_sum - sum(targets.get((d, "afternoon"), 0) for d in a_days)
                for d in a_days:
                    if rem_a <= 0:
                        break
                    k = (d, "afternoon")
                    add = min(rem_a, len(open_ds[k]) - targets[k])
                    targets[k] += add
                    rem_a -= add
                # Điền buổi sáng chia đều giữa các ngày mở, dư dồn đầu tuần (tiết 5 trống dồn cuối tuần)
                rem_m = total_req - sum(targets.values())
                while rem_m > 0:
                    progressed = False
                    min_v = min(
                        (targets[(d, "morning")] for d in m_days if targets[(d, "morning")] < len(open_ds[(d, "morning")])),
                        default=99,
                    )
                    for d in m_days:
                        k = (d, "morning")
                        if rem_m <= 0:
                            break
                        if targets[k] == min_v and targets[k] < len(open_ds[k]):
                            targets[k] += 1
                            rem_m -= 1
                            progressed = True
                    if not progressed:
                        break
            cache_targets[ckey] = targets

        # Tạo bitmask chặn các ô vượt quá target (giữ nguyên mọi ô pinned / fixed)
        pin_set = pinned_class_slots.get(c.id, set())
        cm = 0
        for (d, s), avail in open_ds.items():
            t_cnt = targets.get((d, s), len(avail))
            for pos_i, si in enumerate(avail):
                if pos_i >= t_cnt and si not in pin_set and si not in fixed_class_slots.get((c.id, d, s), set()):
                    cm |= (1 << si)
        extra_mask[c.id] = cm
    return extra_mask


def solve_schedule(
    project: TkbProject,
    progress_cb: Callable[[int, str], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> ScheduleResult:
    """Chạy trọn bộ: Tiền kiểm -> Xếp khả thi 100% -> Gói buổi & Tối ưu độ đẹp -> Audit."""
    res = _solve_schedule_core(project, progress_cb=progress_cb, cancel_check=cancel_check, use_grade_template=True)
    # Nếu khuôn cứng đồng bộ khối gặp nút thắt GV quá chặt khiến thiếu tiết -> tự nới khuôn để bảo đảm xếp đủ 100%
    if res.status != "complete" and (project.rules.equal_periods_per_session_in_grade or project.rules.pack_empty_to_end_of_week):
        if not (cancel_check and cancel_check()):
            res2 = _solve_schedule_core(project, progress_cb=progress_cb, cancel_check=cancel_check, use_grade_template=False)
            if (res2.placed_periods, -res2.audit.hard_violations) > (res.placed_periods, -res.audit.hard_violations):
                return res2
    return res


def _solve_schedule_core(
    project: TkbProject,
    progress_cb: Callable[[int, str], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
    use_grade_template: bool = True,
) -> ScheduleResult:
    """Lõi xếp lịch hỗ trợ khuôn đồng bộ số tiết theo Khối."""
    t0 = time.perf_counter()
    project.rules.sync_weights_from_levels()
    if progress_cb:
        progress_cb(3, "Đang kiểm tra tiền khả thi dữ liệu...")

    diag = run_diagnostics(project)
    if not diag.ok:
        return ScheduleResult(
            status="infeasible",
            lessons=[],
            unplaced=[
                UnplacedLesson(
                    assignment_id="",
                    class_id="",
                    teacher_id="",
                    subject="Tiền kiểm lỗi",
                    reason=err.message,
                )
                for err in diag.errors
            ],
            total_required_periods=project.total_assigned_periods(),
            placed_periods=0,
            elapsed_ms=int((time.perf_counter() - t0) * 1000),
            generated_at=datetime.now().isoformat(timespec="seconds"),
        )

    slots, key_to_idx, ds_slots = _build_slot_index(project)
    blocks = _build_blocks(project)
    total_req = sum(b.size for b in blocks)
    if not blocks:
        return ScheduleResult(
            status="empty",
            total_required_periods=0,
            placed_periods=0,
            elapsed_ms=int((time.perf_counter() - t0) * 1000),
            generated_at=datetime.now().isoformat(timespec="seconds"),
        )

    cls_map = project.class_map()
    t_map = project.teacher_map()
    room_cap = {r.name: r.capacity for r in project.rooms}
    grid = project.school.time_grid
    travel = project.school.campus_travel
    rules = project.rules

    seed = rules.random_seed if rules.random_seed else int(time.time() * 1000) & 0xFFFFFFFF
    rng = random.Random(seed)

    # ---- Khởi tạo Bitmask trạng thái chiếm dụng ----
    class_mask: dict[str, int] = {c.id: 0 for c in project.classes}
    teacher_mask: dict[str, int] = {t.id: 0 for t in project.teachers}
    teacher_unavail_mask: dict[str, int] = {}
    for t in project.teachers:
        m = 0
        for sk in project.teacher_unavailable_set(t):
            if sk in key_to_idx:
                m |= 1 << key_to_idx[sk]
        teacher_unavail_mask[t.id] = m

    # Lưu chiếm dụng chi tiết để kiểm tra nhanh
    class_slot_owner: dict[tuple[str, int], int] = {}  # (class_id, s_idx) -> block_idx (-1 = fixed)
    teacher_slot_owner: dict[tuple[str, int], int] = {}  # (teacher_id, s_idx) -> block_idx (-1 = fixed)
    room_slot_count: dict[tuple[str, int], int] = {}
    room_slot_owners: dict[tuple[str, int], list[int]] = {}
    class_day_count: dict[tuple[str, int], int] = {}
    class_sub_day_count: dict[tuple[str, str, int], int] = {}
    teacher_day_slots: dict[tuple[str, int], list[tuple[int, str]]] = {}  # (tid, day_idx) -> [(s_idx, campus_id)]
    teacher_ds_slots: dict[tuple[str, int, str], list[tuple[int, str]]] = {}  # (tid, day_idx, session) -> [(s_idx, campus_id)]

    # Đặt trước Tiết cố định (Chào cờ, Sinh hoạt lớp...)
    fixed_scheduled: list[ScheduledLesson] = []
    for fx in grid.fixed_slots:
        if fx.key not in key_to_idx:
            continue
        s_idx = key_to_idx[fx.key]
        sm = slots[s_idx]
        bit = 1 << s_idx
        for cls in project.classes:
            if not fx.applies_to_class(cls):
                continue
            class_mask[cls.id] |= bit
            class_slot_owner[(cls.id, s_idx)] = -1
            class_day_count[(cls.id, sm.day_idx)] = class_day_count.get((cls.id, sm.day_idx), 0) + 1
            tid = cls.homeroom_teacher_id if fx.use_homeroom_teacher else ""
            if tid and tid in teacher_mask:
                teacher_mask[tid] |= bit
                teacher_slot_owner[(tid, s_idx)] = -1
                cp_id = cls.campus_id if project.school.has_campuses else ""
                teacher_day_slots.setdefault((tid, sm.day_idx), []).append((s_idx, cp_id))
                teacher_ds_slots.setdefault((tid, sm.day_idx, sm.session), []).append((s_idx, cp_id))
            fixed_scheduled.append(
                ScheduledLesson(
                    lesson_uid=new_id("fxls"),
                    assignment_id="",
                    class_id=cls.id,
                    teacher_id=tid,
                    subject=fx.label,
                    day=sm.day,
                    session=sm.session,
                    period=sm.period,
                    room=cls.home_room or cls.name,
                    campus_id=cls.campus_id if project.school.has_campuses else "",
                    is_fixed=True,
                    is_pinned=True,
                    label=fx.label,
                )
            )

    # Bitmask ô khóa nghỉ theo từng lớp/khối (VD: khối 8, 9 nghỉ chiều T5, T6 dạy bồi dưỡng)
    class_blocked_mask: dict[str, int] = {}
    for c in project.classes:
        cm = 0
        for sk in project.class_blocked_set(c):
            si = key_to_idx.get(sk)
            if si is not None:
                cm |= (1 << si)
        class_blocked_mask[c.id] = cm

    # Khuôn đồng bộ số tiết theo Khối + dồn ô trống về cuối tuần
    if use_grade_template and (rules.equal_periods_per_session_in_grade or rules.pack_empty_to_end_of_week):
        fixed_cls_ds: dict[tuple[str, str, str], set[int]] = {}
        for fls in fixed_scheduled:
            si = key_to_idx.get(fls.slot)
            if si is not None:
                fixed_cls_ds.setdefault((fls.class_id, fls.day, fls.session), set()).add(si)
        pin_cls_set: dict[str, set[int]] = {}
        for b in blocks:
            if b.pinned:
                si = key_to_idx.get(slot_key(b.pinned.day, b.pinned.session, b.pinned.period))
                if si is not None:
                    pin_cls_set.setdefault(b.class_id, set()).add(si)
                    if b.size == 2 and slots[si].next_adj_idx >= 0:
                        pin_cls_set[b.class_id].add(slots[si].next_adj_idx)
        tpl_mask = _compute_grade_template_mask(project, slots, ds_slots, class_blocked_mask, fixed_cls_ds, pin_cls_set)
        for cid, m in tpl_mask.items():
            class_blocked_mask[cid] = class_blocked_mask.get(cid, 0) | m

    # Miền giá trị hợp lệ tĩnh cho từng block: danh sách start_slot_idx
    block_domains: list[list[int]] = []
    for b in blocks:
        if b.pinned:
            pk = slot_key(b.pinned.day, b.pinned.session, b.pinned.period)
            if pk in key_to_idx:
                s_idx = key_to_idx[pk]
                if b.size == 1 or slots[s_idx].next_adj_idx >= 0:
                    block_domains.append([s_idx])
                    continue
        dom: list[int] = []
        t_u = teacher_unavail_mask.get(b.teacher_id, 0)
        c_blk = class_blocked_mask.get(b.class_id, 0)
        c_fixed = class_mask.get(b.class_id, 0)
        t_fixed = teacher_mask.get(b.teacher_id, 0)
        for sm in slots:
            if sm.session not in b.allowed_sessions:
                continue
            if b.size == 1:
                bit = 1 << sm.idx
                if (c_fixed & bit) or (c_blk & bit) or (t_fixed & bit) or (t_u & bit):
                    continue
                dom.append(sm.idx)
            else:
                nxt = sm.next_adj_idx
                if nxt < 0:
                    continue
                bit = (1 << sm.idx) | (1 << nxt)
                if (c_fixed & bit) or (c_blk & bit) or (t_fixed & bit) or (t_u & bit):
                    continue
                dom.append(sm.idx)
        block_domains.append(dom)

    # Trạng thái gán hiện tại: block_idx -> (start_s_idx, room_name) hoặc None
    placed: list[tuple[int, str] | None] = [None] * len(blocks)

    def _slot_indices_for(b: _LessonBlock, start_idx: int) -> tuple[int, ...]:
        if b.size == 1:
            return (start_idx,)
        return (start_idx, slots[start_idx].next_adj_idx)

    def _choose_free_room(b: _LessonBlock, s_idxs: tuple[int, ...]) -> str | None:
        check_home = rules.check_home_room_collision
        for rname in b.candidate_rooms:
            if not rname:
                return ""
            is_special = rname in room_cap
            if not is_special and not check_home:
                return rname
            cap = room_cap.get(rname, 1)
            if all(room_slot_count.get((rname, si), 0) < cap for si in s_idxs):
                return rname
        return None

    def _check_teacher_constraints(b: _LessonBlock, s_idxs: tuple[int, ...], relax_soft_limits: bool = False) -> bool:
        tid = b.teacher_id
        t = t_map.get(tid)
        if not t:
            return True
        sm0 = slots[s_idxs[0]]
        d_idx = sm0.day_idx
        sess = sm0.session

        sess_list = teacher_ds_slots.get((tid, d_idx, sess), [])
        day_list = teacher_day_slots.get((tid, d_idx), [])

        if not relax_soft_limits:
            max_ps = t.max_periods_session or rules.max_teacher_periods_per_session
            max_pd = t.max_periods_day or rules.max_teacher_periods_per_day
            if len(sess_list) + b.size > max_ps:
                return False
            if len(day_list) + b.size > max_pd:
                return False

            # Kiểm tra số tiết liên tiếp tối đa của GV
            max_consec = t.max_consecutive or rules.max_teacher_consecutive
            if max_consec < len(ds_slots.get((sm0.day, sess), [])):
                positions = sorted({slots[si].pos_in_session for si, _ in sess_list} | {slots[si].pos_in_session for si in s_idxs})
                run = 1
                for k in range(1, len(positions)):
                    if positions[k] == positions[k - 1] + 1:
                        run += 1
                        if run > max_consec:
                            return False
                    else:
                        run = 1

        # Kiểm tra thông trưa & đổi phân hiệu trong ngày theo mức ràng buộc
        forbid_lunch = rules.forbid_teacher_cross_lunch or rules.rule_levels.get("teacher_cross_lunch") == "hard" or t.no_cross_lunch
        if forbid_lunch:
            for si in s_idxs:
                sm = slots[si]
                if sm.is_last_morning and any(slots[osi].is_first_afternoon for osi, _ in day_list):
                    return False
                if sm.is_first_afternoon and any(slots[osi].is_last_morning for osi, _ in day_list):
                    return False

        # Kiểm tra không cho GV bị lủng tiết nếu bật Bắt buộc (Cứng)
        if not relax_soft_limits and rules.rule_levels.get("teacher_gap") == "hard" and sess_list:
            positions = sorted({slots[si].pos_in_session for si, _ in sess_list} | {slots[si].pos_in_session for si in s_idxs})
            if positions[-1] - positions[0] + 1 > len(positions):
                return False

        # Kiểm tra nguyện vọng nghỉ 1 ngày nếu bật Bắt buộc (Cứng)
        if not relax_soft_limits and rules.rule_levels.get("teacher_leave_wish") == "hard":
            if t.leave_priority == 2 and sm0.day in t.preferred_off_days:
                return False
            if t.leave_priority == 1 and not day_list:
                used_d = sum(1 for di in range(len(grid.days)) if teacher_day_slots.get((tid, di)))
                if used_d >= max(1, len(grid.days) - 1):
                    return False

        # Kiểm tra phân hiệu (luôn là ràng buộc cứng)
        if project.school.has_campuses and b.campus_id:
            if travel.forbid_cross_session_same_day or rules.rule_levels.get("teacher_cross_campus_day") == "hard":
                if any(ocp and ocp != b.campus_id for _, ocp in day_list):
                    return False
            for osi, ocp in sess_list:
                if not ocp or ocp == b.campus_id:
                    continue
                pol, min_gap = travel.effective_policy(ocp, b.campus_id)
                if pol == "forbid_same_session":
                    return False
                if pol == "min_gap":
                    opos = slots[osi].pos_in_session
                    for si in s_idxs:
                        if abs(slots[si].pos_in_session - opos) < min_gap + 1:
                            return False
        return True

    def can_place(b_idx: int, start_idx: int, relax_soft: bool = False) -> str | None:
        b = blocks[b_idx]
        s_idxs = _slot_indices_for(b, start_idx)
        if s_idxs[-1] < 0:
            return None
        bit = 0
        for si in s_idxs:
            bit |= 1 << si
        if (class_mask[b.class_id] & bit) or (teacher_mask[b.teacher_id] & bit):
            return None
        sm0 = slots[start_idx]
        d_idx = sm0.day_idx
        if not relax_soft:
            cls = cls_map[b.class_id]
            max_c_day = cls.max_per_day or rules.max_class_periods_per_day
            if class_day_count.get((b.class_id, d_idx), 0) + b.size > max_c_day:
                return None
            if class_sub_day_count.get((b.class_id, b.subject_key, d_idx), 0) + b.size > b.max_per_day:
                return None
        if not _check_teacher_constraints(b, s_idxs, relax_soft_limits=relax_soft):
            return None
        return _choose_free_room(b, s_idxs)

    def do_place(b_idx: int, start_idx: int, rname: str) -> None:
        b = blocks[b_idx]
        s_idxs = _slot_indices_for(b, start_idx)
        sm0 = slots[start_idx]
        d_idx = sm0.day_idx
        bit = 0
        for si in s_idxs:
            bit |= 1 << si
            class_slot_owner[(b.class_id, si)] = b_idx
            teacher_slot_owner[(b.teacher_id, si)] = b_idx
            if rname:
                room_slot_count[(rname, si)] = room_slot_count.get((rname, si), 0) + 1
                room_slot_owners.setdefault((rname, si), []).append(b_idx)
            teacher_day_slots.setdefault((b.teacher_id, d_idx), []).append((si, b.campus_id))
            teacher_ds_slots.setdefault((b.teacher_id, d_idx, sm0.session), []).append((si, b.campus_id))
        class_mask[b.class_id] |= bit
        teacher_mask[b.teacher_id] |= bit
        class_day_count[(b.class_id, d_idx)] = class_day_count.get((b.class_id, d_idx), 0) + b.size
        class_sub_day_count[(b.class_id, b.subject_key, d_idx)] = class_sub_day_count.get((b.class_id, b.subject_key, d_idx), 0) + b.size
        placed[b_idx] = (start_idx, rname)

    def do_unplace(b_idx: int) -> None:
        cur = placed[b_idx]
        if cur is None:
            return
        start_idx, rname = cur
        b = blocks[b_idx]
        s_idxs = _slot_indices_for(b, start_idx)
        sm0 = slots[start_idx]
        d_idx = sm0.day_idx
        bit = 0
        for si in s_idxs:
            bit |= 1 << si
            class_slot_owner.pop((b.class_id, si), None)
            teacher_slot_owner.pop((b.teacher_id, si), None)
            if rname:
                room_slot_count[(rname, si)] = max(0, room_slot_count.get((rname, si), 1) - 1)
                owners = room_slot_owners.get((rname, si))
                if owners and b_idx in owners:
                    owners.remove(b_idx)
            td_list = teacher_day_slots.get((b.teacher_id, d_idx))
            if td_list:
                try:
                    td_list.remove((si, b.campus_id))
                except ValueError:
                    pass
            tds_list = teacher_ds_slots.get((b.teacher_id, d_idx, sm0.session))
            if tds_list:
                try:
                    tds_list.remove((si, b.campus_id))
                except ValueError:
                    pass
        class_mask[b.class_id] &= ~bit
        teacher_mask[b.teacher_id] &= ~bit
        class_day_count[(b.class_id, d_idx)] -= b.size
        class_sub_day_count[(b.class_id, b.subject_key, d_idx)] -= b.size
        placed[b_idx] = None

    def score_candidate(b_idx: int, start_idx: int) -> float:
        """Chấm điểm ưu tiên slot khi xây nghiệm (nhỏ hơn = đẹp hơn)."""
        b = blocks[b_idx]
        sm = slots[start_idx]
        d_idx = sm.day_idx
        score = 0.0

        # 1. Ưu tiên gói chặt từ tiết đầu buổi cho lớp (và lấp kín mọi lỗ trước tiết cố định cuối buổi)
        ds_list = ds_slots.get((sm.day, sm.session), [])
        if ds_list:
            c_m = class_mask[b.class_id]
            empty_before = sum(1 for si in ds_list if slots[si].pos_in_session < sm.pos_in_session and not (c_m & (1 << si)))
            has_after = any(slots[si].pos_in_session > sm.pos_in_session and (c_m & (1 << si)) for si in ds_list)
            score += empty_before * 65.0
            if has_after:
                # CẤM KỴ LỦNG LỚP: thưởng cực mạnh khi lấp lỗ trống trước tiết cố định/tiết sau
                score -= 420.0
            # Nếu lớp 2 buổi buổi chiều chưa có tiết -> phạt nhẹ mở thêm chiều mới khi chưa cần, nhưng nếu chiều đã có 1 tiết thì thưởng mạnh để không bị chiều 1 tiết!
            if sm.session == "afternoon" and cls_map[b.class_id].study_mode == "both":
                cur_af = sum(1 for si in ds_list if (c_m & (1 << si)))
                if cur_af == 1:
                    score -= 35.0
                elif cur_af == 0:
                    score += 8.0

        # 2. Ưu tiên liền mạch lịch GV (giảm lỗ trống và mồ côi GV)
        t_sess = teacher_ds_slots.get((b.teacher_id, d_idx, sm.session), [])
        if t_sess:
            min_dist = min(abs(slots[osi].pos_in_session - sm.pos_in_session) for osi, _ in t_sess)
            if min_dist == 1:
                score -= 28.0  # kề sát -> cực đẹp
            elif min_dist == 2:
                score += 18.0  # tạo lỗ 1 tiết
            else:
                score += 30.0
        else:
            score += 6.0  # mở buổi mới cho GV

        # 3. Ưu tiên gom phân hiệu cùng ngày cho GV
        if project.school.has_campuses and b.campus_id:
            t_day = teacher_day_slots.get((b.teacher_id, d_idx), [])
            if t_day:
                same_cp = all(ocp == b.campus_id for _, ocp in t_day if ocp)
                score += (-15.0 if same_cp else 40.0)

        # 4. Cân bằng ngày, nguyện vọng cá nhân GV (tránh tiết 1 / tiết cuối / ngày nguyện vọng nghỉ)
        score += class_day_count.get((b.class_id, d_idx), 0) * 3.5
        t_obj = t_map.get(b.teacher_id)
        if t_obj:
            if t_obj.leave_priority == 2 and sm.day in t_obj.preferred_off_days:
                score += 180.0
            if t_obj.avoid_first_morning and sm.session == "morning" and sm.pos_in_session == 0:
                score += 40.0
            if t_obj.avoid_last_period and sm.is_late_period:
                score += 40.0
            if (t_obj.leave_priority == 1 or rules.always_prefer_teacher_day_off) and not teacher_day_slots.get((b.teacher_id, d_idx)):
                # Luôn ưu tiên giữ ít nhất 1 ngày nghỉ trọn vẹn trong tuần cho GV!
                used_days = sum(1 for di in range(len(grid.days)) if teacher_day_slots.get((b.teacher_id, di)))
                if used_days >= max(1, len(grid.days) - 1):
                    score += 140.0 if t_obj.leave_priority == 1 else 95.0
            elif rules.always_prefer_teacher_day_off and teacher_day_slots.get((b.teacher_id, d_idx)):
                score -= 18.0  # gom vào ngày GV đã đi dạy để tăng cơ hội có ngày nghỉ trọn
        if b.is_heavy and sm.is_late_period:
            score += 14.0
        if b.avoid_last_morning and sm.is_last_morning:
            score += 22.0
        if b.avoid_first_afternoon and sm.is_first_afternoon:
            score += 22.0
        if b.session_pref == "prefer_morning" and sm.session != "morning":
            score += 18.0
        elif b.session_pref == "prefer_afternoon" and sm.session != "afternoon":
            score += 18.0
        # Rải đều ngày cùng môn (tránh ngày kế nhau)
        if class_sub_day_count.get((b.class_id, b.subject_key, d_idx - 1), 0) > 0:
            score += 12.0
        if class_sub_day_count.get((b.class_id, b.subject_key, d_idx + 1), 0) > 0:
            score += 12.0

        return score + rng.uniform(0.0, 2.5)

    # ---- Bước 1: Đặt toàn bộ tiết đã Ghim (Pinned) & Nhóm tiết liên kết (LinkedLessonGroup) ----
    pinned_idxs: set[int] = set()
    for b in blocks:
        if b.pinned and block_domains[b.block_idx]:
            s0 = block_domains[b.block_idx][0]
            rm = can_place(b.block_idx, s0, relax_soft=True)
            if rm is not None:
                do_place(b.block_idx, s0, rm)
                pinned_idxs.add(b.block_idx)

    # Đặt trước các Nhóm tiết liên kết (ghép lớp combined hoặc học đồng thời parallel) vào cùng khung giờ
    if rules.linked_groups:
        blocks_by_assign: dict[str, list[int]] = {}
        for b in blocks:
            if placed[b.block_idx] is None:
                blocks_by_assign.setdefault(b.assignment_id, []).append(b.block_idx)
        for lg in rules.linked_groups:
            lists = [blocks_by_assign.get(aid, []) for aid in lg.assignment_ids if blocks_by_assign.get(aid)]
            if len(lists) < 2:
                continue
            pair_count = min(len(x) for x in lists)
            for k in range(pair_count):
                grp_idxs = [x[k] for x in lists]
                common_dom = set(block_domains[grp_idxs[0]])
                for bi in grp_idxs[1:]:
                    common_dom &= set(block_domains[bi])
                # Chọn slot chung hợp lệ cho cả nhóm
                chosen_s = -1
                chosen_rooms: list[str] = []
                for s_cand in sorted(common_dom):
                    ok_grp = True
                    rms: list[str] = []
                    seen_t: set[str] = set()
                    for bi in grp_idxs:
                        bb = blocks[bi]
                        s_tup = _slot_indices_for(bb, s_cand)
                        if s_tup[-1] < 0:
                            ok_grp = False
                            break
                        bit = 0
                        for si in s_tup:
                            bit |= 1 << si
                        if class_mask[bb.class_id] & bit:
                            ok_grp = False
                            break
                        # Nếu là combined (ghép lớp chung GV) thì không tính trùng GV giữa các lớp trong cùng nhóm!
                        if not (lg.link_type == "combined" and bb.teacher_id in seen_t):
                            if teacher_mask[bb.teacher_id] & bit:
                                ok_grp = False
                                break
                        seen_t.add(bb.teacher_id)
                        rname = _choose_free_room(bb, s_tup)
                        if rname is None:
                            ok_grp = False
                            break
                        rms.append(rname)
                    if ok_grp:
                        chosen_s = s_cand
                        chosen_rooms = rms
                        break
                if chosen_s >= 0:
                    seen_t_place: set[str] = set()
                    for bi, rname in zip(grp_idxs, chosen_rooms):
                        bb = blocks[bi]
                        if lg.link_type == "combined" and bb.teacher_id in seen_t_place:
                            # Ghi trực tiếp chỉ chiếm lớp (không đếm trùng GV lần 2)
                            s_tup = _slot_indices_for(bb, chosen_s)
                            sm0 = slots[chosen_s]
                            for si in s_tup:
                                class_mask[bb.class_id] |= 1 << si
                                class_slot_owner[(bb.class_id, si)] = bi
                            class_day_count[(bb.class_id, sm0.day_idx)] = class_day_count.get((bb.class_id, sm0.day_idx), 0) + bb.size
                            placed[bi] = (chosen_s, rname)
                        else:
                            do_place(bi, chosen_s, rname)
                            seen_t_place.add(bb.teacher_id)
                        pinned_idxs.add(bi)

    # ---- Bước 2: Tìm vị trí khả thi bằng MRV + Kempe Ejection Chain (sâu 2 bước) ----
    def find_blocking_owners(b_idx: int, start_idx: int) -> list[int] | None:
        """Trả về danh sách block_idx cản trở tại start_idx (trả None nếu đụng fixed/pinned/unavail)."""
        b = blocks[b_idx]
        s_idxs = _slot_indices_for(b, start_idx)
        if s_idxs[-1] < 0:
            return None
        blockers: set[int] = set()
        for si in s_idxs:
            co = class_slot_owner.get((b.class_id, si))
            if co is not None:
                if co < 0 or co in pinned_idxs:
                    return None
                blockers.add(co)
            to = teacher_slot_owner.get((b.teacher_id, si))
            if to is not None:
                if to < 0 or to in pinned_idxs:
                    return None
                blockers.add(to)
        # Kiểm tra phòng BM nếu không có phòng nào trống
        if _choose_free_room(b, s_idxs) is None:
            # Tìm phòng có ít blocker nhất
            best_rb: list[int] | None = None
            for rname in b.candidate_rooms:
                rb = []
                bad = False
                for si in s_idxs:
                    for own in room_slot_owners.get((rname, si), []):
                        if own < 0 or own in pinned_idxs:
                            bad = True
                            break
                        rb.append(own)
                    if bad:
                        break
                if not bad and (best_rb is None or len(rb) < len(best_rb)):
                    best_rb = rb
            if best_rb is None:
                return None
            blockers.update(best_rb)
        return list(blockers)

    def try_place_with_ejection(b_idx: int, relax_soft: bool = False) -> bool:
        """Thử đặt trực tiếp; nếu kẹt thì đẩy 1-2 block cản đường sang chỗ trống hợp lệ."""
        dom = block_domains[b_idx]
        best_direct: tuple[float, int, str] | None = None
        for s_idx in dom:
            rm = can_place(b_idx, s_idx, relax_soft=relax_soft)
            if rm is not None:
                sc = score_candidate(b_idx, s_idx)
                if best_direct is None or sc < best_direct[0]:
                    best_direct = (sc, s_idx, rm)
        if best_direct is not None:
            do_place(b_idx, best_direct[1], best_direct[2])
            return True

        # Thử Ejection Chain: gỡ 1-2 blocker rồi xếp lại
        cand_slots = dom[:]
        rng.shuffle(cand_slots)
        for s_idx in cand_slots[: min(len(cand_slots), 28)]:
            blockers = find_blocking_owners(b_idx, s_idx)
            if blockers is None or len(blockers) == 0 or len(blockers) > 2:
                continue
            saved = [(bi, placed[bi]) for bi in blockers]
            for bi, _ in saved:
                do_unplace(bi)
            rm = can_place(b_idx, s_idx, relax_soft=relax_soft)
            if rm is not None:
                do_place(b_idx, s_idx, rm)
                all_re = True
                re_placed: list[int] = []
                for bi, _ in saved:
                    re_opt: tuple[float, int, str] | None = None
                    for bs in block_domains[bi]:
                        brm = can_place(bi, bs, relax_soft=relax_soft)
                        if brm is not None:
                            bsc = score_candidate(bi, bs)
                            if re_opt is None or bsc < re_opt[0]:
                                re_opt = (bsc, bs, brm)
                    if re_opt is not None:
                        do_place(bi, re_opt[1], re_opt[2])
                        re_placed.append(bi)
                    else:
                        all_re = False
                        break
                if all_re:
                    return True
                # Hoàn tác
                for bi in re_placed:
                    do_unplace(bi)
                do_unplace(b_idx)
            for bi, prev in saved:
                if prev is not None:
                    do_place(bi, prev[0], prev[1])
        return False

    # Sắp xếp thứ tự giải ưu tiên biến khó nhất trước (block đôi, phòng BM, domain hẹp, GV tải cao)
    teacher_total_load: dict[str, int] = {}
    for b in blocks:
        teacher_total_load[b.teacher_id] = teacher_total_load.get(b.teacher_id, 0) + b.size

    def order_unplaced(indices: list[int]) -> list[int]:
        return sorted(
            indices,
            key=lambda i: (
                -blocks[i].size,
                0 if blocks[i].need_special_room else 1,
                len(block_domains[i]),
                -teacher_total_load.get(blocks[i].teacher_id, 0),
                rng.random(),
            ),
        )

    if progress_cb:
        progress_cb(12, f"Đang xếp khung {total_req} tiết ({len(blocks)} khối học)...")

    unplaced_idxs = [b.block_idx for b in blocks if placed[b.block_idx] is None]
    for idx in order_unplaced(unplaced_idxs):
        if cancel_check and cancel_check():
            break
        try_place_with_ejection(idx, relax_soft=False)

    # ---- Bước 3: LNS (Ruin-and-Recreate) phá mọi kẹt cục bộ cho đến khi đặt đủ 100% ----
    solve_deadline = t0 + max(2.0, float(rules.time_limit_seconds))
    best_snapshot = list(placed)
    best_placed_periods = sum(blocks[i].size for i, p in enumerate(placed) if p is not None)
    iterations = 0

    while best_placed_periods < total_req and time.perf_counter() < solve_deadline:
        if cancel_check and cancel_check():
            break
        iterations += 1
        missing = [i for i in range(len(blocks)) if placed[i] is None]
        if not missing:
            break

        if progress_cb and iterations % 15 == 0:
            pct = 15 + int(45 * min(1.0, (time.perf_counter() - t0) / max(2.0, float(rules.time_limit_seconds))))
            progress_cb(min(60, pct), f"Đang gỡ nút thắt ({best_placed_periods}/{total_req} tiết, vòng {iterations})...")

        # Chọn 1 block đang kẹt -> gỡ vùng lân cận (các block cùng lớp hoặc cùng GV hoặc cùng phòng BM)
        target_b = blocks[rng.choice(missing)]
        neighbors = [
            i for i in range(len(blocks))
            if placed[i] is not None and i not in pinned_idxs
            and (
                blocks[i].class_id == target_b.class_id
                or blocks[i].teacher_id == target_b.teacher_id
                or (target_b.need_special_room and blocks[i].need_special_room)
            )
        ]
        rng.shuffle(neighbors)
        ruin_size = min(len(neighbors), rng.randint(6, 18))
        ruined = neighbors[:ruin_size]

        pre_ruin_snapshot = list(placed)
        for i in ruined:
            do_unplace(i)

        # Thử xếp các block bị thiếu trước, sau đó xếp lại vùng bị gỡ
        relax = iterations > 40 and (iterations % 3 == 0)
        rng.shuffle(missing)
        ordered_retry = missing + order_unplaced(ruined)
        for i in ordered_retry:
            if placed[i] is None:
                try_place_with_ejection(i, relax_soft=relax)

        cur_periods = sum(blocks[i].size for i, p in enumerate(placed) if p is not None)
        if cur_periods >= best_placed_periods:
            best_placed_periods = cur_periods
            best_snapshot = list(placed)
            if best_placed_periods >= total_req:
                break
        else:
            # Khôi phục chính xác trạng thái trước ruin (kể cả các block bị ejection đẩy sang ô khác!)
            if rng.random() < 0.78:
                changed_idxs = [k for k in range(len(blocks)) if placed[k] != pre_ruin_snapshot[k]]
                for k in changed_idxs:
                    if placed[k] is not None:
                        do_unplace(k)
                for k in changed_idxs:
                    prev = pre_ruin_snapshot[k]
                    if prev is not None:
                        do_place(k, prev[0], prev[1])

    # Khôi phục snapshot tốt nhất
    for i in range(len(blocks)):
        if placed[i] is not None:
            do_unplace(i)
    for i, val in enumerate(best_snapshot):
        if val is not None:
            do_place(i, val[0], val[1])

    # ---- Chuyển đổi sang ScheduleResult ----
    scheduled: list[ScheduledLesson] = list(fixed_scheduled)
    unplaced_list: list[UnplacedLesson] = []
    placed_regular_periods = 0

    for b in blocks:
        val = placed[b.block_idx]
        if val is None:
            unplaced_list.append(
                UnplacedLesson(
                    assignment_id=b.assignment_id,
                    class_id=b.class_id,
                    teacher_id=b.teacher_id,
                    subject=b.subject,
                    block_size=b.size,
                    reason="Chưa tìm được ô thỏa mãn đồng thời ràng buộc lớp, giáo viên, phòng và phân hiệu trong giới hạn thời gian.",
                )
            )
            continue
        start_idx, rname = val
        s_idxs = _slot_indices_for(b, start_idx)
        placed_regular_periods += b.size
        for offset, si in enumerate(s_idxs):
            sm = slots[si]
            scheduled.append(
                ScheduledLesson(
                    lesson_uid=new_id("ls"),
                    assignment_id=b.assignment_id,
                    class_id=b.class_id,
                    teacher_id=b.teacher_id,
                    subject=b.subject,
                    day=sm.day,
                    session=sm.session,
                    period=sm.period,
                    room=rname,
                    campus_id=b.campus_id,
                    is_fixed=False,
                    is_pinned=b.pinned is not None,
                    block_id=b.block_id if b.size > 1 else "",
                    block_size=b.size,
                    block_offset=offset,
                )
            )

    status = "complete" if (not unplaced_list and placed_regular_periods == total_req) else ("partial" if placed_regular_periods > 0 else "infeasible")
    result = ScheduleResult(
        status=status,
        lessons=scheduled,
        unplaced=unplaced_list,
        total_required_periods=total_req,
        placed_periods=placed_regular_periods,
        iterations=iterations,
        generated_at=datetime.now().isoformat(timespec="seconds"),
    )

    # ---- Pha 2: Tối ưu độ đẹp TKB ----
    if placed_regular_periods > 0 and not (cancel_check and cancel_check()):
        if progress_cb:
            progress_cb(65, "Đang gói chặt buổi học & tối ưu độ đẹp TKB...")
        result = beautify_schedule(
            project,
            result,
            seconds_budget=float(rules.beautify_seconds),
            seed=seed + 17,
            progress_cb=progress_cb,
            cancel_check=cancel_check,
        )
    else:
        result.audit = audit_schedule(project, result.lessons)

    result.elapsed_ms = int((time.perf_counter() - t0) * 1000)
    if progress_cb:
        progress_cb(100, f"Hoàn tất! Xếp {result.placed_periods}/{result.total_required_periods} tiết · Điểm đẹp {result.audit.score}/100.")
    return result


def solve_portfolio(
    project: TkbProject,
    runs: int | None = None,
    top_k: int = 3,
    progress_cb: Callable[[int, str], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> list[ScheduleResult]:
    """Chạy đa phương án (Multi-Start Portfolio) với nhiều hạt giống và giữ lại Top-K phương án đẹp nhất."""
    from copy import deepcopy

    n_runs = max(1, int(runs if runs is not None else project.rules.portfolio_runs))
    base_seed = project.rules.random_seed if project.rules.random_seed else int(time.time() * 1000) & 0xFFFF
    candidates: list[ScheduleResult] = []

    for r_idx in range(n_runs):
        if cancel_check and cancel_check():
            break
        sub_proj = deepcopy(project)
        sub_proj.rules.random_seed = base_seed + r_idx * 97 + 13
        # Chia đều thời gian beautify hợp lý khi chạy nhiều phương án
        if n_runs > 1:
            sub_proj.rules.beautify_seconds = max(2, min(project.rules.beautify_seconds, 5))

        def _sub_prog(pct: int, msg: str, idx: int = r_idx) -> None:
            if not progress_cb:
                return
            overall = int(((idx + pct / 100.0) / n_runs) * 100)
            best_txt = f" · Tốt nhất: {max(c.audit.score for c in candidates):.1f}/100" if candidates else ""
            progress_cb(min(99, overall), f"[Phương án {idx + 1}/{n_runs}{best_txt}] {msg}")

        res = solve_schedule(sub_proj, progress_cb=_sub_prog, cancel_check=cancel_check)
        candidates.append(res)
        if res.status == "infeasible" and r_idx == 0:
            break

    candidates.sort(
        key=lambda r: (
            1 if r.is_complete else 0,
            -r.audit.hard_violations,
            -(r.audit.class_holes + r.audit.class_start_late),
            r.audit.score,
            -r.audit.teacher_gaps,
            -r.audit.teacher_orphans,
        ),
        reverse=True,
    )
    top = candidates[: max(1, top_k)]
    if progress_cb and top:
        b = top[0]
        progress_cb(100, f"Hoàn tất {len(candidates)} phương án! Đẹp nhất: {b.audit.score}/100 (lỗ GV: {b.audit.teacher_gaps}, mồ côi: {b.audit.teacher_orphans}).")
    return top
