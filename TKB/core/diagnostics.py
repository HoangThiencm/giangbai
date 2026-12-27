"""Bộ tiền kiểm toán khả thi toàn diện trước khi xếp Thời khóa biểu."""

from __future__ import annotations

from dataclasses import dataclass, field

from core.curriculum import room_matches_need
from core.models import ClassInfo, TkbProject, format_slot_vn, slot_key


@dataclass
class DiagnosticIssue:
    severity: str  # error | warn | info
    category: str  # school | class | teacher | room | campus | fixed | double
    message: str
    suggestion: str = ""


@dataclass
class DiagnosticsReport:
    issues: list[DiagnosticIssue] = field(default_factory=list)

    @property
    def errors(self) -> list[DiagnosticIssue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[DiagnosticIssue]:
        return [i for i in self.issues if i.severity == "warn"]

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def class_available_slots(project: TkbProject, cls: ClassInfo) -> list[tuple[str, str, int]]:
    grid = project.school.time_grid
    sessions = ["morning", "afternoon"] if cls.study_mode == "both" else [cls.study_mode]
    fixed_keys = {fx.key for fx in grid.fixed_slots if fx.applies_to_class(cls)}
    blocked_keys = project.class_blocked_set(cls)
    out: list[tuple[str, str, int]] = []
    for d in grid.days:
        for s in sessions:
            for p in grid.active_session_periods(d, s):
                sk = slot_key(d, s, p)
                if sk not in fixed_keys and sk not in blocked_keys:
                    out.append((d, s, p))
    return out


def run_diagnostics(project: TkbProject) -> DiagnosticsReport:
    project.school.sync_campus_flag()
    report = DiagnosticsReport()
    grid = project.school.time_grid
    cls_map = project.class_map()
    t_map = project.teacher_map()

    if not project.classes:
        report.issues.append(DiagnosticIssue("error", "school", "Chưa khai báo lớp học nào.", "Vào Bước 2 để thêm lớp hoặc nạp từ Excel/Word."))
    if not project.teachers:
        report.issues.append(DiagnosticIssue("error", "school", "Chưa khai báo giáo viên nào.", "Vào Bước 2 để thêm GV hoặc nạp từ Excel/Word."))
    if not project.assignments:
        report.issues.append(DiagnosticIssue("error", "school", "Chưa có phân công chuyên môn nào.", "Vào Bước 2 để nạp phân công từ Excel/Word hoặc thêm thủ công."))

    active_all = grid.all_active_slots()
    if not active_all:
        report.issues.append(DiagnosticIssue("error", "school", "Khung giờ toàn trường không còn ô học nào khả dụng.", "Kiểm tra lại ngày học, tiết Sáng/Chiều và ô đang khóa ở Bước 1."))
        return report

    # 1. Kiểm tra tham chiếu hợp lệ & gom tải theo lớp / giáo viên / phòng BM
    class_load: dict[str, int] = {c.id: 0 for c in project.classes}
    teacher_load: dict[str, int] = {t.id: 0 for t in project.teachers}
    teacher_campuses: dict[str, set[str]] = {t.id: set() for t in project.teachers}
    teacher_sessions_needed: dict[str, set[str]] = {t.id: set() for t in project.teachers}
    room_demand_by_campus_need: dict[tuple[str, str], int] = {}

    for a in project.assignments:
        if a.periods <= 0:
            continue
        cls = cls_map.get(a.class_id)
        teacher = t_map.get(a.teacher_id)
        if not cls:
            report.issues.append(DiagnosticIssue("error", "class", f"Phân công môn {a.subject} trỏ tới lớp không tồn tại ({a.class_id})."))
            continue
        if not teacher:
            report.issues.append(DiagnosticIssue("error", "teacher", f"Phân công lớp {cls.name} môn {a.subject} chưa có giáo viên hợp lệ."))
            continue

        class_load[cls.id] += a.periods
        teacher_load[teacher.id] += a.periods
        if project.school.has_campuses and cls.campus_id:
            teacher_campuses[teacher.id].add(cls.campus_id)
            if teacher.allowed_campus_ids and cls.campus_id not in teacher.allowed_campus_ids:
                cp = project.school.campus_by_id(cls.campus_id)
                report.issues.append(
                    DiagnosticIssue(
                        "error",
                        "campus",
                        f"GV {teacher.name} được phân dạy lớp {cls.name} tại {cp.name if cp else cls.campus_id} nhưng phân hiệu này không nằm trong danh sách được phép của GV.",
                        "Cập nhật phân hiệu được phép của GV hoặc chuyển phân công.",
                    )
                )

        if cls.study_mode == "both":
            teacher_sessions_needed[teacher.id].update(["morning", "afternoon"])
        else:
            teacher_sessions_needed[teacher.id].add(cls.study_mode)

        # Kiểm tra xung đột buổi giữa lớp và phân công
        sub_cfg = project.get_subject_config(a.subject)
        eff_pref = a.session_pref or (sub_cfg.session_pref if sub_cfg else "any")
        if cls.study_mode == "morning" and eff_pref == "afternoon_only":
            report.issues.append(
                DiagnosticIssue(
                    "error",
                    "class",
                    f"Lớp {cls.name} chỉ học buổi Sáng nhưng phân công môn {a.subject} yêu cầu 'Chỉ buổi Chiều'.",
                    "Đổi chế độ buổi học của lớp hoặc bỏ yêu cầu chỉ buổi Chiều.",
                )
            )
        elif cls.study_mode == "afternoon" and eff_pref == "morning_only":
            report.issues.append(
                DiagnosticIssue(
                    "error",
                    "class",
                    f"Lớp {cls.name} chỉ học buổi Chiều nhưng phân công môn {a.subject} yêu cầu 'Chỉ buổi Sáng'.",
                    "Đổi chế độ buổi học của lớp hoặc bỏ yêu cầu chỉ buổi Sáng.",
                )
            )

        # Kiểm tra max cùng môn / ngày vs số ngày học của lớp
        max_per_day = a.max_per_day or (sub_cfg.max_per_day if sub_cfg else project.rules.max_same_subject_per_day)
        max_per_day = min(max_per_day, project.rules.max_same_subject_per_day) if a.max_per_day == 0 else a.max_per_day
        dbl = a.double_periods if a.double_periods >= 0 else (sub_cfg.double_periods if sub_cfg else 0)
        if dbl * 2 > a.periods:
            report.issues.append(
                DiagnosticIssue(
                    "error",
                    "double",
                    f"Lớp {cls.name} môn {a.subject}: khai báo {dbl} cặp tiết đôi ({dbl*2} tiết) vượt quá tổng {a.periods} tiết/tuần.",
                    "Giảm số cặp tiết đôi về <= số tiết / 2.",
                )
            )
        if dbl > 0 and max_per_day < 2:
            report.issues.append(
                DiagnosticIssue(
                    "warn",
                    "double",
                    f"Lớp {cls.name} môn {a.subject} có {dbl} cặp tiết đôi nhưng giới hạn tối đa/ngày = 1 (hệ thống sẽ tự nâng lên 2 cho ngày có tiết đôi).",
                )
            )
        class_days = len({d for d, _, _ in class_available_slots(project, cls)})
        eff_max_day = max(max_per_day, 2 if dbl > 0 else 1)
        if class_days > 0 and a.periods > class_days * eff_max_day:
            report.issues.append(
                DiagnosticIssue(
                    "error",
                    "class",
                    f"Lớp {cls.name} môn {a.subject} có {a.periods} tiết nhưng lớp chỉ học {class_days} ngày × tối đa {eff_max_day} tiết/ngày = {class_days * eff_max_day}.",
                    "Tăng giới hạn số tiết cùng môn/ngày hoặc tăng số ngày học.",
                )
            )

        # Nhu cầu phòng bộ môn
        need = a.room_need.strip() or (sub_cfg.room_type.strip() if sub_cfg else "")
        if need:
            req_p = a.room_periods if a.room_periods > 0 else a.periods
            cp_key = cls.campus_id if project.school.has_campuses else ""
            room_demand_by_campus_need[(cp_key, need)] = room_demand_by_campus_need.get((cp_key, need), 0) + req_p

    # 2. Kiểm tra dung lượng từng lớp
    for cls in project.classes:
        avail = class_available_slots(project, cls)
        need = class_load.get(cls.id, 0)
        if need > len(avail):
            report.issues.append(
                DiagnosticIssue(
                    "error",
                    "class",
                    f"Lớp {cls.name} được phân công {need} tiết/tuần nhưng chỉ có {len(avail)} ô khả dụng (sau khi trừ ô khóa & tiết cố định).",
                    "Mở thêm ô trên lưới khung giờ, chuyển sang học 2 buổi hoặc kiểm tra lại phân công thừa.",
                )
            )
        elif need == 0:
            report.issues.append(DiagnosticIssue("warn", "class", f"Lớp {cls.name} hiện chưa có phân công môn học nào (0 tiết)."))

    # 3. Kiểm tra dùng chung phòng lớp (home_room) ở cùng ca
    if project.rules.check_home_room_collision:
        room_ca_groups: dict[tuple[str, str, str], list[ClassInfo]] = {}
        for cls in project.classes:
            if not cls.home_room.strip():
                continue
            cp = cls.campus_id if project.school.has_campuses else ""
            sessions = ["morning", "afternoon"] if cls.study_mode == "both" else [cls.study_mode]
            for s in sessions:
                room_ca_groups.setdefault((cp, cls.home_room.strip().lower(), s), []).append(cls)
        for (cp, hr, sess), clist in room_ca_groups.items():
            if len(clist) > 1:
                total_p = sum(class_load.get(c.id, 0) for c in clist)
                sess_cap = sum(len(grid.active_session_periods(d, sess)) for d in grid.days)
                if total_p > sess_cap:
                    names = ", ".join(c.name for c in clist)
                    report.issues.append(
                        DiagnosticIssue(
                            "error",
                            "room",
                            f"Các lớp [{names}] đang dùng chung phòng '{clist[0].home_room}' ở cùng buổi {'Sáng' if sess=='morning' else 'Chiều'} với tổng {total_p} tiết > {sess_cap} ô khả dụng.",
                            "Cấp phòng học riêng cho từng lớp học cùng buổi hoặc chuyển bớt lớp sang ca khác.",
                        )
                    )

    # 4. Kiểm tra xung đột tiết cố định dùng GVCN (1 GVCN chủ nhiệm 2 lớp cùng tiết SHL!)
    for fx in grid.fixed_slots:
        if not fx.use_homeroom_teacher:
            continue
        gvcn_classes: dict[str, list[str]] = {}
        for cls in project.classes:
            if fx.applies_to_class(cls) and cls.homeroom_teacher_id:
                gvcn_classes.setdefault(cls.homeroom_teacher_id, []).append(cls.name)
        for tid, cnames in gvcn_classes.items():
            if len(cnames) > 1:
                t = t_map.get(tid)
                report.issues.append(
                    DiagnosticIssue(
                        "error",
                        "fixed",
                        f"GV {t.name if t else tid} làm chủ nhiệm {len(cnames)} lớp ({', '.join(cnames)}) cùng có tiết cố định '{fx.label}' lúc {format_slot_vn(fx.day, fx.session, fx.period)}.",
                        "Mỗi lớp cần 1 GVCN riêng hoặc tắt 'Chiếm lịch GVCN' cho tiết cố định này.",
                    )
                )

    # 5. Kiểm tra dung lượng & lịch bận từng giáo viên
    fixed_busy_by_teacher: dict[str, set[str]] = {t.id: set() for t in project.teachers}
    for fx in grid.fixed_slots:
        if not fx.use_homeroom_teacher:
            continue
        for cls in project.classes:
            if fx.applies_to_class(cls) and cls.homeroom_teacher_id in fixed_busy_by_teacher:
                fixed_busy_by_teacher[cls.homeroom_teacher_id].add(fx.key)

    for teacher in project.teachers:
        load = teacher_load.get(teacher.id, 0)
        if load == 0:
            continue
        if load > teacher.max_periods_week:
            report.issues.append(
                DiagnosticIssue(
                    "warn",
                    "teacher",
                    f"GV {teacher.name} được phân công {load} tiết/tuần, vượt định mức khai báo ({teacher.max_periods_week} tiết/tuần).",
                    "Tăng định mức hoặc điều chuyển bớt phân công sang GV khác.",
                )
            )
        unavail = project.teacher_unavailable_set(teacher) | fixed_busy_by_teacher.get(teacher.id, set())
        sess_needed = teacher_sessions_needed.get(teacher.id) or {"morning", "afternoon"}
        avail_slots = [
            (d, s, p)
            for (d, s, p) in active_all
            if s in sess_needed and slot_key(d, s, p) not in unavail
        ]
        if load > len(avail_slots):
            report.issues.append(
                DiagnosticIssue(
                    "error",
                    "teacher",
                    f"GV {teacher.name} cần dạy {load} tiết nhưng chỉ còn {len(avail_slots)} ô rảnh hợp lệ (sau khi trừ tiết nghỉ, họp tổ & tiết cố định GVCN).",
                    "Giảm bớt tiết nghỉ/bận của GV hoặc san bớt phân công.",
                )
            )
        # Kiểm tra điều kiện cần phân hiệu: nếu cấm dạy 2 phân hiệu trong cùng 1 buổi
        if (
            project.school.has_campuses
            and len(teacher_campuses.get(teacher.id, set())) > 1
            and project.school.campus_travel.policy == "forbid_same_session"
        ):
            # Mỗi phân hiệu cần tối thiểu ceil(load_cp / max_per_session) buổi riêng
            cp_loads: dict[str, int] = {}
            for a in project.assignments:
                if a.teacher_id == teacher.id and a.periods > 0:
                    c = cls_map.get(a.class_id)
                    if c:
                        cp_loads[c.campus_id] = cp_loads.get(c.campus_id, 0) + a.periods
            avail_sessions = {(d, s) for (d, s, _) in avail_slots}
            max_ps = teacher.max_periods_session or project.rules.max_teacher_periods_per_session
            min_sessions_needed = sum((lp + max_ps - 1) // max_ps for lp in cp_loads.values())
            if min_sessions_needed > len(avail_sessions):
                report.issues.append(
                    DiagnosticIssue(
                        "error",
                        "campus",
                        f"GV {teacher.name} dạy {len(cp_loads)} phân hiệu, cần tối thiểu {min_sessions_needed} buổi riêng biệt (do cấm đổi phân hiệu trong buổi) nhưng chỉ có {len(avail_sessions)} buổi rảnh.",
                        "Cho phép đổi phân hiệu có tiết đệm (K=1) hoặc san bớt lớp ở phân hiệu phụ.",
                    )
                )

    # 6. Kiểm tra nút cổ chai Phòng bộ môn tại từng phân hiệu
    total_active_slot_count = len(active_all)
    for (cp_key, need), demand in room_demand_by_campus_need.items():
        matching_rooms = [
            r for r in project.rooms
            if room_matches_need(r.subjects, r.name, need)
            and (not project.school.has_campuses or not cp_key or r.is_shared_campus or r.campus_id == cp_key)
        ]
        if not matching_rooms:
            cp_label = ""
            if cp_key:
                cp = project.school.campus_by_id(cp_key)
                cp_label = f" tại {cp.name}" if cp else ""
            report.issues.append(
                DiagnosticIssue(
                    "warn",
                    "room",
                    f"Có {demand} tiết yêu cầu phòng '{need}'{cp_label} nhưng chưa khai báo phòng bộ môn tương ứng (hệ thống sẽ tạm dùng phòng lớp).",
                    "Thêm phòng bộ môn ở Bước 2 nếu muốn kiểm soát tránh trùng phòng.",
                )
            )
            continue
        cap_total = sum(r.capacity * total_active_slot_count for r in matching_rooms)
        if demand > cap_total:
            cp_label = ""
            if cp_key:
                cp = project.school.campus_by_id(cp_key)
                cp_label = f" tại {cp.name}" if cp else ""
            report.issues.append(
                DiagnosticIssue(
                    "error",
                    "room",
                    f"Nhu cầu phòng '{need}'{cp_label} là {demand} tiết/tuần vượt tổng sức chứa {cap_total} lượt ({len(matching_rooms)} phòng).",
                    "Thêm phòng bộ môn, tăng sức chứa (VD sân thể dục = 2-3 lớp) hoặc chỉ đánh dấu phòng BM cho tiết thực hành.",
                )
            )

    # 7. Kiểm tra Nhóm tiết liên kết (Ghép lớp / Đồng giảng) & Nguyện vọng nghỉ GV
    assign_by_id = {a.id: a for a in project.assignments}
    for lg in project.rules.linked_groups:
        valid_as = [assign_by_id[aid] for aid in lg.assignment_ids if aid in assign_by_id]
        if len(valid_as) < 2:
            continue
        periods_set = {a.periods for a in valid_as}
        if len(periods_set) > 1:
            report.issues.append(
                DiagnosticIssue(
                    "warn",
                    "school",
                    f"Nhóm liên kết '{lg.name}' gồm các phân công khác số tiết ({sorted(periods_set)}), hệ thống sẽ ghép đồng thời theo số tiết nhỏ nhất.",
                )
            )
        if lg.link_type == "combined":
            teachers_set = {a.teacher_id for a in valid_as}
            if len(teachers_set) > 1:
                report.issues.append(
                    DiagnosticIssue(
                        "warn",
                        "school",
                        f"Nhóm ghép lớp '{lg.name}' đang có {len(teachers_set)} GV khác nhau — nếu là đồng giảng hãy đổi loại sang 'Đồng thời (parallel)'.",
                    )
                )

    for teacher in project.teachers:
        load = teacher_load.get(teacher.id, 0)
        if load > 0 and teacher.leave_priority in (1, 2):
            max_pd = teacher.max_periods_day or project.rules.max_teacher_periods_per_day
            target_d = teacher.target_days_week or max(1, len(grid.days) - 1)
            if load > target_d * max_pd:
                report.issues.append(
                    DiagnosticIssue(
                        "warn",
                        "teacher",
                        f"GV {teacher.name} đăng ký nguyện vọng nghỉ (mục tiêu <= {target_d} ngày) nhưng tổng {load} tiết vượt sức chứa {target_d}×{max_pd} tiết.",
                        "Giảm tải hoặc tăng số tiết tối đa/ngày cho GV này để đạt nguyện vọng nghỉ.",
                    )
                )

    if report.ok and not report.warnings:
        report.issues.append(
            DiagnosticIssue(
                "info",
                "school",
                f"Tiền kiểm đạt chuẩn: {len(project.classes)} lớp, {len(project.teachers)} GV, {project.total_assigned_periods()} tiết phân công — sẵn sàng xếp tự động!",
            )
        )
    return report
