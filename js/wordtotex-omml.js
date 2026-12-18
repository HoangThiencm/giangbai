(function (root, factory) {
    if (typeof module === 'object' && module.exports) {
        module.exports = factory();
    } else {
        root.WordToTexOMML = factory();
    }
})(typeof self !== 'undefined' ? self : this, function () {
    'use strict';

    const UNICODE_TO_LATEX = {
        '\u00B1': '\\pm ',
        '\u2213': '\\mp ',
        '\u00D7': '\\times ',
        '\u00F7': '\\div ',
        '\u00B7': '\\cdot ',
        '\u22C5': '\\cdot ',
        '\u2219': '\\cdot ',
        '\u2264': '\\le ',
        '\u2A7D': '\\le ',
        '\u2265': '\\ge ',
        '\u2A7E': '\\ge ',
        '\u2260': '\\ne ',
        '\u2248': '\\approx ',
        '\u2261': '\\equiv ',
        '\u223C': '\\sim ',
        '\u2245': '\\cong ',
        '\u2208': '\\in ',
        '\u2209': '\\notin ',
        '\u2282': '\\subset ',
        '\u2286': '\\subseteq ',
        '\u2283': '\\supset ',
        '\u2287': '\\supseteq ',
        '\u222A': '\\cup ',
        '\u2229': '\\cap ',
        '\u2205': '\\varnothing ',
        '\u221E': '\\infty ',
        '\u00B0': '^\\circ ',
        '\u25B3': '\\triangle ',
        '\u2206': '\\triangle ',
        '\u22A5': '\\perp ',
        '\u2225': '\\parallel ',
        '\u2220': '\\angle ',
        '\u2221': '\\measuredangle ',
        '\u21D2': '\\Rightarrow ',
        '\u21D4': '\\Leftrightarrow ',
        '\u21D0': '\\Leftarrow ',
        '\u2192': '\\to ',
        '\u2190': '\\leftarrow ',
        '\u2194': '\\leftrightarrow ',
        '\u2200': '\\forall ',
        '\u2203': '\\exists ',
        '\u2204': '\\nexists ',
        '\u2026': '\\ldots ',
        '\u22EF': '\\cdots ',
        '\u22EE': '\\vdots ',
        '\u22F1': '\\ddots ',
        '\u2212': '-',
        '\u2013': '-',
        '\u2014': '-',
        '\u2032': "'",
        '\u2033': "''",
        '\u2034': "'''",
        '\u221A': '\\sqrt ',
        '\u2234': '\\therefore ',
        '\u2235': '\\because ',
        '\u221D': '\\propto ',
        '\u2202': '\\partial ',
        '\u2207': '\\nabla ',
        '\u03B1': '\\alpha ',
        '\u03B2': '\\beta ',
        '\u03B3': '\\gamma ',
        '\u03B4': '\\delta ',
        '\u03B5': '\\varepsilon ',
        '\u03F5': '\\epsilon ',
        '\u03B6': '\\zeta ',
        '\u03B7': '\\eta ',
        '\u03B8': '\\theta ',
        '\u03B9': '\\iota ',
        '\u03BA': '\\kappa ',
        '\u03BB': '\\lambda ',
        '\u03BC': '\\mu ',
        '\u03BD': '\\nu ',
        '\u03BE': '\\xi ',
        '\u03C0': '\\pi ',
        '\u03C1': '\\rho ',
        '\u03C3': '\\sigma ',
        '\u03C4': '\\tau ',
        '\u03C5': '\\upsilon ',
        '\u03C6': '\\varphi ',
        '\u03D5': '\\phi ',
        '\u03C7': '\\chi ',
        '\u03C8': '\\psi ',
        '\u03C9': '\\omega ',
        '\u0393': '\\Gamma ',
        '\u0394': '\\Delta ',
        '\u0398': '\\Theta ',
        '\u039B': '\\Lambda ',
        '\u039E': '\\Xi ',
        '\u03A0': '\\Pi ',
        '\u03A3': '\\Sigma ',
        '\u03A6': '\\Phi ',
        '\u03A8': '\\Psi ',
        '\u03A9': '\\Omega ',
        '\u211D': '\\mathbb{R}',
        '\u2124': '\\mathbb{Z}',
        '\u2115': '\\mathbb{N}',
        '\u211A': '\\mathbb{Q}',
        '\u2102': '\\mathbb{C}',
        '\u27E8': '\\langle ',
        '\u27E9': '\\rangle ',
        '\u2308': '\\lceil ',
        '\u2309': '\\rceil ',
        '\u230A': '\\lfloor ',
        '\u230B': '\\rfloor ',
        '\u2223': '\\mid ',
        '\u2224': '\\nmid ',
        '\u00A0': ' ',
        '\u200B': '',
        '\u2061': ''
    };

    const KNOWN_FUNCTIONS = new Set([
        'sin', 'cos', 'tan', 'cot', 'sec', 'csc',
        'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh',
        'log', 'ln', 'lg', 'exp', 'lim', 'max', 'min', 'sup', 'inf', 'det', 'gcd', 'lcm'
    ]);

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
            const c = node.childNodes[i];
            if (c && c.nodeType === 1) out.push(c);
        }
        return out;
    }

    function findChild(node, name) {
        const children = elementChildren(node);
        for (let i = 0; i < children.length; i++) {
            if (localName(children[i]) === name) return children[i];
        }
        return null;
    }

    function findChildren(node, name) {
        return elementChildren(node).filter(function (c) {
            return localName(c) === name;
        });
    }

    function getAttr(node, name) {
        if (!node) return '';
        if (typeof node.getAttribute === 'function') {
            const v1 = node.getAttribute('m:' + name);
            if (v1 !== null && v1 !== undefined) return v1;
            const v2 = node.getAttribute('w:' + name);
            if (v2 !== null && v2 !== undefined) return v2;
            const v3 = node.getAttribute(name);
            if (v3 !== null && v3 !== undefined) return v3;
        }
        if (node.attributes) {
            for (let i = 0; i < node.attributes.length; i++) {
                const attr = node.attributes[i];
                const aname = String(attr.name || '');
                if (aname === name || aname.endsWith(':' + name)) {
                    return attr.value || '';
                }
            }
        }
        return '';
    }

    function getPropVal(prNode, childName, fallback) {
        if (!prNode) return fallback;
        const c = findChild(prNode, childName);
        if (!c) return fallback;
        const val = getAttr(c, 'val');
        return val !== '' ? val : fallback;
    }

    function hasProp(prNode, childName) {
        if (!prNode) return false;
        const c = findChild(prNode, childName);
        if (!c) return false;
        const val = getAttr(c, 'val');
        if (val === '0' || val === 'false' || val === 'off') return false;
        return true;
    }

    function decodeXmlEntities(str) {
        return String(str || '')
            .replace(/&lt;/g, '<')
            .replace(/&gt;/g, '>')
            .replace(/&quot;/g, '"')
            .replace(/&apos;/g, "'")
            .replace(/&#x([0-9a-fA-F]+);/g, function (_, hex) {
                return String.fromCodePoint(parseInt(hex, 16));
            })
            .replace(/&#(\d+);/g, function (_, dec) {
                return String.fromCodePoint(parseInt(dec, 10));
            })
            .replace(/&amp;/g, '&');
    }

    // Minimal zero-dependency XML parser for Node.js environments without DOMParser
    function parseXmlLightweight(xmlStr) {
        const root = { nodeType: 9, nodeName: '#document', localName: '#document', childNodes: [], attributes: [] };
        const stack = [root];
        const re = /<!--[\s\S]*?-->|<\?[\s\S]*?\?>|<!\[CDATA\[([\s\S]*?)\]\]>|<\/([A-Za-z_][\w:.-]*)\s*>|<([A-Za-z_][\w:.-]*)((?:\s+[^<>]*?)?)(\/?)\s*>|([^<]+)/g;
        let m;
        while ((m = re.exec(xmlStr)) !== null) {
            const parent = stack[stack.length - 1];
            if (m[1] !== undefined) {
                parent.childNodes.push({ nodeType: 3, nodeName: '#text', textContent: m[1] });
            } else if (m[2] !== undefined) {
                if (stack.length > 1) stack.pop();
            } else if (m[3] !== undefined) {
                const tagName = m[3];
                const attrStr = m[4] || '';
                const selfClose = m[5] === '/';
                const attrs = [];
                const attrRe = /([A-Za-z_][\w:.-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
                let am;
                while ((am = attrRe.exec(attrStr)) !== null) {
                    attrs.push({ name: am[1], value: decodeXmlEntities(am[2] !== undefined ? am[2] : am[3]) });
                }
                const idx = tagName.indexOf(':');
                const el = {
                    nodeType: 1,
                    nodeName: tagName,
                    tagName: tagName,
                    localName: idx >= 0 ? tagName.slice(idx + 1) : tagName,
                    attributes: attrs,
                    childNodes: [],
                    getAttribute: function (n) {
                        for (let i = 0; i < this.attributes.length; i++) {
                            if (this.attributes[i].name === n) return this.attributes[i].value;
                        }
                        return null;
                    }
                };
                Object.defineProperty(el, 'textContent', {
                    get: function () {
                        return this.childNodes.map(function (ch) { return ch.textContent || ''; }).join('');
                    }
                });
                parent.childNodes.push(el);
                if (!selfClose) stack.push(el);
            } else if (m[6] !== undefined) {
                parent.childNodes.push({ nodeType: 3, nodeName: '#text', textContent: decodeXmlEntities(m[6]) });
            }
        }
        return root;
    }

    function parseXml(xmlStr) {
        if (typeof DOMParser !== 'undefined') {
            const doc = new DOMParser().parseFromString(xmlStr, 'application/xml');
            if (doc && !doc.querySelector('parsererror')) return doc;
        }
        return parseXmlLightweight(xmlStr);
    }

    function mapMathText(raw, isNormalText) {
        if (!raw) return '';
        if (isNormalText && /[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđĐ]/i.test(raw)) {
            const escaped = raw
                .replace(/\\/g, '\\textbackslash ')
                .replace(/([%&#_{}])/g, '\\$1');
            return '\\text{' + escaped + '}';
        }
        let out = '';
        for (let i = 0; i < raw.length; i++) {
            const ch = raw[i];
            if (UNICODE_TO_LATEX[ch] !== undefined) {
                out += UNICODE_TO_LATEX[ch];
            } else if (ch === '{' || ch === '}') {
                out += '\\' + ch;
            } else if (ch === '%' || ch === '#' || ch === '&') {
                out += '\\' + ch;
            } else {
                out += ch;
            }
        }
        return out;
    }

    function wrapGroup(str) {
        const s = String(str || '').trim();
        if (!s) return '{}';
        if (s.length === 1 && /^[A-Za-z0-9]$/.test(s)) return s;
        return '{' + s + '}';
    }

    function escapeDelim(ch) {
        if (!ch || ch === ' ') return '.';
        if (ch === '{') return '\\{';
        if (ch === '}') return '\\}';
        if (ch === '|') return '|';
        if (ch === '\u2225') return '\\|';
        if (ch === '\u27E8' || ch === '\u2329') return '\\langle ';
        if (ch === '\u27E9' || ch === '\u232A') return '\\rangle ';
        if (ch === '\u2308') return '\\lceil ';
        if (ch === '\u2309') return '\\rceil ';
        if (ch === '\u230A') return '\\lfloor ';
        if (ch === '\u230B') return '\\rfloor ';
        return ch;
    }

    function convertChildren(node, opts) {
        return elementChildren(node).map(function (c) {
            return convertNode(c, opts);
        }).join('');
    }

    function convertEqArrRows(eqArrNode, opts) {
        const rows = findChildren(eqArrNode, 'e').map(function (eNode) {
            return convertChildren(eNode, opts).trim();
        }).filter(Boolean);
        return rows;
    }

    function convertAccent(accNode, opts) {
        const pr = findChild(accNode, 'accPr');
        const chr = getPropVal(pr, 'chr', '\u0302');
        const body = convertChildren(findChild(accNode, 'e'), opts).trim();
        if (!body) return '';
        if (chr === '\u0302' || chr === '^' || chr === '\u2303' || chr === '\u02C6') {
            return '\\widehat{' + body + '}';
        }
        if (chr === '\u23DC' || chr === '\u2312' || chr === '\u0361' || chr === '\u2322' || chr === '\u0311') {
            return '\\wideparen{' + body + '}';
        }
        if (chr === '\u0304' || chr === '\u0305' || chr === '\u00AF' || chr === '_') {
            return '\\overline{' + body + '}';
        }
        if (chr === '\u2192' || chr === '\u20D7') {
            return body.length > 1 ? '\\overrightarrow{' + body + '}' : '\\vec{' + body + '}';
        }
        if (chr === '\u0303' || chr === '~') {
            return body.length > 1 ? '\\widetilde{' + body + '}' : '\\tilde{' + body + '}';
        }
        if (chr === '\u0307') return '\\dot{' + body + '}';
        if (chr === '\u0308') return '\\ddot{' + body + '}';
        return '\\widehat{' + body + '}';
    }

    function convertDelim(dNode, opts) {
        const pr = findChild(dNode, 'dPr');
        const hasBeg = pr && findChild(pr, 'begChr');
        const hasEnd = pr && findChild(pr, 'endChr');
        const beg = hasBeg ? getAttr(findChild(pr, 'begChr'), 'val') : '(';
        const end = hasEnd ? getAttr(findChild(pr, 'endChr'), 'val') : ')';
        const sep = getPropVal(pr, 'sepChr', '|');

        const eNodes = findChildren(dNode, 'e');

        // System of equations: { with empty endChr and eqArr or matrix inside
        if (eNodes.length === 1 && (beg === '{' || beg === '[') && (!end || end.trim() === '')) {
            const innerEqArr = findChild(eNodes[0], 'eqArr');
            const innerMatrix = findChild(eNodes[0], 'm');
            let rows = null;
            if (innerEqArr) {
                rows = convertEqArrRows(innerEqArr, opts);
            } else if (innerMatrix) {
                rows = findChildren(innerMatrix, 'mr').map(function (mr) {
                    return findChildren(mr, 'e').map(function (cell) {
                        return convertChildren(cell, opts).trim();
                    }).join(' & ');
                }).filter(Boolean);
            }
            if (rows && rows.length > 0) {
                const useHeva = opts.useHeva !== false;
                if (beg === '{') {
                    return useHeva
                        ? '\\heva{' + rows.join(' \\\\ ') + '}'
                        : '\\begin{cases} ' + rows.join(' \\\\ ') + ' \\end{cases}';
                }
                if (beg === '[') {
                    return useHeva
                        ? '\\hoac{' + rows.join(' \\\\ ') + '}'
                        : '\\left[\\begin{aligned} ' + rows.join(' \\\\ ') + ' \\end{aligned}\\right.';
                }
            }
        }

        const innerParts = eNodes.map(function (e) {
            return convertChildren(e, opts).trim();
        });
        const joined = innerParts.join(sep === '|' ? ' \\mid ' : (' ' + sep + ' '));
        const lDelim = escapeDelim(beg);
        const rDelim = escapeDelim(end);

        // Simple short parentheses don't need \left...\right unless tall
        const isTall = /\\frac|\\sqrt|\\sum|\\int|\\begin|\\heva|\\hoac/.test(joined);
        if (!isTall && beg === '(' && end === ')') {
            return '(' + joined + ')';
        }
        if (!isTall && beg === '[' && end === ']') {
            return '[' + joined + ']';
        }
        if (!isTall && beg === '|' && end === '|') {
            return '|' + joined + '|';
        }
        return '\\left' + lDelim + joined + '\\right' + rDelim;
    }

    function convertNode(node, opts) {
        if (!node) return '';
        const name = localName(node);

        switch (name) {
            case 'oMathPara': {
                const maths = findChildren(node, 'oMath');
                if (maths.length === 0) return convertChildren(node, opts);
                return maths.map(function (m) { return convertNode(m, opts).trim(); }).filter(Boolean).join(' \\\\ ');
            }
            case 'oMath':
            case 'e':
            case 'box':
            case 'borderBox':
            case 'phant':
                return convertChildren(node, opts);

            case 'r': {
                const rPr = findChild(node, 'rPr');
                const isNor = hasProp(rPr, 'nor');
                const texts = findChildren(node, 't').map(function (t) { return t.textContent || ''; }).join('');
                return mapMathText(texts, isNor);
            }
            case 't':
                return mapMathText(node.textContent || '', false);

            case 'f': {
                const pr = findChild(node, 'fPr');
                const fType = getPropVal(pr, 'type', 'bar');
                const num = convertChildren(findChild(node, 'num'), opts).trim();
                const den = convertChildren(findChild(node, 'den'), opts).trim();
                if (fType === 'noBar') return '\\binom{' + num + '}{' + den + '}';
                if (fType === 'lin') return num + '/' + den;
                return '\\frac{' + num + '}{' + den + '}';
            }

            case 'rad': {
                const pr = findChild(node, 'radPr');
                const degHide = hasProp(pr, 'degHide');
                const deg = degHide ? '' : convertChildren(findChild(node, 'deg'), opts).trim();
                const body = convertChildren(findChild(node, 'e'), opts).trim();
                return deg ? '\\sqrt[' + deg + ']{' + body + '}' : '\\sqrt{' + body + '}';
            }

            case 'sSup': {
                const base = convertChildren(findChild(node, 'e'), opts).trim();
                const sup = convertChildren(findChild(node, 'sup'), opts).trim();
                return base + '^' + wrapGroup(sup);
            }

            case 'sSub': {
                const base = convertChildren(findChild(node, 'e'), opts).trim();
                const sub = convertChildren(findChild(node, 'sub'), opts).trim();
                return base + '_' + wrapGroup(sub);
            }

            case 'sSubSup': {
                const base = convertChildren(findChild(node, 'e'), opts).trim();
                const sub = convertChildren(findChild(node, 'sub'), opts).trim();
                const sup = convertChildren(findChild(node, 'sup'), opts).trim();
                return base + '_' + wrapGroup(sub) + '^' + wrapGroup(sup);
            }

            case 'sPre': {
                const base = convertChildren(findChild(node, 'e'), opts).trim();
                const sub = convertChildren(findChild(node, 'sub'), opts).trim();
                const sup = convertChildren(findChild(node, 'sup'), opts).trim();
                return '{}' + (sub ? '_' + wrapGroup(sub) : '') + (sup ? '^' + wrapGroup(sup) : '') + base;
            }

            case 'd':
                return convertDelim(node, opts);

            case 'eqArr': {
                const rows = convertEqArrRows(node, opts);
                if (rows.length <= 1) return rows[0] || '';
                return '\\begin{aligned} ' + rows.join(' \\\\ ') + ' \\end{aligned}';
            }

            case 'm': {
                const rows = findChildren(node, 'mr').map(function (mr) {
                    return findChildren(mr, 'e').map(function (c) {
                        return convertChildren(c, opts).trim();
                    }).join(' & ');
                });
                return '\\begin{matrix} ' + rows.join(' \\\\ ') + ' \\end{matrix}';
            }

            case 'acc':
                return convertAccent(node, opts);

            case 'bar': {
                const pr = findChild(node, 'barPr');
                const pos = getPropVal(pr, 'pos', 'top');
                const body = convertChildren(findChild(node, 'e'), opts).trim();
                return pos === 'bot' ? '\\underline{' + body + '}' : '\\overline{' + body + '}';
            }

            case 'groupChr': {
                const pr = findChild(node, 'groupChrPr');
                const chr = getPropVal(pr, 'chr', '\u23DF');
                const pos = getPropVal(pr, 'pos', 'bot');
                const body = convertChildren(findChild(node, 'e'), opts).trim();
                if (chr === '\u23DC' || chr === '\u2312') return '\\wideparen{' + body + '}';
                if (chr === '\u2192') return '\\overrightarrow{' + body + '}';
                if (chr === '\u2190') return '\\overleftarrow{' + body + '}';
                if (pos === 'top' || chr === '\u23DE') return '\\overbrace{' + body + '}';
                return '\\underbrace{' + body + '}';
            }

            case 'func': {
                const rawName = convertChildren(findChild(node, 'fName'), opts).trim();
                const cleanName = rawName.replace(/^\\text\{(.*)\}$/, '$1').trim();
                const arg = convertChildren(findChild(node, 'e'), opts).trim();
                const fnCmd = KNOWN_FUNCTIONS.has(cleanName) ? ('\\' + cleanName + ' ') : (rawName + ' ');
                return fnCmd + arg;
            }

            case 'nary': {
                const pr = findChild(node, 'naryPr');
                const chr = getPropVal(pr, 'chr', '\u222B');
                const opMap = {
                    '\u2211': '\\sum',
                    '\u220F': '\\prod',
                    '\u222B': '\\int',
                    '\u222C': '\\iint',
                    '\u222D': '\\iiint',
                    '\u222E': '\\oint',
                    '\u22C3': '\\bigcup',
                    '\u22C2': '\\bigcap'
                };
                const op = opMap[chr] || '\\int';
                const sub = convertChildren(findChild(node, 'sub'), opts).trim();
                const sup = convertChildren(findChild(node, 'sup'), opts).trim();
                const body = convertChildren(findChild(node, 'e'), opts).trim();
                return op + (sub ? '_{' + sub + '}' : '') + (sup ? '^{' + sup + '}' : '') + ' ' + body;
            }

            case 'limLow': {
                const base = convertChildren(findChild(node, 'e'), opts).trim();
                const lim = convertChildren(findChild(node, 'lim'), opts).trim();
                if (/^\\?lim\b/.test(base)) return '\\lim_{' + lim + '}';
                return '\\underset{' + lim + '}{' + base + '}';
            }

            case 'limUpp': {
                const base = convertChildren(findChild(node, 'e'), opts).trim();
                const lim = convertChildren(findChild(node, 'lim'), opts).trim();
                return '\\overset{' + lim + '}{' + base + '}';
            }

            case 'fPr':
            case 'radPr':
            case 'dPr':
            case 'accPr':
            case 'barPr':
            case 'rPr':
            case 'mPr':
            case 'naryPr':
            case 'eqArrPr':
            case 'groupChrPr':
            case 'funcPr':
            case 'sSupPr':
            case 'sSubPr':
            case 'sSubSupPr':
            case 'ctrlPr':
                return '';

            default:
                return convertChildren(node, opts);
        }
    }

    function cleanupLatex(latex) {
        return String(latex || '')
            .replace(/\s{2,}/g, ' ')
            .replace(/\s+([,.;:)\]])/g, '$1')
            .replace(/([(\[])\s+/g, '$1')
            .replace(/\\(pm|mp|times|div|cdot|le|ge|ne|approx|equiv|in|notin|subset|cup|cap|Rightarrow|Leftrightarrow|to|perp|parallel|angle|triangle)\s*([0-9A-Za-z\\(])/g, '\\$1 $2')
            .trim();
    }

    function ommlToLatex(nodeOrXml, options) {
        const opts = Object.assign({ useHeva: true }, options || {});
        if (!nodeOrXml) return '';
        let target = nodeOrXml;
        if (typeof nodeOrXml === 'string') {
            const doc = parseXml(nodeOrXml);
            target = elementChildren(doc)[0] || doc;
        }
        return cleanupLatex(convertNode(target, opts));
    }

    return {
        ommlToLatex: ommlToLatex,
        parseXml: parseXml,
        cleanupLatex: cleanupLatex,
        UNICODE_TO_LATEX: UNICODE_TO_LATEX
    };
});
