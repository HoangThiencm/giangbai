(function (root, factory) {
    if (typeof module === 'object' && module.exports) {
        module.exports = factory(
            require('./wordtotex-omml.js'),
            require('./wordtotex-mathtype.js')
        );
    } else {
        root.WordToTexExTest = factory(root.WordToTexOMML, root.WordToTexMathType);
    }
})(typeof self !== 'undefined' ? self : this, function (OMML, MathType) {
    'use strict';

    function localName(node) {
        if (!node) return '';
        if (node.localName) return String(node.localName);
        const raw = String(node.nodeName || node.tagName || '');
        const idx = raw.indexOf(':');
        return idx >= 0 ? raw.slice(idx + 1) : raw;
    }

    function elementChildren(node) {
        if (!node || !node.childNodes) return [];
        const out = [];
        for (let i = 0; i < node.childNodes.length; i++) {
            if (node.childNodes[i] && node.childNodes[i].nodeType === 1) {
                out.push(node.childNodes[i]);
            }
        }
        return out;
    }

    function findChild(node, name) {
        const list = elementChildren(node);
        for (let i = 0; i < list.length; i++) {
            if (localName(list[i]) === name) return list[i];
        }
        return null;
    }

    function findAllDesc(node, name, out) {
        out = out || [];
        const list = elementChildren(node);
        for (let i = 0; i < list.length; i++) {
            if (localName(list[i]) === name) out.push(list[i]);
            findAllDesc(list[i], name, out);
        }
        return out;
    }

    function getAttr(node, name) {
        if (!node) return '';
        if (node.attributes) {
            for (let i = 0; i < node.attributes.length; i++) {
                const a = node.attributes[i];
                const an = String(a.name || '');
                if (an === name || an.endsWith(':' + name)) return a.value || '';
            }
        }
        if (typeof node.getAttribute === 'function') {
            return node.getAttribute(name) || '';
        }
        return '';
    }

    function isRedHex(hex) {
        const clean = String(hex || '').replace(/^#/, '').trim();
        if (!/^[0-9A-Fa-f]{6}$/.test(clean)) return false;
        const r = parseInt(clean.slice(0, 2), 16);
        const g = parseInt(clean.slice(2, 4), 16);
        const b = parseInt(clean.slice(4, 6), 16);
        return r >= 150 && g <= 95 && b <= 95;
    }

    function escapeLatexText(text) {
        return String(text || '')
            .replace(/\\/g, '\\textbackslash ')
            .replace(/([%#&_])/g, '\\$1')
            .replace(/\{/g, '\\{')
            .replace(/\}/g, '\\}')
            .replace(/\u00A0/g, ' ')
            .replace(/\u201C|\u201D/g, '"')
            .replace(/\u2018|\u2019/g, "'")
            .replace(/\u2013|\u2014/g, '--');
    }

    function guessMime(path) {
        const ext = String(path || '').split('.').pop().toLowerCase();
        const map = {
            png: 'image/png',
            jpg: 'image/jpeg',
            jpeg: 'image/jpeg',
            gif: 'image/gif',
            svg: 'image/svg+xml',
            webp: 'image/webp',
            bmp: 'image/bmp',
            wmf: 'image/x-wmf',
            emf: 'image/x-emf'
        };
        return map[ext] || 'application/octet-stream';
    }

    function createImageDisplayUrl(bytes, mime) {
        if (typeof URL !== 'undefined' && typeof URL.createObjectURL === 'function' && typeof Blob !== 'undefined') {
            try {
                return URL.createObjectURL(new Blob([bytes], { type: mime }));
            } catch (e) { /* fallback below */ }
        }
        return 'data:' + mime + ';base64,' + uint8ToBase64(bytes);
    }
    function uint8ToBase64(bytes) {
        if (typeof Buffer !== 'undefined') {
            return Buffer.from(bytes).toString('base64');
        }
        let bin = '';
        const chunk = 0x8000;
        for (let i = 0; i < bytes.length; i += chunk) {
            bin += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
        }
        return btoa(bin);
    }

    function parseRelationships(relsXml) {
        const map = {};
        if (!relsXml) return map;
        const doc = OMML.parseXml(relsXml);
        const rels = findAllDesc(doc, 'Relationship');
        for (let i = 0; i < rels.length; i++) {
            const id = getAttr(rels[i], 'Id');
            const target = getAttr(rels[i], 'Target');
            const type = getAttr(rels[i], 'Type');
            if (id && target) {
                const norm = target.startsWith('/') ? target.slice(1) : (target.startsWith('word/') ? target : 'word/' + target.replace(/^\.\//, ''));
                map[id] = { target: norm, rawTarget: target, type: type };
            }
        }
        return map;
    }

    function getRunAnswerSignal(rPr) {
        if (!rPr) return false;
        const u = findChild(rPr, 'u');
        if (u) {
            const uVal = (getAttr(u, 'val') || 'single').toLowerCase();
            if (uVal !== 'none') return true;
        }
        const color = findChild(rPr, 'color');
        if (color && isRedHex(getAttr(color, 'val'))) return true;
        const hl = findChild(rPr, 'highlight');
        if (hl) {
            const hv = (getAttr(hl, 'val') || '').toLowerCase();
            if (hv && hv !== 'none' && hv !== 'white') return true;
        }
        const shd = findChild(rPr, 'shd');
        if (shd) {
            const fill = (getAttr(shd, 'fill') || '').toUpperCase();
            if (fill && fill !== 'AUTO' && fill !== 'FFFFFF' && fill !== '000000') return true;
        }
        return false;
    }

    function extractParagraph(pNode, ctx) {
        const tokens = [];
        let hasAnswerSignal = false;
        const markedTexts = [];

        function walk(node) {
            const children = elementChildren(node);
            for (let i = 0; i < children.length; i++) {
                const c = children[i];
                const name = localName(c);

                if (name === 'oMathPara') {
                    const latex = OMML.ommlToLatex(c, { useHeva: ctx.options.useHeva });
                    if (latex) {
                        ctx.stats.ommlCount++;
                        tokens.push({ type: 'math_display', value: latex });
                    }
                    continue;
                }

                if (name === 'oMath') {
                    const latex = OMML.ommlToLatex(c, { useHeva: ctx.options.useHeva });
                    if (latex) {
                        ctx.stats.ommlCount++;
                        tokens.push({ type: 'math_inline', value: latex });
                    }
                    continue;
                }

                if (name === 'r') {
                    const rPr = findChild(c, 'rPr');
                    const isBold = !!(rPr && findChild(rPr, 'b') && getAttr(findChild(rPr, 'b'), 'val') !== '0');
                    const isItalic = !!(rPr && findChild(rPr, 'i') && getAttr(findChild(rPr, 'i'), 'val') !== '0');
                    const isMarked = getRunAnswerSignal(rPr);
                    if (isMarked) hasAnswerSignal = true;

                    const rChildren = elementChildren(c);
                    for (let j = 0; j < rChildren.length; j++) {
                        const rc = rChildren[j];
                        const rname = localName(rc);
                        if (rname === 't') {
                            const txt = rc.textContent || '';
                            if (txt) {
                                if (isMarked) markedTexts.push(txt);
                                tokens.push({ type: 'text', value: txt, bold: isBold, italic: isItalic, marked: isMarked });
                            }
                        } else if (rname === 'tab') {
                            tokens.push({ type: 'tab', value: '\t' });
                        } else if (rname === 'br' || rname === 'cr') {
                            tokens.push({ type: 'br', value: '\n' });
                        } else if (rname === 'object') {
                            handleOleObject(rc, tokens, ctx);
                        } else if (rname === 'drawing' || rname === 'pict') {
                            handleDrawingOrPict(rc, tokens, ctx);
                        }
                    }
                    continue;
                }

                if (name === 'hyperlink' || name === 'ins' || name === 'sdt' || name === 'sdtContent') {
                    walk(c);
                }
            }
        }

        walk(pNode);

        let rawText = '';
        let latexText = '';
        for (let i = 0; i < tokens.length; i++) {
            const tk = tokens[i];
            if (tk.type === 'text') {
                rawText += tk.value;
                latexText += escapeLatexText(tk.value);
            } else if (tk.type === 'tab') {
                rawText += '\t';
                latexText += '\t';
            } else if (tk.type === 'br') {
                rawText += '\n';
                latexText += '\n';
            } else if (tk.type === 'math_inline') {
                rawText += '$' + tk.value + '$';
                latexText += '$' + tk.value + '$';
            } else if (tk.type === 'math_display') {
                rawText += '\n\\[' + tk.value + '\\]\n';
                latexText += '\n\\[' + tk.value + '\\]\n';
            } else if (tk.type === 'image') {
                rawText += ' [IMG:' + tk.name + '] ';
                latexText += '\n\\begin{center}\\includegraphics[width=0.45\\textwidth]{images/' + tk.name + '}\\end{center}\n';
            }
        }

        return {
            kind: 'paragraph',
            raw: rawText,
            latex: latexText,
            tokens: tokens,
            hasAnswerSignal: hasAnswerSignal,
            markedText: markedTexts.join('').trim()
        };
    }

    function handleOleObject(objNode, tokens, ctx) {
        const oles = findAllDesc(objNode, 'OLEObject');
        const imgDatas = findAllDesc(objNode, 'imagedata');

        function getLazyPreviewUrl() {
            if (imgDatas.length === 0) return '';
            const imgRid = getAttr(imgDatas[0], 'id');
            const imgRel = ctx.rels[imgRid];
            if (imgRel && ctx.media[imgRel.target]) {
                const mime = guessMime(imgRel.target);
                if (mime !== 'image/x-wmf' && mime !== 'image/x-emf') {
                    return createImageDisplayUrl(ctx.media[imgRel.target], mime);
                }
            }
            return '';
        }

        if (oles.length > 0) {
            const ole = oles[0];
            const progId = getAttr(ole, 'ProgID');
            const rid = getAttr(ole, 'id');
            const rel = ctx.rels[rid];
            const isMathType = /Equation/i.test(progId) || (rel && /oleObject/i.test(rel.target));
            if (isMathType && rel && ctx.embeddings[rel.target]) {
                ctx.stats.mathTypeTotal++;
                const res = MathType.oleBinToLatex(ctx.embeddings[rel.target], { useHeva: ctx.options.useHeva });
                if (res.ok && res.latex) {
                    ctx.stats.mathTypeSuccess++;
                    tokens.push({ type: 'math_inline', value: res.latex });
                    if (res.warning) {
                        ctx.warnings.push({
                            index: ctx.warnings.length + 1,
                            latex: res.latex,
                            warning: res.warning,
                            previewDataUrl: getLazyPreviewUrl()
                        });
                    }
                    return;
                }
                const warnIdx = ctx.warnings.length + 1;
                const placeholder = res.latex || ('\\text{[MT\\_CHECK\\_' + warnIdx + ']}');
                ctx.warnings.push({
                    index: warnIdx,
                    latex: placeholder,
                    warning: res.warning || 'Không giải mã được công thức MathType, cần kiểm tra lại.',
                    previewDataUrl: getLazyPreviewUrl()
                });
                tokens.push({ type: 'math_inline', value: placeholder });
                return;
            }
        }

        // Fallback: try WMF MTEF if imagedata points to WMF
        if (imgDatas.length > 0) {
            const imgRid = getAttr(imgDatas[0], 'id');
            const imgRel = ctx.rels[imgRid];
            if (imgRel && ctx.media[imgRel.target] && /\.wmf$/i.test(imgRel.target)) {
                const mtef = MathType.extractMtefFromWmf(ctx.media[imgRel.target]);
                if (mtef) {
                    ctx.stats.mathTypeTotal++;
                    const res = MathType.decodeMtef(mtef, { useHeva: ctx.options.useHeva });
                    if (res.ok && res.latex) {
                        ctx.stats.mathTypeSuccess++;
                        tokens.push({ type: 'math_inline', value: res.latex });
                        return;
                    }
                }
            }
        }
    }

    function handleDrawingOrPict(node, tokens, ctx) {
        const blips = findAllDesc(node, 'blip');
        const imgDatas = findAllDesc(node, 'imagedata');
        const rids = [];
        for (let i = 0; i < blips.length; i++) {
            const rid = getAttr(blips[i], 'embed') || getAttr(blips[i], 'link');
            if (rid) rids.push(rid);
        }
        for (let i = 0; i < imgDatas.length; i++) {
            const rid = getAttr(imgDatas[i], 'id');
            if (rid) rids.push(rid);
        }

        for (let i = 0; i < rids.length; i++) {
            const rel = ctx.rels[rids[i]];
            if (!rel || !ctx.media[rel.target]) continue;
            const bytes = ctx.media[rel.target];
            const ext = (rel.target.split('.').pop() || 'png').toLowerCase();
            // Check if WMF actually holds a MathType equation
            if (ext === 'wmf') {
                const mtef = MathType.extractMtefFromWmf(bytes);
                if (mtef) {
                    ctx.stats.mathTypeTotal++;
                    const res = MathType.decodeMtef(mtef, { useHeva: ctx.options.useHeva });
                    if (res.ok && res.latex) {
                        ctx.stats.mathTypeSuccess++;
                        tokens.push({ type: 'math_inline', value: res.latex });
                        continue;
                    }
                }
            }
            const imgNum = ctx.images.length + 1;
            const name = 'hinh_' + imgNum + '.' + ext;
            const mime = guessMime(rel.target);
            const displayUrl = createImageDisplayUrl(bytes, mime);
            ctx.images.push({
                name: name,
                path: 'images/' + name,
                mime: mime,
                bytes: bytes,
                dataUrl: displayUrl,
                isWmf: ext === 'wmf' || ext === 'emf'
            });
            ctx.stats.imageCount++;
            tokens.push({ type: 'image', name: name });
        }
    }

    function extractTable(tblNode, ctx) {
        const rows = [];
        const trs = elementChildren(tblNode).filter(function (c) { return localName(c) === 'tr'; });
        for (let r = 0; r < trs.length; r++) {
            const cells = [];
            const tcs = elementChildren(trs[r]).filter(function (c) { return localName(c) === 'tc'; });
            for (let c = 0; c < tcs.length; c++) {
                const pNodes = elementChildren(tcs[c]).filter(function (n) { return localName(n) === 'p'; });
                const paras = pNodes.map(function (p) { return extractParagraph(p, ctx); });
                cells.push({
                    paragraphs: paras,
                    raw: paras.map(function (p) { return p.raw.trim(); }).filter(Boolean).join('\n'),
                    latex: paras.map(function (p) { return p.latex.trim(); }).filter(Boolean).join(' \\\\ '),
                    hasAnswerSignal: paras.some(function (p) { return p.hasAnswerSignal; }),
                    markedText: paras.map(function (p) { return p.markedText; }).filter(Boolean).join(' ')
                });
            }
            if (cells.length > 0) rows.push(cells);
        }
        return { kind: 'table', rows: rows };
    }

    function isOptionGridTable(tbl) {
        const flat = [];
        for (let r = 0; r < tbl.rows.length; r++) {
            for (let c = 0; c < tbl.rows[r].length; c++) {
                const txt = tbl.rows[r][c].raw.trim();
                if (txt) flat.push(txt);
            }
        }
        if (flat.length < 2 || flat.length > 4) return false;
        const mcMatches = flat.filter(function (t) { return /^[A-D]\s*[.):]\s*/.test(t); }).length;
        const tfMatches = flat.filter(function (t) { return /^[a-d]\s*[.):]\s*/.test(t); }).length;
        return mcMatches >= 2 || tfMatches >= 2;
    }

    function parseAnswerKeyTable(tbl) {
        if (!tbl.rows || tbl.rows.length < 2) return null;
        const map = {};
        let hits = 0;
        for (let r = 0; r + 1 < tbl.rows.length; r += 2) {
            const rowQ = tbl.rows[r];
            const rowA = tbl.rows[r + 1];
            const len = Math.min(rowQ.length, rowA.length);
            for (let c = 0; c < len; c++) {
                const qText = rowQ[c].raw.replace(/[^\d]/g, '');
                const aText = rowA[c].raw.trim().toUpperCase();
                if (/^\d+$/.test(qText) && /^[A-D]$/.test(aText)) {
                    map[parseInt(qText, 10)] = aText;
                    hits++;
                }
            }
        }
        return hits >= 3 ? map : null;
    }

    function tableToLatex(tbl) {
        if (!tbl.rows || !tbl.rows.length) return '';
        const colCount = Math.max.apply(null, tbl.rows.map(function (r) { return r.length; }));
        if (colCount <= 0) return '';
        const colSpec = '|' + new Array(colCount).fill('c').join('|') + '|';
        const body = tbl.rows.map(function (row) {
            const padded = [];
            for (let i = 0; i < colCount; i++) {
                padded.push(row[i] ? row[i].latex.trim() : '');
            }
            return padded.join(' & ') + ' \\\\ \\hline';
        }).join('\n    ');
        return '\\begin{center}\n\\begin{tabular}{' + colSpec + '}\n    \\hline\n    ' + body + '\n\\end{tabular}\n\\end{center}';
    }

    function splitInlineOptions(lineObj, isTF) {
        const text = lineObj.latex.trim();
        const re = isTF
            ? /(?:^|[\t\s]{2,}|\s(?=[a-d]\)\s))([a-d])\s*[.)]\s+/g
            : /(?:^|[\t\s]{2,}|\s(?=[A-D]\.\s))([A-D])\s*[.:)]\s*/g;
        const matches = [];
        let m;
        while ((m = re.exec(text)) !== null) {
            matches.push({ label: m[1], start: m.index, contentStart: m.index + m[0].length });
        }
        if (matches.length < 2) return null;
        const out = [];
        for (let i = 0; i < matches.length; i++) {
            const end = i + 1 < matches.length ? matches[i + 1].start : text.length;
            const content = text.slice(matches[i].contentStart, end).trim();
            const label = matches[i].label;
            // Check if this specific option was marked in tokens
            let isCorrect = false;
            if (lineObj.markedText) {
                const mk = lineObj.markedText;
                if (new RegExp('(?:^|\\s)' + label + '\\s*[.):]', 'i').test(mk)) {
                    isCorrect = true;
                }
            }
            out.push({ label: label, text: content, isCorrect: isCorrect });
        }
        return out;
    }

    function detectSectionMode(text) {
        const up = String(text || '').toUpperCase();
        if (/PHẦN\s*(II|2)\b|ĐÚNG\s*[/\-–]?\s*SAI/i.test(up)) return 'tf';
        if (/PHẦN\s*(III|3)\b|TRẢ\s*LỜI\s*NGẮN/i.test(up)) return 'short';
        if (/PHẦN\s*(IV|4)\b|TỰ\s*LUẬN/i.test(up)) return 'essay';
        if (/PHẦN\s*(I|1)\b|TRẮC\s*NGHIỆM/i.test(up)) return 'mc';
        return '';
    }

    function isQuestionLayoutTable(tbl) {
        if (!tbl.rows || !tbl.rows.length) return false;
        let hasQuestionHeader = false;
        for (let r = 0; r < tbl.rows.length; r++) {
            for (let c = 0; c < tbl.rows[r].length; c++) {
                const raw = tbl.rows[r][c].raw.trim();
                if (/^(?:Câu|Bài)\s+\d+\s*(?:\([^)]*\))?\s*[.:]/im.test(raw)) {
                    hasQuestionHeader = true;
                    break;
                }
            }
            if (hasQuestionHeader) break;
        }
        return hasQuestionHeader;
    }

    function parseExamStructure(blocks, options) {
        const opts = Object.assign({
            mode: 'dethi',
            choiceCols: 'auto',
            useHeva: true,
            essayEnv: 'bt',
            school: 'TRƯỜNG THCS TRẦN PHÚ',
            examTitle: 'ĐỀ KIỂM TRA TOÁN THCS',
            subject: 'Môn: Toán',
            duration: 'Thời gian làm bài: 90 phút',
            examCode: '101',
            showExamCode: true
        }, options || {});

        const answerKeyMap = {};
        const lines = [];

        // Flatten blocks into logical lines while detecting option tables & answer key tables
        for (let i = 0; i < blocks.length; i++) {
            const b = blocks[i];
            if (b.kind === 'paragraph') {
                const trimmed = b.latex.trim();
                if (!trimmed) continue;
                // Split multi-line paragraphs (shift+enter)
                const parts = trimmed.split(/\n+/);
                for (let k = 0; k < parts.length; k++) {
                    const pStr = parts[k].trim();
                    if (!pStr) continue;
                    lines.push({
                        latex: pStr,
                        raw: b.raw.trim(),
                        hasAnswerSignal: k === 0 ? b.hasAnswerSignal : false,
                        markedText: k === 0 ? b.markedText : ''
                    });
                }
            } else if (b.kind === 'table') {
                const keyMap = parseAnswerKeyTable(b);
                if (keyMap) {
                    Object.assign(answerKeyMap, keyMap);
                    continue;
                }
                if (isOptionGridTable(b) || isQuestionLayoutTable(b)) {
                    for (let r = 0; r < b.rows.length; r++) {
                        for (let c = 0; c < b.rows[r].length; c++) {
                            const cell = b.rows[r][c];
                            const cellParas = Array.isArray(cell.paragraphs) && cell.paragraphs.length
                                ? cell.paragraphs
                                : [{ latex: cell.latex, raw: cell.raw, hasAnswerSignal: cell.hasAnswerSignal, markedText: cell.markedText }];
                            for (let pi = 0; pi < cellParas.length; pi++) {
                                const cp = cellParas[pi];
                                const trimmed = (cp.latex || '').trim();
                                if (!trimmed) continue;
                                const subParts = trimmed.split(/\n+/);
                                for (let sp = 0; sp < subParts.length; sp++) {
                                    const part = subParts[sp].trim();
                                    if (!part) continue;
                                    lines.push({
                                        latex: part,
                                        raw: (cp.raw || '').trim(),
                                        hasAnswerSignal: sp === 0 ? !!cp.hasAnswerSignal : false,
                                        markedText: sp === 0 ? (cp.markedText || '') : ''
                                    });
                                }
                            }
                        }
                    }
                    continue;
                }
                // Skip header table if it appears before first question and looks like school/exam banner
                const flatText = b.rows.map(function (r) { return r.map(function (c) { return c.raw; }).join(' '); }).join(' ');
                if (lines.length < 3 && /TRƯỜNG|SỞ\s*GD|PHÒNG\s*GD|ĐỀ\s*KIỂM\s*TRA|ĐỀ\s*THI/i.test(flatText)) {
                    continue;
                }
                const tblTex = tableToLatex(b);
                if (tblTex) {
                    lines.push({ latex: tblTex, raw: flatText, hasAnswerSignal: false, markedText: '', isTable: true });
                }
            }
        }

        // Parse inline answer key lines like "1A 2C 3D 4B" or "1.A  2.B"
        const filteredLines = [];
        for (let i = 0; i < lines.length; i++) {
            const line = lines[i];
            const pairMatches = [...line.raw.matchAll(/\b(\d{1,2})\s*[.:-]?\s*([A-D])\b/g)];
            if (pairMatches.length >= 4 && !/^Câu\s+\d+/i.test(line.raw)) {
                for (let j = 0; j < pairMatches.length; j++) {
                    answerKeyMap[parseInt(pairMatches[j][1], 10)] = pairMatches[j][2].toUpperCase();
                }
                continue;
            }
            filteredLines.push(line);
        }

        const sections = [];
        let currentSection = { title: '', mode: 'mc', questions: [] };
        let currentQ = null;
        let inSolution = false;

        function pushQuestion() {
            if (!currentQ) return;
            finalizeQuestion(currentQ, currentSection.mode, answerKeyMap);
            currentSection.questions.push(currentQ);
            currentQ = null;
            inSolution = false;
        }

        for (let i = 0; i < filteredLines.length; i++) {
            const line = filteredLines[i];
            const txt = line.latex.trim();
            if (!txt) continue;

            // Detect section header (supports "PHẦN I...", "I. PHẦN TRẮC NGHIỆM", "II. PHẦN TỰ LUẬN", "A. TRẮC NGHIỆM", "B. TỰ LUẬN"...)
            if (/^(?:PHẦN\s+(?:[IVX1-4A-D]+|TRẮC\s*NGHIỆM|TỰ\s*LUẬN|ĐÚNG|TRẢ\s*LỜI)|[IVX1-4A-D]+\s*[.:)]\s*(?:PHẦN\s+)?(?:TRẮC\s*NGHIỆM|TỰ\s*LUẬN|ĐÚNG\s*[/\-–]?\s*SAI|TRẢ\s*LỜI\s*NGẮN))/i.test(txt)) {
                pushQuestion();
                if (currentSection.questions.length > 0 || currentSection.title) {
                    sections.push(currentSection);
                }
                const detectedMode = detectSectionMode(txt) || 'mc';
                currentSection = { title: txt, mode: detectedMode, questions: [] };
                continue;
            }

            // Skip exam footer lines like "--- HẾT ---" or "Cán bộ coi thi không giải thích gì thêm"
            if (/^[-–—\s]*(?:HẾT|---+\s*HẾT\s*---+)[\s\-–—.]*$/i.test(txt) || /giám\s*thị|cán\s*bộ\s*coi\s*thi.*không\s*giải\s*thích/i.test(txt)) {
                continue;
            }

            // Detect new question: Câu 1. / Câu 1: / Bài 1. / Bài 1:
            const qMatch = txt.match(/^(Câu|Bài)\s+(\d+)\s*(?:\([^)]*\))?\s*[.:]\s*([\s\S]*)$/i);
            if (qMatch) {
                pushQuestion();
                const qKind = qMatch[1].toLowerCase();
                const qNum = parseInt(qMatch[2], 10);
                const qBody = qMatch[3].trim();
                currentQ = {
                    num: qNum,
                    prefix: qKind === 'bài' ? 'Bài' : 'Câu',
                    stemLines: qBody ? [qBody] : [],
                    options: [],
                    tfOptions: [],
                    shortAns: '',
                    solutionLines: []
                };
                inSolution = false;
                continue;
            }

            if (!currentQ) continue;

            // Detect solution start
            const solMatch = txt.match(/^(?:Lời\s*giải|Hướng\s*dẫn\s*(?:giải|chấm)|Đáp\s*án)\s*[.:]?\s*([\s\S]*)$/i);
            if (solMatch) {
                inSolution = true;
                if (solMatch[1].trim()) currentQ.solutionLines.push(solMatch[1].trim());
                continue;
            }

            if (inSolution) {
                currentQ.solutionLines.push(txt);
                continue;
            }

            // Detect short answer line
            const shortMatch = txt.match(/^(?:Đáp\s*số|Trả\s*lời|Kết\s*quả)\s*[.:]\s*([\s\S]+)$/i);
            if (shortMatch && (currentSection.mode === 'short' || currentQ.options.length === 0)) {
                currentQ.shortAns = shortMatch[1].trim();
                continue;
            }

            // Detect multiple-choice options (A. B. C. D.)
            if (currentSection.mode !== 'essay' && currentSection.mode !== 'tf') {
                const inlineOpts = splitInlineOptions(line, false);
                if (inlineOpts && inlineOpts.length >= 2) {
                    for (let k = 0; k < inlineOpts.length; k++) {
                        currentQ.options.push(inlineOpts[k]);
                    }
                    continue;
                }
                const singleOpt = txt.match(/^([A-D])\s*[.:)]\s*([\s\S]+)$/);
                if (singleOpt && currentQ.options.length < 4) {
                    currentQ.options.push({
                        label: singleOpt[1],
                        text: singleOpt[2].trim(),
                        isCorrect: !!line.hasAnswerSignal
                    });
                    continue;
                }
            }

            // Detect True/False options (a) b) c) d))
            if (currentSection.mode === 'tf') {
                const inlineTF = splitInlineOptions(line, true);
                if (inlineTF && inlineTF.length >= 2) {
                    for (let k = 0; k < inlineTF.length; k++) {
                        currentQ.tfOptions.push(inlineTF[k]);
                    }
                    continue;
                }
                const singleTF = txt.match(/^([a-d])\s*[.)]\s*([\s\S]+)$/);
                if (singleTF && currentQ.tfOptions.length < 4) {
                    currentQ.tfOptions.push({
                        label: singleTF[1],
                        text: singleTF[2].trim(),
                        isCorrect: !!line.hasAnswerSignal
                    });
                    continue;
                }
            }

            // Otherwise append to stem
            currentQ.stemLines.push(txt);
        }

        pushQuestion();
        if (currentSection.questions.length > 0 || currentSection.title) {
            sections.push(currentSection);
        }

        return {
            sections: sections,
            answerKeyMap: answerKeyMap,
            options: opts
        };
    }

    function finalizeQuestion(q, sectionMode, answerKeyMap) {
        // Check solution text for "Chọn A" / "Đáp án B"
        const solAll = q.solutionLines.join(' ');
        const solPick = solAll.match(/(?:Chọn|Đáp\s*án)\s*[:.]?\s*([A-D])\b/i);
        const keyLetter = answerKeyMap[q.num] || (solPick ? solPick[1].toUpperCase() : '');

        if (q.options.length >= 2) {
            q.type = 'mc';
            const alreadyHasTrue = q.options.some(function (o) { return o.isCorrect; });
            if (!alreadyHasTrue && keyLetter) {
                for (let i = 0; i < q.options.length; i++) {
                    if (q.options[i].label.toUpperCase() === keyLetter) {
                        q.options[i].isCorrect = true;
                        break;
                    }
                }
            }
        } else if (q.tfOptions.length >= 2) {
            q.type = 'tf';
        } else if (sectionMode === 'short' || q.shortAns) {
            q.type = 'short';
        } else {
            q.type = 'essay';
        }
    }

    function chooseChoiceCommand(options, choiceCols) {
        if (choiceCols === '4') return '\\choice';
        if (choiceCols === '2') return '\\choice[2]';
        if (choiceCols === '1') return '\\choice[1]';
        const maxLen = Math.max.apply(null, options.map(function (o) { return o.text.length; }));
        if (maxLen <= 22) return '\\choice';
        if (maxLen <= 58) return '\\choice[2]';
        return '\\choice[1]';
    }

    function formatEssayBody(stemLines) {
        const subItems = [];
        const intro = [];
        let hasSub = false;
        for (let i = 0; i < stemLines.length; i++) {
            const line = stemLines[i];
            const m = line.match(/^([a-z])\)\s*([\s\S]+)$/);
            if (m) {
                hasSub = true;
                subItems.push(m[2].trim());
            } else if (!hasSub) {
                intro.push(line);
            } else {
                subItems[subItems.length - 1] += '\n        ' + line;
            }
        }
        if (!hasSub) return stemLines.join('\n    ');
        const out = [];
        if (intro.length) out.push(intro.join('\n    '));
        out.push('\\begin{enumerate}[a)]');
        for (let i = 0; i < subItems.length; i++) {
            out.push('        \\item ' + subItems[i]);
        }
        out.push('    \\end{enumerate}');
        return out.join('\n    ');
    }

    function generateExTestLatex(parsed) {
        const opts = parsed.options;
        const modeOpt = opts.mode === 'loigiai' ? 'loigiai' : (opts.mode === 'solcolor' ? 'solcolor' : 'dethi');
        const lines = [];

        lines.push('\\documentclass[12pt,a4paper]{article}');
        lines.push('\\usepackage[utf8]{vietnam}');
        lines.push('\\usepackage{amsmath,amssymb,amsfonts}');
        lines.push('\\usepackage{graphicx}');
        lines.push('\\usepackage{enumerate}');
        lines.push('\\usepackage[' + modeOpt + ']{ex_test}');
        lines.push('\\usepackage[top=1.5cm, bottom=1.5cm, left=1.8cm, right=1.5cm]{geometry}');
        lines.push('\\newcommand{\\heva}[1]{\\left\\{\\begin{aligned}#1\\end{aligned}\\right.}');
        lines.push('\\newcommand{\\hoac}[1]{\\left[\\begin{aligned}#1\\end{aligned}\\right.}');
        lines.push('\\providecommand{\\wideparen}[1]{\\overset{\\frown}{#1}}');
        lines.push('');
        lines.push('\\begin{document}');
        lines.push('% === TIÊU ĐỀ ĐỀ THI ===');
        lines.push('\\noindent');
        lines.push('\\begin{minipage}[t]{0.44\\textwidth}');
        lines.push('    \\centering');
        lines.push('    \\textbf{' + escapeLatexText(opts.school) + '}\\\\');
        lines.push('    \\rule{3.5cm}{0.4pt}');
        lines.push('\\end{minipage}');
        lines.push('\\hfill');
        lines.push('\\begin{minipage}[t]{0.52\\textwidth}');
        lines.push('    \\centering');
        lines.push('    \\textbf{' + escapeLatexText(opts.examTitle) + '}\\\\');
        lines.push('    \\textbf{' + escapeLatexText(opts.subject) + '} --- \\textit{' + escapeLatexText(opts.duration) + '}\\\\');
        if (opts.showExamCode !== false && opts.examCode) {
            lines.push('    \\fbox{\\textbf{Mã đề: ' + escapeLatexText(opts.examCode) + '}}');
        }
        lines.push('\\end{minipage}');
        lines.push('\\vspace{0.5cm}');
        lines.push('');

        let totalQuestions = 0;

        for (let s = 0; s < parsed.sections.length; s++) {
            const sec = parsed.sections[s];
            if (sec.title) {
                lines.push('\\noindent\\textbf{' + sec.title + '}');
                lines.push('');
            }

            for (let i = 0; i < sec.questions.length; i++) {
                const q = sec.questions[i];
                totalQuestions++;
                const env = (q.type === 'essay' && opts.essayEnv === 'bt') ? 'bt' : 'ex';
                lines.push('\\begin{' + env + '}');

                if (q.type === 'essay') {
                    lines.push('    ' + formatEssayBody(q.stemLines));
                } else {
                    lines.push('    ' + q.stemLines.join('\n    '));
                }

                if (q.type === 'mc') {
                    lines.push('    ' + chooseChoiceCommand(q.options, opts.choiceCols));
                    for (let k = 0; k < q.options.length; k++) {
                        const o = q.options[k];
                        lines.push('    {' + (o.isCorrect ? '\\True ' : '') + o.text + '}');
                    }
                } else if (q.type === 'tf') {
                    lines.push('    \\choiceTF');
                    for (let k = 0; k < q.tfOptions.length; k++) {
                        const o = q.tfOptions[k];
                        lines.push('    {' + (o.isCorrect ? '\\True ' : '') + o.text + '}');
                    }
                } else if (q.type === 'short') {
                    lines.push('    \\shortans{' + (q.shortAns || '') + '}');
                }

                if (q.solutionLines.length > 0) {
                    lines.push('    \\loigiai{');
                    lines.push('        ' + q.solutionLines.join('\n        '));
                    lines.push('    }');
                }

                lines.push('\\end{' + env + '}');
                lines.push('');
            }
        }

        lines.push('\\end{document}');
        return {
            latex: lines.join('\n'),
            totalQuestions: totalQuestions
        };
    }

    function convertDocxParts(parts, options) {
        const opts = Object.assign({ useHeva: true }, options || {});
        const doc = OMML.parseXml(parts.documentXml || '');
        const body = findAllDesc(doc, 'body')[0] || doc;
        const ctx = {
            rels: parseRelationships(parts.relsXml || ''),
            embeddings: parts.embeddings || {},
            media: parts.media || {},
            options: opts,
            images: [],
            warnings: [],
            stats: {
                ommlCount: 0,
                mathTypeTotal: 0,
                mathTypeSuccess: 0,
                imageCount: 0,
                questionCount: 0
            }
        };

        const blocks = [];
        const children = elementChildren(body);
        for (let i = 0; i < children.length; i++) {
            const name = localName(children[i]);
            if (name === 'p') {
                blocks.push(extractParagraph(children[i], ctx));
            } else if (name === 'tbl') {
                blocks.push(extractTable(children[i], ctx));
            }
        }

        const parsed = parseExamStructure(blocks, opts);
        const generated = generateExTestLatex(parsed);
        ctx.stats.questionCount = generated.totalQuestions;

        return {
            latex: generated.latex,
            images: ctx.images,
            warnings: ctx.warnings,
            stats: ctx.stats,
            parsed: parsed
        };
    }

    function yieldToUi() {
        return new Promise(function (resolve) { setTimeout(resolve, 0); });
    }

    async function convertDocxPartsAsync(parts, options, onProgress) {
        const opts = Object.assign({ useHeva: true }, options || {});
        const report = typeof onProgress === 'function' ? onProgress : function () {};
        report(42, 'Đang phân tích cấu trúc XML tài liệu Word...');
        await yieldToUi();

        const doc = OMML.parseXml(parts.documentXml || '');
        const body = findAllDesc(doc, 'body')[0] || doc;
        const ctx = {
            rels: parseRelationships(parts.relsXml || ''),
            embeddings: parts.embeddings || {},
            media: parts.media || {},
            options: opts,
            images: [],
            warnings: [],
            stats: {
                ommlCount: 0,
                mathTypeTotal: 0,
                mathTypeSuccess: 0,
                imageCount: 0,
                questionCount: 0
            }
        };

        const blocks = [];
        const children = elementChildren(body);
        const total = Math.max(1, children.length);
        const CHUNK = 35;

        for (let i = 0; i < children.length; i++) {
            const name = localName(children[i]);
            if (name === 'p') {
                blocks.push(extractParagraph(children[i], ctx));
            } else if (name === 'tbl') {
                blocks.push(extractTable(children[i], ctx));
            }
            if ((i + 1) % CHUNK === 0 || i === children.length - 1) {
                const pct = 45 + Math.round(((i + 1) / total) * 33);
                report(pct, 'Đang biên dịch đoạn & công thức (' + (i + 1) + '/' + total + ')...');
                await yieldToUi();
            }
        }

        report(82, 'Đang phân loại câu hỏi & sinh mã LaTeX ex_test...');
        await yieldToUi();

        const parsed = parseExamStructure(blocks, opts);
        const generated = generateExTestLatex(parsed);
        ctx.stats.questionCount = generated.totalQuestions;

        return {
            latex: generated.latex,
            images: ctx.images,
            warnings: ctx.warnings,
            stats: ctx.stats,
            parsed: parsed
        };
    }

    async function convertDocxFile(fileOrBuffer, options, JSZipLib, onProgress) {
        const JSZipImpl = JSZipLib || (typeof JSZip !== 'undefined' ? JSZip : null);
        if (!JSZipImpl) {
            throw new Error('Thiếu thư viện JSZip để giải nén tệp .docx.');
        }
        const report = typeof onProgress === 'function' ? onProgress : function () {};
        report(10, 'Đang giải nén tệp .docx...');
        const zip = await JSZipImpl.loadAsync(fileOrBuffer);
        const docEntry = zip.file('word/document.xml');
        if (!docEntry) {
            throw new Error('Tệp .docx không hợp lệ (thiếu word/document.xml).');
        }
        report(20, 'Đang đọc nội dung chính word/document.xml...');
        const relsEntry = zip.file('word/_rels/document.xml.rels');
        const [documentXml, relsXml] = await Promise.all([
            docEntry.async('text'),
            relsEntry ? relsEntry.async('text') : Promise.resolve('')
        ]);

        const embeddings = {};
        const media = {};
        const fileNames = Object.keys(zip.files);
        const assetNames = fileNames.filter(function (f) {
            return !zip.files[f].dir && (f.startsWith('word/embeddings/') || f.startsWith('word/media/'));
        });
        if (assetNames.length > 0) {
            let doneAssets = 0;
            report(25, 'Đang trích xuất 0/' + assetNames.length + ' công thức MathType & hình ảnh...');
            await Promise.all(assetNames.map(function (fname) {
                return zip.files[fname].async('uint8array').then(function (u8) {
                    if (fname.startsWith('word/embeddings/')) embeddings[fname] = u8;
                    else media[fname] = u8;
                    doneAssets++;
                    if (doneAssets === assetNames.length || doneAssets % 10 === 0) {
                        const pct = 25 + Math.round((doneAssets / assetNames.length) * 15);
                        report(pct, 'Đang trích xuất ' + doneAssets + '/' + assetNames.length + ' công thức MathType & hình ảnh...');
                    }
                });
            }));
        }

        return convertDocxPartsAsync({
            documentXml: documentXml,
            relsXml: relsXml,
            embeddings: embeddings,
            media: media
        }, options, report);
    }

    return {
        convertDocxFile: convertDocxFile,
        convertDocxParts: convertDocxParts,
        parseExamStructure: parseExamStructure,
        generateExTestLatex: generateExTestLatex,
        escapeLatexText: escapeLatexText
    };
});
