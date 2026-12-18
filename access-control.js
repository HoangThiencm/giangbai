function getQueryParamInsensitive(params, name) {
    const wanted = String(name).toLowerCase();
    for (const [key, value] of params.entries()) {
        if (String(key).toLowerCase() === wanted) return String(value || '').trim();
    }
    return '';
}

async function accessControlMain() {
    const pageKeys = {
        'lotrinh.html': 'lotrinh',
        'lotrinhtoan4.html': 'lotrinhtoan4',
        'lotrinhtoan5.html': 'lotrinhtoan5',
        'lotrinhtoan6.html': 'lotrinhtoan6',
        'lotrinhtoan7.html': 'lotrinhtoan7',
        'lotrinhtoan8.html': 'lotrinhtoan8',
        'lotrinhtoan9.html': 'lotrinhtoan9',
        'thongketientrinh.html': 'thongketientrinh',
        'quanlyvanban.html': 'quanlyvanban',
        'quanlyvanban-hanhchinh.html': 'quanlyvanban',
        'quanlyvanban-chuyenmon.html': 'quanlyvanban',
        'quanlyvanban-dang.html': 'quanlyvanban',
        'theodoi-ai.html': 'theodoiai',
        'gslides.html': 'gslides',
        'vehinh.html': 'vehinh',
        'smartquiz.html': 'smartquiz',
        'matrande.html': 'matrande',
        'tronde.html': 'tronde',
        'thitructuyen.html': 'thitructuyen',
        'kttx.html': 'kttx',
        'sodiem.html': 'sodiem',
        'nopbai-quanly.html': 'nopbai',
        'padlet_ht.html': 'padlet',
        'vietbaocao.html': 'vietbaocao',
        'rutgon.html': 'rutgon',
        'thanhtich.html': 'thanhtich',
        'soankhbd.html': 'soankhbd',
        'thoikhoabieu.html': 'thoikhoabieu',
        'phancongtochuyenmon.html': 'phancongtochuyenmon',
        'nhomgemini.html': 'nhomgemini',
        'xaydungphuluc.html': 'xaydungphuluc', 'duyetgiaoan.html': 'duyetgiaoan', 'duyetde.html': 'duyetde', 'nghiencuubaihoc.html': 'nghiencuubaihoc',
        'canvas_xaydungphuluc.html': 'xaydungphuluc',
        'giaoantichhop.html': 'soankhbd',
        'trochoi.html': 'smartquiz',
        'taobaitap.html': 'taobaitap',
        'matrande copy.html': 'matrande',
        'game-elimination.html': 'smartquiz',
        'game-escape.html': 'smartquiz',
        'game-matching.html': 'smartquiz',
        'game-speedscore.html': 'smartquiz',
        'game-teambattle.html': 'smartquiz',
        'game-tower.html': 'smartquiz',
        'game-treasure.html': 'smartquiz',
        'game-unlock.html': 'smartquiz',
        'game-picture.html': 'smartquiz',
        'game-wheel.html': 'smartquiz',
        'game-millionaire.html': 'smartquiz',
        'game-crossword.html': 'smartquiz',
        'game-racing.html': 'smartquiz',
        'game-bell.html': 'smartquiz',
        'sualoichinhta.html': 'sualoichinhta',
        'wordtotex.html': 'wordtotex'
    };
    const pageUrls = {
        lotrinh: 'lotrinhtoan6.html',
        lotrinhtoan4: 'lotrinhtoan4.html',
        lotrinhtoan5: 'lotrinhtoan5.html',
        lotrinhtoan6: 'lotrinhtoan6.html',
        lotrinhtoan7: 'lotrinhtoan7.html',
        lotrinhtoan8: 'lotrinhtoan8.html',
        lotrinhtoan9: 'lotrinhtoan9.html',
        thongketientrinh: 'thongketientrinh.html',
        quanlyvanban: 'quanlyvanban.html',
        theodoiai: 'theodoi-ai.html',
        gslides: 'gslides.html',
        vehinh: 'vehinh.html',
        smartquiz: 'smartquiz.html',
        matrande: 'matrande.html',
        tronde: 'tronde.html',
        thitructuyen: 'thitructuyen.html',
        kttx: 'kttx.html',
        sodiem: 'sodiem.html',
        nopbai: 'nopbai-quanly.html',
        padlet: 'padlet_ht.html',
        vietbaocao: 'vietbaocao.html',
        taobaitap: 'taobaitap.html',
        rutgon: 'rutgon.html',
        thanhtich: 'thanhtich.html',
        soankhbd: 'soankhbd.html',
        thoikhoabieu: 'thoikhoabieu.html',
        phancongtochuyenmon: 'phancongtochuyenmon.html',
        nhomgemini: 'nhomgemini.html',
        xaydungphuluc: 'xaydungphuluc.html', duyetgiaoan: 'duyetgiaoan.html', duyetde: 'duyetde.html', nghiencuubaihoc: 'nghiencuubaihoc.html', taovideo: 'taovideo/index.html', sualoichinhta: 'sualoichinhta.html', wordtotex: 'wordtotex.html'
    };
    const lotrinhPageKeys = new Set(['lotrinh', 'lotrinhtoan4', 'lotrinhtoan5', 'lotrinhtoan6', 'lotrinhtoan7', 'lotrinhtoan8', 'lotrinhtoan9']);
    const lotrinhRouteOrder = ['lotrinhtoan4', 'lotrinhtoan5', 'lotrinhtoan6', 'lotrinhtoan7', 'lotrinhtoan8', 'lotrinhtoan9'];

    const rawFileName = (window.location.pathname.split('/').pop() || 'index.html').toLowerCase();
    const fileName = rawFileName.includes('.') ? rawFileName : (rawFileName ? rawFileName + '.html' : 'index.html');
    const pageKey = window.location.pathname.toLowerCase().endsWith('/taovideo/index.html')
        ? 'taovideo'
        : pageKeys[fileName];
    const params = new URLSearchParams(window.location.search);
    const isOpenExamLink = pageKey === 'thitructuyen'
        && ((params.get('mode') === 'student' && !!getQueryParamInsensitive(params, 'examId'))
            || params.get('from') === 'taobaitap');
    const isOpenPadletLink = pageKey === 'padlet' && !!getQueryParamInsensitive(params, 'board');
    const token = localStorage.getItem('authToken');
    const isPublicVanbanPage = [
        'quanlyvanban.html',
        'quanlyvanban-hanhchinh.html',
        'quanlyvanban-chuyenmon.html',
        'quanlyvanban-dang.html'
    ].includes(fileName);

    if (isPublicVanbanPage) {
        const role = localStorage.getItem('userRole');
        if (role === 'student') {
            alert('Chức năng này chỉ dành cho giáo viên.');
            window.location.href = 'index.html';
            return;
        }
        if (role === 'teacher') {
            let allowedPages = [];
            try {
                const parsed = JSON.parse(localStorage.getItem('allowedPages') || '[]');
                allowedPages = Array.isArray(parsed) ? parsed : [];
            } catch (error) {
                allowedPages = [];
            }
            if (!allowedPages.includes('quanlyvanban')) {
                alert('Tài khoản của bạn chưa được cấp quyền Quản lý văn bản');
                window.location.href = 'index.html';
                return;
            }
        }
        return;
    }

    if (isOpenExamLink || isOpenPadletLink) {
        return;
    }

    if (!token) {
        window.location.href = 'login.html';
        return;
    }

    function clearLocalAuth() {
        localStorage.removeItem('authToken');
        localStorage.removeItem('userEmail');
        localStorage.removeItem('userName');
        localStorage.removeItem('userRole');
        localStorage.removeItem('allowedPages');
        localStorage.removeItem('userClassName');
    }

    function redirectToLogin() {
        clearLocalAuth();
        window.location.replace('login.html');
    }

    function getAllowedPages() {
        try {
            return JSON.parse(localStorage.getItem('allowedPages') || '[]');
        } catch {
            return [];
        }
    }

    function canOpenPage(pageKeyValue, allowedPages) {
        return allowedPages.includes(pageKeyValue)
            || (pageKeyValue === 'lotrinhtoan6' && allowedPages.includes('lotrinh'));
    }

    function hasLotrinhScope(allowedPages) {
        return allowedPages.some(page => lotrinhPageKeys.has(page));
    }

    function firstAllowedLotrinhUrl(allowedPages) {
        for (const page of lotrinhRouteOrder) {
            if (canOpenPage(page, allowedPages) && pageUrls[page]) {
                return pageUrls[page];
            }
        }
        return null;
    }

    function firstAllowedPageUrl(allowedPages) {
        return firstAllowedLotrinhUrl(allowedPages)
            || allowedPages.map(page => pageUrls[page]).find(Boolean)
            || null;
    }

    async function refreshSessionPages() {
        try {
            const res = await fetch('api/me.php', { cache: 'no-store', credentials: 'include' });
            if (res.status === 401) {
                redirectToLogin();
                return [];
            }
            if (!res.ok) return getAllowedPages();
            const data = await res.json();
            const user = data.user || {};
            const pages = Array.isArray(user.allowed_pages) ? user.allowed_pages : getAllowedPages();
            localStorage.setItem('allowedPages', JSON.stringify(pages));
            if (user.role) localStorage.setItem('userRole', user.role);
            if (user.full_name) localStorage.setItem('userName', user.full_name);
            if (user.username) localStorage.setItem('userEmail', user.username);
            if (user.class_name !== undefined) localStorage.setItem('userClassName', user.class_name || '');
            if (Array.isArray(user.gemini_keys) && user.gemini_keys.length > 0) {
                localStorage.setItem('khbd_user_gemini_keys_' + (user.username || user.email || 'default'), JSON.stringify(user.gemini_keys));
                localStorage.setItem('global_gemini_keys', JSON.stringify(user.gemini_keys));
            }
            if (Array.isArray(user.mistral_keys) && user.mistral_keys.length > 0) {
                localStorage.setItem('khbd_user_mistral_keys_' + (user.username || user.email || 'default'), JSON.stringify(user.mistral_keys));
                localStorage.setItem('global_mistral_keys', JSON.stringify(user.mistral_keys));
            }
            return pages;
        } catch {
            return getAllowedPages();
        }
    }

    if (!pageKey) {
        return;
    }

    function mergedFeaturesForUser(cfg) {
        const globalFeatures = cfg.features || {};
        const account = localStorage.getItem('userEmail') || '';
        const userFeatures = account && cfg.user_features?.[account] ? cfg.user_features[account] : {};
        return { ...globalFeatures, ...userFeatures };
    }

    async function refreshTeacherTabFlags() {
        try {
            const cacheKey = 'global_config_cache_v1';
            const cached = sessionStorage.getItem(cacheKey);
            if (cached) {
                const parsed = JSON.parse(cached);
                if (parsed?.expiresAt > Date.now() && parsed?.cfg) {
                    const features = mergedFeaturesForUser(parsed.cfg);
                    localStorage.setItem('teacher_design_enabled', features.teacher_design !== false ? '1' : '0');
                    localStorage.setItem('teacher_progress_stats_enabled', features.teacher_progress_stats !== false ? '1' : '0');
                    localStorage.setItem('teacher_ai_stats_enabled', features.teacher_ai_stats !== false ? '1' : '0');
                    return;
                }
            }
            const res = await fetch('api/site_features.php', { cache: 'no-store', credentials: 'same-origin' });
            if (!res.ok) return;
            const cfg = await res.json();
            sessionStorage.setItem(cacheKey, JSON.stringify({ cfg, expiresAt: Date.now() + 120000 }));
            const features = mergedFeaturesForUser(cfg);
            localStorage.setItem('teacher_design_enabled', features.teacher_design !== false ? '1' : '0');
            localStorage.setItem('teacher_progress_stats_enabled', features.teacher_progress_stats !== false ? '1' : '0');
            localStorage.setItem('teacher_ai_stats_enabled', features.teacher_ai_stats !== false ? '1' : '0');
        } catch {}
    }

    const [allowedPages] = await Promise.all([
        refreshSessionPages(),
        refreshTeacherTabFlags()
    ]);
    const role = localStorage.getItem('userRole');

    function teacherTabEnabled(flagKey) {
        return localStorage.getItem(flagKey) !== '0';
    }

    if (role === 'student') {
        const teacherOnlyPageKeys = new Set([
            'thongketientrinh', 'theodoiai', 'rutgon', 'thoikhoabieu', 'quanlyvanban', 'sodiem', 'phancongtochuyenmon',
            'soankhbd', 'xaydungphuluc', 'duyetgiaoan', 'duyetde', 'nghiencuubaihoc', 'matrande', 'tronde', 'kttx',
            'vietbaocao', 'thanhtich', 'taovideo'
        ]);
        if (isOpenPadletLink) return;

        if (teacherOnlyPageKeys.has(pageKey)) {
            alert('Chức năng này chỉ dành cho giáo viên.');
            window.location.href = 'index.html';
            return;
        }

        if (!canOpenPage(pageKey, allowedPages)) {
            if (lotrinhPageKeys.has(pageKey)) {
                const lotrinhFallback = firstAllowedLotrinhUrl(allowedPages);
                if (lotrinhFallback && lotrinhFallback !== fileName) {
                    window.location.replace(lotrinhFallback);
                    return;
                }
            }

            alert('Tài khoản của em chưa được phân quyền mở trang này. Vui lòng liên hệ Thầy/Cô để được cấp quyền.');
            window.location.href = 'index.html';
            return;
        }
        return;
    }

    if (role === 'teacher' && pageKey === 'thongketientrinh') {
        if (!teacherTabEnabled('teacher_progress_stats_enabled')) {
            alert('Admin đã tắt tab Thống kê tiến trình cho giáo viên.');
            window.location.href = 'index.html';
            return;
        }
        if (!canOpenPage('thongketientrinh', allowedPages)) {
            alert('Tài khoản chưa được admin cấp quyền Thống kê tiến trình.');
            window.location.href = 'index.html';
        }
        return;
    }

    if (role === 'teacher' && pageKey === 'theodoiai') {
        if (!teacherTabEnabled('teacher_ai_stats_enabled')) {
            alert('Admin đã tắt tab Theo dõi AI cho giáo viên.');
            window.location.href = 'index.html';
            return;
        }
        if (!canOpenPage('theodoiai', allowedPages)) {
            alert('Tài khoản chưa được admin cấp quyền xem Theo dõi AI.');
            window.location.href = 'index.html';
        }
        return;
    }

    if (role === 'teacher' && pageKey === 'rutgon') {
        if (!canOpenPage('rutgon', allowedPages)) {
            alert('Tài khoản chưa được admin cấp quyền Link rút gọn & QR.');
            window.location.href = 'index.html';
        }
        return;
    }

    if (role === 'teacher' && pageKey === 'phancongtochuyenmon') {
        if (!canOpenPage('phancongtochuyenmon', allowedPages)) {
            alert('Tài khoản chưa được admin cấp quyền Quản lý tổ chuyên môn.');
            window.location.href = 'index.html';
        }
        return;
    }

    const teacherWorkspaceTools = [
        'gslides', 'vehinh', 'smartquiz', 'matrande', 'tronde',
        'thitructuyen', 'kttx', 'sodiem', 'nopbai', 'padlet', 'vietbaocao',
        'thoikhoabieu', 'phancongtochuyenmon', 'rutgon', 'thanhtich',
        'soankhbd', 'taovideo', 'xaydungphuluc', 'duyetgiaoan', 'duyetde', 'nghiencuubaihoc'
    ];
    if (role === 'teacher' && teacherWorkspaceTools.includes(pageKey)) {
        if (!canOpenPage(pageKey, allowedPages)) {
            alert('Tài khoản chưa được admin cấp quyền mở công cụ này.');
            window.location.href = 'index.html';
        }
        return;
    }

    function showAccessDenied(message) {
        const root = document.body || document.documentElement;
        root.innerHTML = ''
            + '<div style="min-height:100vh;display:flex;align-items:center;justify-content:center;font-family:system-ui,sans-serif;background:#f8fafc;padding:24px;">'
            + '<div style="max-width:480px;background:#fff;border:1px solid #e2e8f0;border-radius:16px;padding:28px;text-align:center;box-shadow:0 10px 30px rgba(15,23,42,.08);">'
            + '<h1 style="font-size:20px;margin:0 0 12px;color:#0f172a;">Không đủ quyền</h1>'
            + '<p style="color:#334155;line-height:1.5;margin:0 0 20px;"></p>'
            + '<a href="index.html" style="display:inline-block;background:#2563eb;color:#fff;text-decoration:none;font-weight:700;padding:10px 18px;border-radius:10px;">Quay lại trang chủ</a>'
            + '</div></div>';
        const note = root.querySelector('p');
        if (note) note.textContent = message;
    }

    if (role === 'teacher' && pageKey === 'quanlyvanban') {
        if (!canOpenPage('quanlyvanban', allowedPages)) {
            showAccessDenied('Tài khoản chưa được admin cấp quyền Quản lý văn bản. Nhờ admin bật quyền này rồi mở lại trang.');
        }
        return;
    }

    if (role === 'teacher' && lotrinhPageKeys.has(pageKey)) {
        if (!teacherTabEnabled('teacher_design_enabled')) {
            alert('Admin đã tắt tab Soạn bài lộ trình cho giáo viên.');
            window.location.href = 'index.html';
            return;
        }
        if (!canOpenPage(pageKey, allowedPages)) {
            const fallback = firstAllowedLotrinhUrl(allowedPages);
            if (fallback && fallback !== fileName) {
                window.location.replace(fallback);
                return;
            }
            alert('Tài khoản chưa được admin mở lộ trình này để soạn bài.');
            window.location.href = fallback || 'index.html';
            return;
        }
    }

    // Catch-all for any user role: must have permission in allowedPages
    if (!canOpenPage(pageKey, allowedPages)) {
        alert('Tài khoản chưa được admin phân quyền sử dụng chức năng này.');
        window.location.href = 'index.html';
        return;
    }
}

accessControlMain();
