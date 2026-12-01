const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const html = fs.readFileSync(path.join(__dirname, '../phancongtochuyenmon.html'), 'utf8');

function declaration(name) {
    const start = html.lastIndexOf(`function ${name}(`);
    assert(start >= 0, `Missing ${name}`);
    const next = html.indexOf('\n        function ', start + 1);
    return html.slice(start, next < 0 ? html.length : next);
}

// 1. Test Nghỉ ngày A & Dạy bù ngày B (baoGiangRows + getTeacherMakeupSwapForDate)
{
    const teacherA = {
        id: 't1',
        name: 'Thầy A',
        timetable: {
            morning: {
                '2': { '1': 'Toán - 8A1', '2': 'Toán - 8A2' }, // Thứ 2
                '7': {} // Thứ 7 trống
            },
            afternoon: {}
        }
    };
    const fnNames = [
        'baoGiangDate', 'baoGiangIso', 'baoGiangDayKey', 'baoGiangSubjectKey',
        'baoGiangMatchesCurrentUser', 'baoGiangMatchesException', 'baoGiangRows',
        'isTeacherDayOff', 'getTeacherMakeupSwapForDate'
    ];
    const context = vm.createContext({
        state: {
            teachers: [teacherA],
            bao_giang: {
                start_date: '2026-09-07',
                exceptions: [
                    {
                        id: 'hl_swap_1',
                        date: '2026-09-07',       // Thứ 2 nghỉ
                        start_date: '2026-09-07',
                        end_date: '2026-09-07',
                        makeup_date: '2026-09-12', // Thứ 7 dạy bù
                        makeup_session: '',
                        type: 'off',
                        scope: 'all',
                        session: 'all_day',
                        reason: 'Nghỉ lễ - dạy bù Thứ 7'
                    }
                ]
            }
        },
        systemData: { current_user: {} },
        effectiveSchoolStartDate: () => new Date('2026-09-07T00:00:00'),
        getTeacherTimetableForDate: teacher => teacher.timetable,
        parseTimetableCell: value => typeof value === 'string' ? { subject: value.split(' - ')[0], class_name: value.split(' - ')[1] } : value,
        foldText: s => String(s || '').trim().toLowerCase(),
        Date, String, Object, Array, Set, Map, Number, Boolean
    });
    vm.runInContext(fnNames.map(declaration).join('\n'), context);

    const rows = JSON.parse(JSON.stringify(vm.runInContext("baoGiangRows('2026-09-13')", context)));
    const monRows = rows.filter(r => r.date === '2026-09-07');
    const satRows = rows.filter(r => r.date === '2026-09-12');
    assert.equal(monRows.length, 0, 'Ngày nghỉ A (Thứ 2) không có tiết dạy');
    assert.equal(satRows.length, 2, 'Ngày dạy bù B (Thứ 7) nhận đủ 2 tiết dời từ Thứ 2');
    assert.deepEqual(satRows.map(r => `${r.session}:${r.period}:${r.class_name}:${r.makeup_from_date}`), [
        'morning:1:8A1:2026-09-07',
        'morning:2:8A2:2026-09-07'
    ], 'Tiết dạy bù giữ đúng tiết, lớp và ghi nhận ngày nghỉ gốc');

    const offInfo = vm.runInContext("isTeacherDayOff(state.teachers[0], '2026-09-07', 'morning')", context);
    assert.equal(offInfo.makeup_date, '2026-09-12', 'isTeacherDayOff nhận diện ngày nghỉ A có ngày bù B');
    const swapInfo = vm.runInContext("getTeacherMakeupSwapForDate(state.teachers[0], '2026-09-12', 'morning')", context);
    assert.equal(swapInfo.start_date, '2026-09-07', 'getTeacherMakeupSwapForDate nhận diện ngày dạy bù B');
}

// 2. Test Ghép nhiều GV dạy thay: GV A đi công tác (4 tiết 1,2,3,4); GV C trống 1,3; GV D trống 2,4
{
    const teachers = [
        { id: 'A', name: 'GV A', role: 'GV', timetable: { morning: { '2': { '1': 'Toán - 9A1', '2': 'Toán - 9A1', '3': 'Toán - 9A2', '4': 'Toán - 9A2' } }, afternoon: {} } },
        { id: 'C', name: 'GV C', role: 'GV', timetable: { morning: { '2': { '2': 'Toán - 8A1', '4': 'Toán - 8A2' } }, afternoon: {} } },
        { id: 'D', name: 'GV D', role: 'GV', timetable: { morning: { '2': { '1': 'Toán - 7A1', '3': 'Toán - 7A2' } }, afternoon: {} } }
    ];
    const fnNames = ['weekdayNumberFromDate', 'getTimetableDaySlots', 'computeDayThayTeacherAvailability', 'computeDayThaySplitCombinations'];
    const context = vm.createContext({
        state: { teachers },
        parseTimetableCell: value => typeof value === 'string' ? { subject: value.split(' - ')[0], class_name: value.split(' - ')[1] } : value,
        Date, String, Object, Array, Set, Map, Number, Math, Boolean, parseInt
    });
    vm.runInContext(fnNames.map(declaration).join('\n'), context);

    const availability = vm.runInContext("computeDayThayTeacherAvailability('2026-09-14', 'morning', 'A', [1, 2, 3, 4])", context);
    assert.equal(availability.freeSessionTeachers.length, 0, 'Không có GV trống cả buổi');
    assert.equal(availability.freeSlotTeachers.length, 0, 'Không có GV đơn lẻ trống cả 4 tiết');
    assert.equal(availability.partialFreeTeachers.length, 2, 'Phát hiện 2 GV trống từng phần (C và D)');

    const plans = JSON.parse(JSON.stringify(vm.runInContext("computeDayThaySplitCombinations(computeDayThayTeacherAvailability('2026-09-14', 'morning', 'A', [1, 2, 3, 4]), [1, 2, 3, 4])", context)));
    assert.equal(plans.length, 1, 'Tìm ra đúng 1 phương án ghép 2 GV C + D');
    assert.equal(plans[0].teacherCount, 2, 'Phương án ghép gồm 2 giáo viên');
    const byId = Object.fromEntries(plans[0].assignments.map(a => [a.teacher.id, a.periods]));
    assert.deepEqual(byId.C, [1, 3], 'GV C dạy thay tiết 1, 3');
    assert.deepEqual(byId.D, [2, 4], 'GV D dạy thay tiết 2, 4');
}

// 3. Test saveDayThayRecord tự động tách thành 2 bản ghi khi gán GV C (tiết 1,3) và GV D (tiết 2,4)
{
    const fields = {
        'new-sub-type': { value: 'replacement' },
        'new-sub-date': { value: '2026-09-14' },
        'new-sub-session': { value: 'morning' },
        'new-sub-teacher': { value: 'C' },
        'new-sub-for-teacher': { value: 'A' },
        'new-sub-reason': { value: 'Công tác' }
    };
    const teachers = [
        { id: 'A', name: 'GV A', timetable: { morning: { '2': { '1': 'Toán - 9A1', '2': 'Toán - 9A1', '3': 'Toán - 9A2', '4': 'Toán - 9A2' } }, afternoon: {} } },
        { id: 'C', name: 'GV C', timetable: { morning: { '2': { '2': 'Toán - 8A1', '4': 'Toán - 8A2' } }, afternoon: {} } },
        { id: 'D', name: 'GV D', timetable: { morning: { '2': { '1': 'Toán - 7A1', '3': 'Toán - 7A2' } }, afternoon: {} } }
    ];
    let lastToast = '';
    const fnNames = ['weekdayNumberFromDate', 'getTimetableDaySlots', 'monthFromDate', 'saveDayThayRecord'];
    const context = vm.createContext({
        state: { teachers, attendance: { substitutes: {} } },
        editingSubId: null,
        document: { getElementById: id => fields[id] || null },
        parseTimetableCell: value => typeof value === 'string' ? { subject: value.split(' - ')[0], class_name: value.split(' - ')[1] } : value,
        collectPeriodSlots: () => [
            { period_num: 1, class_name: '9A1', subject: 'Toán', note: '', teacher_id: 'C' },
            { period_num: 2, class_name: '9A1', subject: 'Toán', note: '', teacher_id: 'D' },
            { period_num: 3, class_name: '9A2', subject: 'Toán', note: '', teacher_id: 'C' },
            { period_num: 4, class_name: '9A2', subject: 'Toán', note: '', teacher_id: 'D' }
        ],
        getSelectedMonth: () => '9',
        getMonthKey: m => `m_${m}`,
        changeAttendanceMonth() {},
        saveToLocal() {},
        autoSyncSubstitutePeriods() {},
        resetDayThayForm() {},
        renderDayThayJournal() {},
        showToast: msg => { lastToast = msg; },
        alert: msg => { throw new Error(`Unexpected alert: ${msg}`); },
        Date, String, Object, Array, Set, Map, Number, Boolean, parseInt
    });
    vm.runInContext(fnNames.map(declaration).join('\n'), context);
    vm.runInContext('saveDayThayRecord()', context);

    const saved = JSON.parse(JSON.stringify(context.state.attendance.substitutes.m_9));
    assert.equal(saved.length, 2, 'Tự động tách thành 2 bản ghi dạy thay riêng cho GV C và GV D');
    const recC = saved.find(r => r.teacher_id === 'C');
    const recD = saved.find(r => r.teacher_id === 'D');
    assert.deepEqual(recC.periods_detail.map(p => p.period_num), [1, 3], 'Bản ghi của GV C gồm tiết 1, 3');
    assert.deepEqual(recD.periods_detail.map(p => p.period_num), [2, 4], 'Bản ghi của GV D gồm tiết 2, 4');
    assert.equal(recC.period_count, 2);
    assert.equal(recD.period_count, 2);
    assert.match(lastToast, /2 giáo viên/, 'Toast xác nhận đã lưu cho 2 giáo viên');
}

console.log('PASS: holiday swap (A -> B) and multi-teacher split substitute suggestions work end-to-end.');
