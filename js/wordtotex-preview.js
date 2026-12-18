(function (root, factory) {
    if (typeof module === 'object' && module.exports) {
        module.exports = factory();
    } else {
        root.WordToTexPreview = factory();
    }
})(typeof self !== 'undefined' ? self : this, function () {
    'use strict';

    const KATEX_MACROS = {
        '\\heva': '\\begin{cases}#1\\end{cases}',
        '\\hoac': '\\left[\\begin{array}{l}#1\\end{array}\\right.',
        '\\wideparen': '\\overset{\\frown}{#1}',
        '\\immini': '#1 #2',
        '\\True': ''
    };

    function escapeHtml(s) {
        return String(s || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function readBraceArg(str, startIdx) {
        let i = startIdx;
        while (i < str.length && /\s/.test(str[i])) i++;
        if (i >= str.length || str[i] !== '{') return null;
        let depth = 0;
        const contentStart = i + 1;
        for (; i < str.length; i++) {
            if (str[i] === '\\' && i + 1 < str.length) {
                i++;
                continue;
            }
            if (str[i] === '{') depth++;
            else if (str[i] === '}') {
                depth--;
                if (depth === 0) {
                    return {
                        content: str.slice(contentStart, i),
                        end: i + 1
                    };
                }
            }
        }
        return null;
    }

    function readBracketArg(str, startIdx) {
        let i = startIdx;
        while (i < str.length && /\s/.test(str[i])) i++;
        if (i >= str.length || str[i] !== '[') return null;
        const close = str.indexOf(']', i + 1);
        if (close < 0) return null;
        return {
            content: str.slice(i + 1, close),
            end: close + 1
        };
    }

    function renderMath(tex, displayMode, katexLib) {
        const cleanTex = String(tex || '').trim();
        if (!cleanTex) return '';
        const k = katexLib || (typeof katex !== 'undefined' ? katex : null);
        if (k && typeof k.renderToString === 'function') {
            try {
                return k.renderToString(cleanTex, {
                    displayMode: !!displayMode,
                    throwOnError: false,
                    strict: false,
                    macros: KATEX_MACROS
                });
            } catch (err) {
                return '<span class="wt-math-err" title="' + escapeHtml(err.message) + '">' + escapeHtml(cleanTex) + '</span>';
            }
        }
        return displayMode
            ? '<div class="wt-math-fallback">\\[' + escapeHtml(cleanTex) + '\\]</div>'
            : '<span class="wt-math-fallback">$' + escapeHtml(cleanTex) + '$</span>';
    }

    function renderInlineLatex(text, ctx) {
        if (!text) return '';
        let src = String(text);
        // Strip LaTeX comments (unescaped %)
        src = src.replace(/(^|[^\\])%[^\n]*/g, '$1');

        // Extract images first
        src = src.replace(/\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}/g, function (_, imgPath) {
            const key = imgPath.trim();
            const img = ctx.imageMap[key] || ctx.imageMap[key.replace(/^images\//, '')];
            if (img) {
                if (img.isWmf) {
                    return '<div class="wt-img-placeholder">[Hình ảnh WMF/EMF: ' + escapeHtml(img.name) + ' — sẽ hiển thị khi biên dịch LaTeX]</div>';
                }
                return '<div class="wt-img-wrap"><img src="' + img.dataUrl + '" alt="' + escapeHtml(img.name) + '" class="wt-exam-img"></div>';
            }
            return '<div class="wt-img-placeholder">[Hình ảnh: ' + escapeHtml(key) + ']</div>';
        });

        // Tokenize math segments (\[...\], $$...$$, $...$) so we don't mangle LaTeX inside math
        const tokens = [];
        let pos = 0;
        while (pos < src.length) {
            if (src.startsWith('\\[', pos)) {
                const close = src.indexOf('\\]', pos + 2);
                if (close >= 0) {
                    tokens.push({ type: 'display', val: src.slice(pos + 2, close) });
                    pos = close + 2;
                    continue;
                }
            }
            if (src.startsWith('$$', pos)) {
                const close = src.indexOf('$$', pos + 2);
                if (close >= 0) {
                    tokens.push({ type: 'display', val: src.slice(pos + 2, close) });
                    pos = close + 2;
                    continue;
                }
            }
            if (src[pos] === '$' && (pos === 0 || src[pos - 1] !== '\\')) {
                let end = pos + 1;
                while (end < src.length) {
                    if (src[end] === '$' && src[end - 1] !== '\\') break;
                    end++;
                }
                if (end < src.length && src[end] === '$') {
                    tokens.push({ type: 'inline', val: src.slice(pos + 1, end) });
                    pos = end + 1;
                    continue;
                }
            }
            // Accumulate plain text
            if (tokens.length > 0 && tokens[tokens.length - 1].type === 'text') {
                tokens[tokens.length - 1].val += src[pos];
            } else {
                tokens.push({ type: 'text', val: src[pos] });
            }
            pos++;
        }

        return tokens.map(function (tk) {
            if (tk.type === 'display') {
                return '<div class="wt-display-math">' + renderMath(tk.val, true, ctx.katex) + '</div>';
            }
            if (tk.type === 'inline') {
                return renderMath(tk.val, false, ctx.katex);
            }
            // Format text commands outside math
            let html = tk.val;
            // Preserve already-rendered HTML placeholders for images
            const imgSlots = [];
            html = html.replace(/<div class="wt-img-[^"]*"[\s\S]*?<\/div>/g, function (m) {
                imgSlots.push(m);
                return '@@IMGSLOT_' + (imgSlots.length - 1) + '@@';
            });

            html = escapeHtml(html);
            html = html
                .replace(/\\textbf\{([^{}]*)\}/g, '<strong>$1</strong>')
                .replace(/\\textit\{([^{}]*)\}/g, '<em>$1</em>')
                .replace(/\\underline\{([^{}]*)\}/g, '<u>$1</u>')
                .replace(/\\noindent\b/g, '')
                .replace(/\\centering\b/g, '')
                .replace(/\\begin\{center\}|\\end\{center\}/g, '')
                .replace(/\\vspace\{[^}]*\}/g, '')
                .replace(/\\\\/g, '<br>')
                .replace(/\\([%#&_{}])/g, '$1')
                .replace(/---/g, '—')
                .replace(/--/g, '–')
                .replace(/\n{2,}/g, '<br>')
                .replace(/\n/g, ' ');

            for (let i = 0; i < imgSlots.length; i++) {
                html = html.replace('@@IMGSLOT_' + i + '@@', imgSlots[i]);
            }
            return html;
        }).join('');
    }

    function renderRichBlock(blockTex, ctx) {
        let src = String(blockTex || '');
        const rawSlots = [];

        function stashRaw(html) {
            const idx = rawSlots.length;
            rawSlots.push(html);
            return '@@WTRAWSLOT_' + idx + '@@';
        }

        function restoreRaw(html) {
            let out = html;
            for (let pass = 0; pass < 3; pass++) {
                let changed = false;
                out = out.replace(/@@WTRAWSLOT_(\d+)@@/g, function (_, idx) {
                    changed = true;
                    return rawSlots[parseInt(idx, 10)] || '';
                });
                if (!changed) break;
            }
            return out;
        }

        // Replace tabular environments first and stash as opaque tokens
        src = src.replace(/\\begin\{tabular\}\{[^}]*\}([\s\S]*?)\\end\{tabular\}/g, function (_, inner) {
            const rawRows = inner.replace(/\\hline/g, '').split('\\\\').map(function (r) { return r.trim(); }).filter(Boolean);
            const rowsHtml = rawRows.map(function (r) {
                const cells = r.split('&').map(function (c) {
                    return '<td>' + restoreRaw(renderInlineLatex(c.trim(), ctx)) + '</td>';
                }).join('');
                return '<tr>' + cells + '</tr>';
            }).join('');
            return stashRaw('<table class="wt-table"><tbody>' + rowsHtml + '</tbody></table>');
        });

        // Replace enumerate environments and restore any nested stashed tables cleanly
        src = src.replace(/\\begin\{enumerate\}(?:\[([^\]]*)\])?([\s\S]*?)\\end\{enumerate\}/g, function (_, style, inner) {
            const items = inner.split(/\\item\b/).map(function (s) { return s.trim(); }).filter(Boolean);
            const isAlpha = !style || /a/.test(style);
            const listHtml = items.map(function (it, idx) {
                const lbl = isAlpha ? (String.fromCharCode(97 + idx) + ')') : ((idx + 1) + '.');
                return '<div class="wt-enum-item"><span class="wt-enum-lbl">' + lbl + '</span><div>' + restoreRaw(renderInlineLatex(it, ctx)) + '</div></div>';
            }).join('');
            return stashRaw('<div class="wt-enum">' + listHtml + '</div>');
        });

        return restoreRaw(renderInlineLatex(src, ctx));
    }

    function parseQuestionEnv(envBody) {
        let body = String(envBody || '');
        let solution = '';
        let shortAns = '';
        let choiceType = '';
        let choiceCols = 4;
        const choices = [];

        // Extract \loigiai{...}
        const solIdx = body.indexOf('\\loigiai');
        if (solIdx >= 0) {
            const arg = readBraceArg(body, solIdx + 8);
            if (arg) {
                solution = arg.content.trim();
                body = body.slice(0, solIdx) + body.slice(arg.end);
            }
        }

        // Extract \shortans{...}
        const saIdx = body.indexOf('\\shortans');
        if (saIdx >= 0) {
            const arg = readBraceArg(body, saIdx + 9);
            if (arg) {
                shortAns = arg.content.trim();
                body = body.slice(0, saIdx) + body.slice(arg.end);
            }
        }

        // Extract \choiceTF or \choice[n] or \choice
        const tfIdx = body.indexOf('\\choiceTF');
        const chIdx = tfIdx >= 0 ? -1 : body.indexOf('\\choice');
        const cmdIdx = tfIdx >= 0 ? tfIdx : chIdx;

        if (cmdIdx >= 0) {
            choiceType = tfIdx >= 0 ? 'tf' : 'mc';
            let cursor = cmdIdx + (tfIdx >= 0 ? 9 : 7);
            const br = readBracketArg(body, cursor);
            if (br) {
                const n = parseInt(br.content, 10);
                if (n === 1 || n === 2 || n === 4) choiceCols = n;
                cursor = br.end;
            }
            for (let k = 0; k < 4; k++) {
                const arg = readBraceArg(body, cursor);
                if (!arg) break;
                const rawOpt = arg.content.trim();
                const isTrue = /\\True\b/.test(rawOpt);
                choices.push({
                    isTrue: isTrue,
                    text: rawOpt.replace(/\\True\b\s*/g, '').trim()
                });
                cursor = arg.end;
            }
            body = body.slice(0, cmdIdx) + body.slice(cursor);
        }

        return {
            stem: body.trim(),
            choiceType: choiceType,
            choiceCols: choiceCols,
            choices: choices,
            shortAns: shortAns,
            solution: solution
        };
    }

    function renderExTestPreview(latexSource, options) {
        const opts = Object.assign({
            showSolutions: false,
            highlightTrue: false,
            images: [],
            headerMeta: null,
            katex: null
        }, options || {});

        const imageMap = {};
        for (let i = 0; i < opts.images.length; i++) {
            const img = opts.images[i];
            imageMap[img.path] = img;
            imageMap[img.name] = img;
        }

        const ctx = {
            imageMap: imageMap,
            katex: opts.katex || (typeof katex !== 'undefined' ? katex : null)
        };

        const src = String(latexSource || '');
        const docStart = src.indexOf('\\begin{document}');
        const docEnd = src.indexOf('\\end{document}');
        let body = docStart >= 0
            ? src.slice(docStart + 16, docEnd >= 0 ? docEnd : src.length)
            : src;

        // Detect package mode if not explicitly overridden
        const pkgMatch = src.match(/\\usepackage\[([^\]]+)\]\{ex_test\}/);
        const pkgOpt = pkgMatch ? pkgMatch[1] : 'dethi';
        const showSolutions = opts.showSolutions !== undefined ? !!opts.showSolutions : /loigiai/.test(pkgOpt);
        const highlightTrue = opts.highlightTrue !== undefined ? !!opts.highlightTrue : /loigiai|solcolor/.test(pkgOpt);

        // Strip standard header minipage block from body (we render clean structured header)
        body = body.replace(/% === TIÊU ĐỀ ĐỀ THI ===[\s\S]*?\\vspace\{[^}]*\}/, '');

        const htmlParts = [];

        if (opts.headerMeta) {
            const hm = opts.headerMeta;
            htmlParts.push(
                '<div class="wt-a4-header">' +
                    '<div class="wt-a4-header-left">' +
                        '<div class="wt-school">' + escapeHtml(hm.school || 'TRƯỜNG THCS') + '</div>' +
                        '<div class="wt-header-rule"></div>' +
                        '<div class="wt-student-line">Họ và tên: ........................................ Lớp: ........</div>' +
                    '</div>' +
                    '<div class="wt-a4-header-right">' +
                        '<div class="wt-exam-title">' + escapeHtml(hm.examTitle || 'ĐỀ KIỂM TRA') + '</div>' +
                        '<div class="wt-exam-sub"><strong>' + escapeHtml(hm.subject || 'Môn: Toán') + '</strong> — <em>' + escapeHtml(hm.duration || '') + '</em></div>' +
                        (hm.showExamCode !== false && hm.examCode ? '<div class="wt-exam-code">Mã đề: ' + escapeHtml(hm.examCode) + '</div>' : '') +
                    '</div>' +
                '</div>'
            );
        }

        // Walk sections and \begin{ex} / \begin{bt} environments in order
        const blockRe = /(\\noindent\\textbf\{[^}]+\}|\\begin\{(ex|bt)\}[\s\S]*?\\end\{\2\})/g;
        let exCounter = 0;
        let btCounter = 0;
        let match;
        let matchedAny = false;

        while ((match = blockRe.exec(body)) !== null) {
            matchedAny = true;
            const chunk = match[1];
            if (chunk.startsWith('\\noindent\\textbf{')) {
                const title = chunk.slice(17, -1);
                htmlParts.push('<div class="wt-section-title">' + renderInlineLatex(title, ctx) + '</div>');
                continue;
            }

            const envName = match[2];
            const inner = chunk.replace(new RegExp('^\\\\begin\\{' + envName + '\\}'), '').replace(new RegExp('\\\\end\\{' + envName + '\\}$'), '');
            const parsed = parseQuestionEnv(inner);
            const label = envName === 'bt' ? ('Bài ' + (++btCounter) + '.') : ('Câu ' + (++exCounter) + '.');

            let qHtml = '<div class="wt-question">';
            qHtml += '<div class="wt-q-stem"><span class="wt-q-label">' + label + '</span> ' + renderRichBlock(parsed.stem, ctx) + '</div>';

            if (parsed.choiceType === 'mc' && parsed.choices.length > 0) {
                const letters = ['A', 'B', 'C', 'D'];
                qHtml += '<div class="wt-choices wt-choices-' + parsed.choiceCols + '">';
                for (let i = 0; i < parsed.choices.length; i++) {
                    const c = parsed.choices[i];
                    const cls = (highlightTrue && c.isTrue) ? 'wt-choice wt-choice-true' : 'wt-choice';
                    qHtml += '<div class="' + cls + '"><span class="wt-opt-lbl">' + letters[i] + '.</span> <span>' + renderInlineLatex(c.text, ctx) + '</span></div>';
                }
                qHtml += '</div>';
            } else if (parsed.choiceType === 'tf' && parsed.choices.length > 0) {
                const letters = ['a', 'b', 'c', 'd'];
                qHtml += '<div class="wt-choices-tf">';
                for (let i = 0; i < parsed.choices.length; i++) {
                    const c = parsed.choices[i];
                    const cls = (highlightTrue && c.isTrue) ? 'wt-tf-item wt-choice-true' : 'wt-tf-item';
                    const badge = highlightTrue ? (c.isTrue ? ' <span class="wt-tf-badge wt-tf-true">[Đúng]</span>' : ' <span class="wt-tf-badge wt-tf-false">[Sai]</span>') : '';
                    qHtml += '<div class="' + cls + '"><span class="wt-opt-lbl">' + letters[i] + ')</span> <span>' + renderInlineLatex(c.text, ctx) + badge + '</span></div>';
                }
                qHtml += '</div>';
            } else if (parsed.shortAns !== '') {
                const ansView = (highlightTrue || showSolutions)
                    ? '<strong class="wt-short-val">' + renderInlineLatex(parsed.shortAns, ctx) + '</strong>'
                    : '<span class="wt-short-dots">..............................</span>';
                qHtml += '<div class="wt-shortans">Đáp số: ' + ansView + '</div>';
            }

            if (showSolutions && parsed.solution) {
                qHtml += '<div class="wt-solution"><div class="wt-solution-title">Lời giải.</div>' + renderRichBlock(parsed.solution, ctx) + '</div>';
            }

            qHtml += '</div>';
            htmlParts.push(qHtml);
        }

        if (!matchedAny) {
            const fallback = body.trim();
            if (fallback) {
                htmlParts.push('<div class="wt-question">' + renderRichBlock(fallback, ctx) + '</div>');
            } else {
                htmlParts.push('<div class="wt-empty">Chưa có nội dung đề thi. Hãy tải tệp Word (.docx) hoặc nhập mã LaTeX <code>ex_test</code> ở cột bên trái.</div>');
            }
        }

        return {
            html: htmlParts.join('\n'),
            exCount: exCounter,
            btCount: btCounter
        };
    }

    return {
        renderExTestPreview: renderExTestPreview,
        parseQuestionEnv: parseQuestionEnv,
        renderInlineLatex: renderInlineLatex
    };
});
