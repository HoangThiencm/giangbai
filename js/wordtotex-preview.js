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

    const MATH_CACHE = new Map();

    function renderMath(tex, displayMode, katexLib) {
        const cleanTex = String(tex || '').trim();
        if (!cleanTex) return '';
        const k = katexLib || (typeof katex !== 'undefined' ? katex : null);
        if (k && typeof k.renderToString === 'function') {
            const cacheKey = (displayMode ? 'D:' : 'I:') + cleanTex;
            const cached = MATH_CACHE.get(cacheKey);
            if (cached !== undefined) return cached;
            try {
                const rendered = k.renderToString(cleanTex, {
                    displayMode: !!displayMode,
                    throwOnError: false,
                    strict: false,
                    macros: KATEX_MACROS
                });
                if (MATH_CACHE.size > 1500) MATH_CACHE.clear();
                MATH_CACHE.set(cacheKey, rendered);
                return rendered;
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

        // Stash images as tiny placeholders BEFORE math tokenizing (avoids scanning large URLs)
        const imgSlots = [];
        src = src.replace(/\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}/g, function (_, imgPath) {
            const key = imgPath.trim();
            const img = ctx.imageMap[key] || ctx.imageMap[key.replace(/^images\//, '')];
            let html;
            if (img) {
                if (img.isWmf) {
                    html = '<div class="wt-img-placeholder">[Hình ảnh WMF/EMF: ' + escapeHtml(img.name) + ' — sẽ hiển thị khi biên dịch LaTeX]</div>';
                } else {
                    html = '<div class="wt-img-wrap"><img src="' + img.dataUrl + '" alt="' + escapeHtml(img.name) + '" data-img-path="' + escapeHtml(img.path) + '" class="wt-exam-img"></div>';
                }
            } else {
                html = '<div class="wt-img-placeholder">[Hình ảnh: ' + escapeHtml(key) + ']</div>';
            }
            const idx = imgSlots.length;
            imgSlots.push(html);
            return '@@WTIMGSLOT_' + idx + '@@';
        });

        // Fast O(N) slice-based math tokenizer (\[...\], $$...$$, $...$)
        const tokens = [];
        let pos = 0;
        let textStart = 0;
        function flushText(endPos) {
            if (endPos > textStart) {
                tokens.push({ type: 'text', val: src.slice(textStart, endPos) });
            }
        }
        while (pos < src.length) {
            if (src[pos] === '\\' && src[pos + 1] === '[') {
                const close = src.indexOf('\\]', pos + 2);
                if (close >= 0) {
                    flushText(pos);
                    tokens.push({ type: 'display', val: src.slice(pos + 2, close) });
                    pos = close + 2;
                    textStart = pos;
                    continue;
                }
            }
            if (src[pos] === '$' && src[pos + 1] === '$') {
                const close = src.indexOf('$$', pos + 2);
                if (close >= 0) {
                    flushText(pos);
                    tokens.push({ type: 'display', val: src.slice(pos + 2, close) });
                    pos = close + 2;
                    textStart = pos;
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
                    flushText(pos);
                    tokens.push({ type: 'inline', val: src.slice(pos + 1, end) });
                    pos = end + 1;
                    textStart = pos;
                    continue;
                }
            }
            pos++;
        }
        flushText(src.length);

        return tokens.map(function (tk) {
            if (tk.type === 'display') {
                return '<div class="wt-display-math">' + renderMath(tk.val, true, ctx.katex) + '</div>';
            }
            if (tk.type === 'inline') {
                return renderMath(tk.val, false, ctx.katex);
            }
            let html = escapeHtml(tk.val)
                .replace(/\\textbf\{([^{}]*)\}/g, '<strong>$1</strong>')
                .replace(/\\textit\{([^{}]*)\}/g, '<em>$1</em>')
                .replace(/\\underline\{([^{}]*)\}/g, '<u>$1</u>')
                .replace(/\\noindent\b/g, '')
                .replace(/\\centering\b/g, '')
                .replace(/\\begin\{center\}|\\end\{center\}/g, '')
                .replace(/\\vspace\{[^}]*\}/g, '')
                .replace(/\\(?:newpage|pagebreak)\b/g, '<div class="wt-page-break" contenteditable="false"><span>Ngắt trang A4</span></div>')
                .replace(/\\\\/g, '<br>')
                .replace(/\\([%#&_{}])/g, '$1')
                .replace(/---/g, '—')
                .replace(/--/g, '–')
                .replace(/\n{2,}/g, '<br>')
                .replace(/\n/g, ' ');

            if (imgSlots.length > 0) {
                html = html.replace(/@@WTIMGSLOT_(\d+)@@/g, function (_, i) {
                    return imgSlots[parseInt(i, 10)] || '';
                });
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

            let qHtml = '<div class="wt-question" data-env="' + envName + '">';
            qHtml += '<div class="wt-q-stem"><span class="wt-q-label" contenteditable="false">' + label + '</span> ' + renderRichBlock(parsed.stem, ctx) + '</div>';

            if (parsed.choiceType === 'mc' && parsed.choices.length > 0) {
                const letters = ['A', 'B', 'C', 'D'];
                qHtml += '<div class="wt-choices wt-choices-' + parsed.choiceCols + '" data-cols="' + parsed.choiceCols + '">';
                for (let i = 0; i < parsed.choices.length; i++) {
                    const c = parsed.choices[i];
                    const cls = (highlightTrue && c.isTrue) ? 'wt-choice wt-choice-true' : 'wt-choice';
                    qHtml += '<div class="' + cls + '" data-true="' + (c.isTrue ? '1' : '0') + '"><span class="wt-opt-lbl" contenteditable="false">' + letters[i] + '.</span> <span class="wt-opt-body">' + renderInlineLatex(c.text, ctx) + '</span></div>';
                }
                qHtml += '</div>';
            } else if (parsed.choiceType === 'tf' && parsed.choices.length > 0) {
                const letters = ['a', 'b', 'c', 'd'];
                qHtml += '<div class="wt-choices-tf">';
                for (let i = 0; i < parsed.choices.length; i++) {
                    const c = parsed.choices[i];
                    const cls = (highlightTrue && c.isTrue) ? 'wt-tf-item wt-choice-true' : 'wt-tf-item';
                    const badge = highlightTrue ? (c.isTrue ? ' <span class="wt-tf-badge wt-tf-true" contenteditable="false">[Đúng]</span>' : ' <span class="wt-tf-badge wt-tf-false" contenteditable="false">[Sai]</span>') : '';
                    qHtml += '<div class="' + cls + '" data-true="' + (c.isTrue ? '1' : '0') + '"><span class="wt-opt-lbl" contenteditable="false">' + letters[i] + ')</span> <span class="wt-opt-body">' + renderInlineLatex(c.text, ctx) + '</span>' + badge + '</div>';
                }
                qHtml += '</div>';
            } else if (parsed.shortAns !== '') {
                const ansView = (highlightTrue || showSolutions)
                    ? '<strong class="wt-short-val">' + renderInlineLatex(parsed.shortAns, ctx) + '</strong>'
                    : '<span class="wt-short-dots">..............................</span>';
                qHtml += '<div class="wt-shortans" data-shortans="' + escapeHtml(parsed.shortAns) + '">Đáp số: ' + ansView + '</div>';
            }

            if (showSolutions && parsed.solution) {
                qHtml += '<div class="wt-solution"><div class="wt-solution-title" contenteditable="false">Lời giải.</div><div class="wt-solution-body">' + renderRichBlock(parsed.solution, ctx) + '</div></div>';
            } else if (parsed.solution) {
                qHtml += '<div class="wt-solution-hidden" style="display:none" data-hidden-sol="' + escapeHtml(parsed.solution) + '"></div>';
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

    function escapePlainForLatex(str) {
        return String(str || '')
            .replace(/\u00A0/g, ' ')
            .replace(/([%#&_])/g, '\\$1');
    }

    function domNodeToLatex(node) {
        if (!node) return '';
        if (node.nodeType === 3) {
            return escapePlainForLatex(node.textContent || '');
        }
        if (node.nodeType !== 1) return '';

        const el = node;
        const cls = el.classList;

        // Skip non-content labels/badges
        if (cls && (cls.contains('wt-q-label') || cls.contains('wt-opt-lbl') || cls.contains('wt-tf-badge') || cls.contains('wt-solution-title') || cls.contains('wt-enum-lbl'))) {
            return '';
        }

        // KaTeX display math
        if (cls && (cls.contains('wt-display-math') || cls.contains('katex-display'))) {
            const ann = el.querySelector('annotation[encoding="application/x-tex"]');
            if (ann) return '\n\\[' + ann.textContent.trim() + '\\]\n';
        }

        // KaTeX inline math
        if (cls && cls.contains('katex')) {
            const ann = el.querySelector('annotation[encoding="application/x-tex"]');
            if (ann) return '$' + ann.textContent.trim() + '$';
            return el.textContent || '';
        }

        // Fallback math spans (when KaTeX not loaded)
        if (cls && cls.contains('wt-math-fallback')) {
            return el.textContent || '';
        }

        // Page break marker
        if (cls && cls.contains('wt-page-break')) {
            return '\n\\newpage\n';
        }

        // Embedded image
        if (el.tagName === 'IMG' || (cls && cls.contains('wt-img-wrap'))) {
            const img = el.tagName === 'IMG' ? el : el.querySelector('img');
            if (!img) return '';
            const imgPath = img.getAttribute('data-img-path') || ('images/' + (img.getAttribute('alt') || 'hinh.png'));
            const mw = (img.style && img.style.maxWidth) || '';
            let widthRatio = '0.45';
            if (mw.endsWith('%')) {
                const pct = parseFloat(mw);
                if (!isNaN(pct) && pct > 5 && pct <= 100) {
                    widthRatio = (pct / 100).toFixed(2).replace(/0$/, '');
                }
            }
            return '\n\\begin{center}\\includegraphics[width=' + widthRatio + '\\textwidth]{' + imgPath + '}\\end{center}\n';
        }

        // Enumerate list
        if (cls && cls.contains('wt-enum')) {
            const items = Array.from(el.children).filter(function (c) { return c.classList && c.classList.contains('wt-enum-item'); });
            const lines = ['\n    \\begin{enumerate}[a)]'];
            for (let i = 0; i < items.length; i++) {
                const body = Array.from(items[i].childNodes).map(domNodeToLatex).join('').trim();
                lines.push('        \\item ' + body);
            }
            lines.push('    \\end{enumerate}');
            return lines.join('\n');
        }

        // Table
        if (el.tagName === 'TABLE') {
            const rows = Array.from(el.querySelectorAll('tr'));
            if (!rows.length) return '';
            const cols = Math.max.apply(null, rows.map(function (r) { return r.querySelectorAll('td,th').length; }));
            const spec = '|' + new Array(cols).fill('c').join('|') + '|';
            const body = rows.map(function (r) {
                const cells = Array.from(r.querySelectorAll('td,th')).map(function (td) {
                    return Array.from(td.childNodes).map(domNodeToLatex).join('').trim();
                });
                return '    ' + cells.join(' & ') + ' \\\\ \\hline';
            }).join('\n');
            return '\n\\begin{center}\n\\begin{tabular}{' + spec + '}\n    \\hline\n' + body + '\n\\end{tabular}\n\\end{center}\n';
        }

        const tag = el.tagName;
        if (tag === 'BR') return '\\\\ ';

        const inner = Array.from(el.childNodes).map(domNodeToLatex).join('');
        if (tag === 'STRONG' || tag === 'B') return inner.trim() ? '\\textbf{' + inner + '}' : '';
        if (tag === 'EM' || tag === 'I') return inner.trim() ? '\\textit{' + inner + '}' : '';
        if (tag === 'U') return inner.trim() ? '\\underline{' + inner + '}' : '';
        if (tag === 'SUP') return inner.trim() ? '\\textsuperscript{' + inner + '}' : '';
        if (tag === 'SUB') return inner.trim() ? '\\textsubscript{' + inner + '}' : '';
        if (tag === 'DIV' || tag === 'P') {
            const trimmed = inner.trim();
            if (!trimmed) return '';
            const align = (el.style && el.style.textAlign) || el.getAttribute('align') || '';
            if (align === 'center') return '\n\\begin{center}\n    ' + trimmed + '\n\\end{center}\n';
            if (align === 'right') return '\n\\begin{flushright}\n    ' + trimmed + '\n\\end{flushright}\n';
            return '\n    ' + trimmed;
        }
        return inner;
    }

    function domToExTestLatex(sheetEl, originalTex) {
        if (!sheetEl) return originalTex || '';
        const src = String(originalTex || '');
        const docIdx = src.indexOf('\\begin{document}');
        let prefix = '';
        if (docIdx >= 0) {
            const headerEndMatch = src.slice(docIdx).match(/% === TIÊU ĐỀ ĐỀ THI ===[\s\S]*?\\vspace\{[^}]*\}/);
            if (headerEndMatch) {
                const endPos = docIdx + headerEndMatch.index + headerEndMatch[0].length;
                prefix = src.slice(0, endPos).trimEnd() + '\n\n';
            } else {
                prefix = src.slice(0, docIdx + 16) + '\n';
            }
        } else {
            prefix = '\\documentclass[12pt,a4paper]{article}\n\\usepackage[utf8]{vietnam}\n\\usepackage{amsmath,amssymb,amsfonts}\n\\usepackage{graphicx}\n\\usepackage{enumerate}\n\\usepackage[dethi]{ex_test}\n\\begin{document}\n\n';
        }

        const out = [];
        const children = Array.from(sheetEl.children);
        for (let i = 0; i < children.length; i++) {
            const el = children[i];
            if (el.classList.contains('wt-a4-header') || el.classList.contains('wt-empty')) continue;

            if (el.classList.contains('wt-page-break')) {
                out.push('\\newpage');
                out.push('');
                continue;
            }

            if (el.classList.contains('wt-section-title')) {
                const secTxt = Array.from(el.childNodes).map(domNodeToLatex).join('').trim();
                if (secTxt) {
                    out.push('\\noindent\\textbf{' + secTxt + '}');
                    out.push('');
                }
                continue;
            }

            if (el.classList.contains('wt-question')) {
                const env = el.getAttribute('data-env') || 'ex';
                out.push('\\begin{' + env + '}');

                const stemEl = el.querySelector('.wt-q-stem');
                if (stemEl) {
                    const stemTex = Array.from(stemEl.childNodes).map(domNodeToLatex).join('').trim();
                    if (stemTex) out.push('    ' + stemTex);
                }

                // Multiple choice
                const mcEl = el.querySelector('.wt-choices');
                if (mcEl) {
                    const cols = mcEl.getAttribute('data-cols') || '4';
                    const cmd = cols === '2' ? '\\choice[2]' : (cols === '1' ? '\\choice[1]' : '\\choice');
                    out.push('    ' + cmd);
                    const opts = Array.from(mcEl.querySelectorAll('.wt-choice'));
                    for (let k = 0; k < opts.length; k++) {
                        const isTrue = opts[k].getAttribute('data-true') === '1' || opts[k].classList.contains('wt-choice-true');
                        const bodyEl = opts[k].querySelector('.wt-opt-body') || opts[k];
                        const optTex = Array.from(bodyEl.childNodes).map(domNodeToLatex).join('').trim();
                        out.push('    {' + (isTrue ? '\\True ' : '') + optTex + '}');
                    }
                }

                // True/False
                const tfEl = el.querySelector('.wt-choices-tf');
                if (tfEl) {
                    out.push('    \\choiceTF');
                    const opts = Array.from(tfEl.querySelectorAll('.wt-tf-item'));
                    for (let k = 0; k < opts.length; k++) {
                        const isTrue = opts[k].getAttribute('data-true') === '1' || opts[k].classList.contains('wt-choice-true');
                        const bodyEl = opts[k].querySelector('.wt-opt-body') || opts[k];
                        const optTex = Array.from(bodyEl.childNodes).map(domNodeToLatex).join('').trim();
                        out.push('    {' + (isTrue ? '\\True ' : '') + optTex + '}');
                    }
                }

                // Short answer
                const saEl = el.querySelector('.wt-shortans');
                if (saEl) {
                    const valEl = saEl.querySelector('.wt-short-val');
                    const saTex = valEl
                        ? Array.from(valEl.childNodes).map(domNodeToLatex).join('').trim()
                        : (saEl.getAttribute('data-shortans') || '');
                    out.push('    \\shortans{' + saTex + '}');
                }

                // Solution (visible or preserved hidden)
                const solEl = el.querySelector('.wt-solution');
                const hiddenSolEl = el.querySelector('.wt-solution-hidden');
                if (solEl) {
                    const solBody = solEl.querySelector('.wt-solution-body') || solEl;
                    const solTex = Array.from(solBody.childNodes).map(domNodeToLatex).join('').trim();
                    if (solTex) {
                        out.push('    \\loigiai{');
                        out.push('        ' + solTex);
                        out.push('    }');
                    }
                } else if (hiddenSolEl) {
                    const hSol = hiddenSolEl.getAttribute('data-hidden-sol') || '';
                    if (hSol) {
                        out.push('    \\loigiai{');
                        out.push('        ' + hSol);
                        out.push('    }');
                    }
                }

                out.push('\\end{' + env + '}');
                out.push('');
            }
        }

        if (out.length === 0) return originalTex || '';
        return prefix + out.join('\n') + '\\end{document}';
    }

    return {
        renderExTestPreview: renderExTestPreview,
        parseQuestionEnv: parseQuestionEnv,
        renderInlineLatex: renderInlineLatex,
        renderMath: renderMath,
        domToExTestLatex: domToExTestLatex
    };
});
