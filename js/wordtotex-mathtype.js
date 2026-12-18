(function (root, factory) {
    if (typeof module === 'object' && module.exports) {
        module.exports = factory();
    } else {
        root.WordToTexMathType = factory();
    }
})(typeof self !== 'undefined' ? self : this, function () {
    'use strict';

    const OLE2_MAGIC = [0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1];
    const ENDOFCHAIN = 0xFFFFFFFE;
    const FREESECT = 0xFFFFFFFF;

    // MTCode (Unicode / MathType Private Use) -> LaTeX
    const MTCODE_TO_LATEX = {
        0x00B1: '\\pm ',
        0x2213: '\\mp ',
        0x00D7: '\\times ',
        0x00F7: '\\div ',
        0x00B7: '\\cdot ',
        0x22C5: '\\cdot ',
        0x2219: '\\cdot ',
        0x2212: '-',
        0x2013: '-',
        0x2264: '\\le ',
        0x2A7D: '\\le ',
        0x2265: '\\ge ',
        0x2A7E: '\\ge ',
        0x2260: '\\ne ',
        0x2248: '\\approx ',
        0x2261: '\\equiv ',
        0x223C: '\\sim ',
        0x2245: '\\cong ',
        0x2208: '\\in ',
        0x2209: '\\notin ',
        0x2282: '\\subset ',
        0x2286: '\\subseteq ',
        0x2283: '\\supset ',
        0x2287: '\\supseteq ',
        0x222A: '\\cup ',
        0x2229: '\\cap ',
        0x2205: '\\varnothing ',
        0x221E: '\\infty ',
        0x00B0: '^\\circ ',
        0x25B3: '\\triangle ',
        0x2206: '\\triangle ',
        0x22A5: '\\perp ',
        0x2225: '\\parallel ',
        0x2220: '\\angle ',
        0x2221: '\\measuredangle ',
        0x21D2: '\\Rightarrow ',
        0x21D4: '\\Leftrightarrow ',
        0x21D0: '\\Leftarrow ',
        0x2192: '\\to ',
        0x2190: '\\leftarrow ',
        0x2194: '\\leftrightarrow ',
        0x2200: '\\forall ',
        0x2203: '\\exists ',
        0x2026: '\\ldots ',
        0x22EF: '\\cdots ',
        0x22EE: '\\vdots ',
        0x22F1: '\\ddots ',
        0x2032: "'",
        0x2033: "''",
        0x2234: '\\therefore ',
        0x2235: '\\because ',
        0x221D: '\\propto ',
        0x2202: '\\partial ',
        0x2207: '\\nabla ',
        0x03B1: '\\alpha ',
        0x03B2: '\\beta ',
        0x03B3: '\\gamma ',
        0x03B4: '\\delta ',
        0x03B5: '\\varepsilon ',
        0x03B6: '\\zeta ',
        0x03B7: '\\eta ',
        0x03B8: '\\theta ',
        0x03BB: '\\lambda ',
        0x03BC: '\\mu ',
        0x03C0: '\\pi ',
        0x03C1: '\\rho ',
        0x03C3: '\\sigma ',
        0x03C4: '\\tau ',
        0x03C6: '\\varphi ',
        0x03C9: '\\omega ',
        0x0393: '\\Gamma ',
        0x0394: '\\Delta ',
        0x0398: '\\Theta ',
        0x039B: '\\Lambda ',
        0x03A0: '\\Pi ',
        0x03A3: '\\Sigma ',
        0x03A6: '\\Phi ',
        0x03A9: '\\Omega ',
        0x211D: '\\mathbb{R}',
        0x2124: '\\mathbb{Z}',
        0x2115: '\\mathbb{N}',
        0x211A: '\\mathbb{Q}',
        0x2102: '\\mathbb{C}',
        0xE90B: '\\cdot ',
        0xE90C: '\\times ',
        0xEA0B: '\\le ',
        0xEA0C: '\\ge ',
        0xEA32: '\\ne ',
        0xEA33: '\\equiv ',
        0xEA34: '\\approx ',
        0xEE04: '\\ldots ',
        0xEE05: '\\cdots ',
        0xF000: ' ',
        0xF001: '\\,',
        0xF002: '\\;',
        0xF003: '\\quad ',
        0xF004: '\\qquad '
    };

    // Adobe Symbol font 8-bit char map (common in MTEF v3)
    const SYMBOL_FONT_MAP = {
        0x22: '\\forall ',
        0x24: '\\exists ',
        0x27: '\\ni ',
        0x2A: '\\ast ',
        0x2D: '-',
        0x40: '\\cong ',
        0x44: '\\Delta ',
        0x46: '\\Phi ',
        0x47: '\\Gamma ',
        0x4C: '\\Lambda ',
        0x50: '\\Pi ',
        0x51: '\\Theta ',
        0x53: '\\Sigma ',
        0x57: '\\Omega ',
        0x5E: '\\perp ',
        0x61: '\\alpha ',
        0x62: '\\beta ',
        0x64: '\\delta ',
        0x65: '\\varepsilon ',
        0x66: '\\varphi ',
        0x67: '\\gamma ',
        0x68: '\\eta ',
        0x6A: '\\phi ',
        0x6B: '\\kappa ',
        0x6C: '\\lambda ',
        0x6D: '\\mu ',
        0x6E: '\\nu ',
        0x70: '\\pi ',
        0x71: '\\theta ',
        0x72: '\\rho ',
        0x73: '\\sigma ',
        0x74: '\\tau ',
        0x77: '\\omega ',
        0x78: '\\xi ',
        0x79: '\\psi ',
        0x7A: '\\zeta ',
        0xA2: "'",
        0xA3: '\\le ',
        0xA5: '\\infty ',
        0xAB: '\\leftrightarrow ',
        0xAC: '\\leftarrow ',
        0xAE: '\\to ',
        0xB0: '^\\circ ',
        0xB1: '\\pm ',
        0xB2: "''",
        0xB3: '\\ge ',
        0xB4: '\\times ',
        0xB5: '\\propto ',
        0xB6: '\\partial ',
        0xB7: '\\cdot ',
        0xB8: '\\div ',
        0xB9: '\\ne ',
        0xBA: '\\equiv ',
        0xBB: '\\approx ',
        0xBC: '\\ldots ',
        0xC6: '\\varnothing ',
        0xC7: '\\cap ',
        0xC8: '\\cup ',
        0xC9: '\\supset ',
        0xCA: '\\supseteq ',
        0xCC: '\\subset ',
        0xCD: '\\subseteq ',
        0xCE: '\\in ',
        0xCF: '\\notin ',
        0xD0: '\\angle ',
        0xD1: '\\nabla ',
        0xD7: '\\cdot ',
        0xDB: '\\Leftrightarrow ',
        0xDC: '\\Leftarrow ',
        0xDE: '\\Rightarrow '
    };

    function isOle2(bytes) {
        if (!bytes || bytes.length < 512) return false;
        for (let i = 0; i < OLE2_MAGIC.length; i++) {
            if (bytes[i] !== OLE2_MAGIC[i]) return false;
        }
        return true;
    }

    function readUtf16LeName(bytes, offset, byteLen) {
        let s = '';
        const end = Math.min(bytes.length, offset + Math.max(0, byteLen - 2));
        for (let i = offset; i + 1 < end; i += 2) {
            const code = bytes[i] | (bytes[i + 1] << 8);
            if (code === 0) break;
            s += String.fromCharCode(code);
        }
        return s;
    }

    function extractEquationNative(inputBytes) {
        const bytes = inputBytes instanceof Uint8Array ? inputBytes : new Uint8Array(inputBytes);
        if (!isOle2(bytes)) return null;

        const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
        const sectorShift = dv.getUint16(30, true);
        const miniSectorShift = dv.getUint16(32, true);
        const sectorSize = 1 << sectorShift;
        const miniSectorSize = 1 << miniSectorShift;
        const firstDirSector = dv.getUint32(48, true);
        const miniStreamCutoff = dv.getUint32(56, true);
        const firstMiniFatSector = dv.getUint32(60, true);
        const firstDifatSector = dv.getUint32(68, true);
        const numDifatSectors = dv.getUint32(72, true);

        function sectorOffset(secId) {
            return (secId + 1) * sectorSize;
        }

        // Collect FAT sector IDs from DIFAT
        const fatSectorIds = [];
        for (let i = 0; i < 109; i++) {
            const sid = dv.getUint32(76 + i * 4, true);
            if (sid !== FREESECT && sid !== ENDOFCHAIN) fatSectorIds.push(sid);
        }
        let difatSec = firstDifatSector;
        let difatGuard = 0;
        while (difatSec !== ENDOFCHAIN && difatSec !== FREESECT && difatGuard < numDifatSectors && difatGuard < 1024) {
            const base = sectorOffset(difatSec);
            if (base + sectorSize > bytes.length) break;
            const entriesPerSec = (sectorSize / 4) - 1;
            for (let i = 0; i < entriesPerSec; i++) {
                const sid = dv.getUint32(base + i * 4, true);
                if (sid !== FREESECT && sid !== ENDOFCHAIN) fatSectorIds.push(sid);
            }
            difatSec = dv.getUint32(base + entriesPerSec * 4, true);
            difatGuard++;
        }

        // Build FAT table
        const fat = [];
        for (let f = 0; f < fatSectorIds.length; f++) {
            const base = sectorOffset(fatSectorIds[f]);
            if (base + sectorSize > bytes.length) continue;
            for (let i = 0; i < sectorSize; i += 4) {
                fat.push(dv.getUint32(base + i, true));
            }
        }

        function readChain(startSec, maxBytes) {
            const chunks = [];
            let sec = startSec;
            let total = 0;
            const visited = new Set();
            while (sec !== ENDOFCHAIN && sec !== FREESECT && !visited.has(sec)) {
                visited.add(sec);
                const base = sectorOffset(sec);
                if (base >= bytes.length) break;
                const avail = Math.min(sectorSize, bytes.length - base);
                chunks.push(bytes.subarray(base, base + avail));
                total += avail;
                if (maxBytes && total >= maxBytes) break;
                sec = fat[sec] !== undefined ? fat[sec] : ENDOFCHAIN;
            }
            const outLen = maxBytes ? Math.min(total, maxBytes) : total;
            const out = new Uint8Array(outLen);
            let pos = 0;
            for (let i = 0; i < chunks.length && pos < outLen; i++) {
                const take = Math.min(chunks[i].length, outLen - pos);
                out.set(chunks[i].subarray(0, take), pos);
                pos += take;
            }
            return out;
        }

        // Read directory entries (128 bytes each)
        const dirData = readChain(firstDirSector, 0);
        let rootEntry = null;
        let eqEntry = null;

        for (let off = 0; off + 128 <= dirData.length; off += 128) {
            const ddv = new DataView(dirData.buffer, dirData.byteOffset + off, 128);
            const nameLen = ddv.getUint16(64, true);
            const objType = dirData[off + 66];
            if (objType === 0) continue;
            const name = readUtf16LeName(dirData, off, nameLen);
            const startSec = ddv.getUint32(116, true);
            const size = ddv.getUint32(120, true);
            if (objType === 5) {
                rootEntry = { name: name, startSec: startSec, size: size };
            }
            if (name.toLowerCase() === 'equation native') {
                eqEntry = { name: name, startSec: startSec, size: size };
            }
        }

        if (!eqEntry || eqEntry.size === 0) return null;

        if (eqEntry.size >= miniStreamCutoff || !rootEntry || rootEntry.startSec === ENDOFCHAIN) {
            return readChain(eqEntry.startSec, eqEntry.size);
        }

        // Read from MiniStream using MiniFAT
        const miniStream = readChain(rootEntry.startSec, rootEntry.size);
        const miniFatBytes = readChain(firstMiniFatSector, 0);
        const miniFatDv = new DataView(miniFatBytes.buffer, miniFatBytes.byteOffset, miniFatBytes.byteLength);
        const miniFat = [];
        for (let i = 0; i + 4 <= miniFatBytes.length; i += 4) {
            miniFat.push(miniFatDv.getUint32(i, true));
        }

        const out = new Uint8Array(eqEntry.size);
        let pos = 0;
        let mSec = eqEntry.startSec;
        const visited = new Set();
        while (mSec !== ENDOFCHAIN && mSec !== FREESECT && pos < eqEntry.size && !visited.has(mSec)) {
            visited.add(mSec);
            const base = mSec * miniSectorSize;
            if (base >= miniStream.length) break;
            const take = Math.min(miniSectorSize, eqEntry.size - pos, miniStream.length - base);
            out.set(miniStream.subarray(base, base + take), pos);
            pos += take;
            mSec = miniFat[mSec] !== undefined ? miniFat[mSec] : ENDOFCHAIN;
        }
        return out;
    }

    function extractMtefFromWmf(inputBytes) {
        const bytes = inputBytes instanceof Uint8Array ? inputBytes : new Uint8Array(inputBytes);
        if (bytes.length < 40) return null;
        const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
        let offset = 0;
        // Aldus Placeable Header (22 bytes)
        if (dv.getUint32(0, true) === 0x9AC6CDD7) {
            offset = 22;
        }
        // Standard WMF header (18 bytes)
        if (offset + 18 > bytes.length) return null;
        offset += 18;

        const chunks = [];
        while (offset + 6 <= bytes.length) {
            const recSizeWords = dv.getUint32(offset, true);
            const recFunc = dv.getUint16(offset + 4, true);
            const recBytes = recSizeWords * 2;
            if (recBytes < 6 || offset + recBytes > bytes.length) break;
            // META_ESCAPE (0x0626) with MFCOMMENT (0x000F)
            if (recFunc === 0x0626 && recBytes > 16) {
                const escFunc = dv.getUint16(offset + 6, true);
                if (escFunc === 0x000F) {
                    const sigStart = offset + 10;
                    let sig = '';
                    for (let i = 0; i < 8 && sigStart + i < bytes.length; i++) {
                        sig += String.fromCharCode(bytes[sigStart + i]);
                    }
                    if (sig === 'AppsMFCC') {
                        // AppsMFCC header: 8-byte sig + 2-byte ver + 4-byte totalLen + 4-byte chunkLen (or similar)
                        const payloadStart = sigStart + 16;
                        if (payloadStart < offset + recBytes) {
                            chunks.push(bytes.subarray(payloadStart, offset + recBytes));
                        }
                    }
                }
            }
            if (recFunc === 0) break;
            offset += recBytes;
        }

        if (!chunks.length) return null;
        let total = 0;
        for (let i = 0; i < chunks.length; i++) total += chunks[i].length;
        const merged = new Uint8Array(total);
        let p = 0;
        for (let i = 0; i < chunks.length; i++) {
            merged.set(chunks[i], p);
            p += chunks[i].length;
        }
        return merged;
    }

    function ByteReader(bytes, startOffset) {
        this.bytes = bytes;
        this.pos = startOffset || 0;
    }
    ByteReader.prototype.eof = function () {
        return this.pos >= this.bytes.length;
    };
    ByteReader.prototype.u8 = function () {
        if (this.pos >= this.bytes.length) return 0;
        return this.bytes[this.pos++];
    };
    ByteReader.prototype.u16 = function () {
        const b0 = this.u8();
        const b1 = this.u8();
        return b0 | (b1 << 8);
    };
    ByteReader.prototype.s16 = function () {
        const v = this.u16();
        return v >= 0x8000 ? v - 0x10000 : v;
    };
    ByteReader.prototype.u32 = function () {
        const b0 = this.u8();
        const b1 = this.u8();
        const b2 = this.u8();
        const b3 = this.u8();
        return (b0 | (b1 << 8) | (b2 << 16) | (b3 << 24)) >>> 0;
    };
    ByteReader.prototype.cstr = function () {
        let s = '';
        while (!this.eof()) {
            const c = this.u8();
            if (c === 0) break;
            s += String.fromCharCode(c);
        }
        return s;
    };
    ByteReader.prototype.readSignedInt = function () {
        const b = this.u8();
        if (b === 0xFF) return this.s16();
        return b - 128;
    };
    ByteReader.prototype.readUnsignedInt = function () {
        const b = this.u8();
        if (b === 0xFF) return this.u16();
        return b;
    };
    ByteReader.prototype.skipNudge = function () {
        const dx = this.u8();
        const dy = this.u8();
        if (dx === 128 && dy === 128) {
            this.s16();
            this.s16();
        }
    };
    ByteReader.prototype.skipDimensionArray = function (count) {
        let skipped = 0;
        while (skipped < count && !this.eof()) {
            const b = this.u8();
            const hi = (b >> 4) & 0x0F;
            const lo = b & 0x0F;
            if (hi === 0x0F) skipped++;
            if (skipped < count && lo === 0x0F) skipped++;
        }
    };

    function wrapGroup(s) {
        const t = String(s || '').trim();
        if (!t) return '{}';
        if (t.length === 1 && /^[A-Za-z0-9]$/.test(t)) return t;
        return '{' + t + '}';
    }

    function applyEmbellishments(base, embells) {
        let out = base;
        for (let i = 0; i < embells.length; i++) {
            const e = embells[i];
            switch (e) {
                case 2: out = '\\dot{' + out + '}'; break;
                case 3: out = '\\ddot{' + out + '}'; break;
                case 4: out = '\\dddot{' + out + '}'; break;
                case 5: out = out + "'"; break;
                case 6: out = out + "''"; break;
                case 7: out = out + "'''"; break;
                case 8: out = '\\tilde{' + out + '}'; break;
                case 9: out = '\\widehat{' + out + '}'; break;
                case 11: out = '\\vec{' + out + '}'; break;
                case 12: out = '\\overleftarrow{' + out + '}'; break;
                case 13: out = '\\overleftrightarrow{' + out + '}'; break;
                case 17: out = '\\overline{' + out + '}'; break;
                case 18: out = '\\underline{' + out + '}'; break;
                case 25: out = '\\wideparen{' + out + '}'; break;
                default: break;
            }
        }
        return out;
    }

    function mapCharToLatex(mtcode, fontChar, typeface, fontNames) {
        if (mtcode && MTCODE_TO_LATEX[mtcode] !== undefined) {
            return MTCODE_TO_LATEX[mtcode];
        }
        const fontName = (fontNames[typeface] || '').toLowerCase();
        if ((fontName.includes('symbol') || typeface === 6) && SYMBOL_FONT_MAP[fontChar] !== undefined) {
            return SYMBOL_FONT_MAP[fontChar];
        }
        const code = mtcode || fontChar;
        if (!code) return '';
        if (code >= 0x20 && code <= 0x7E) {
            const ch = String.fromCharCode(code);
            if (ch === '{' || ch === '}') return '\\' + ch;
            if (ch === '%' || ch === '#' || ch === '&') return '\\' + ch;
            return ch;
        }
        if (MTCODE_TO_LATEX[code] !== undefined) {
            return MTCODE_TO_LATEX[code];
        }
        if (code >= 0x00A0 && code < 0xE000) {
            return String.fromCharCode(code);
        }
        return '';
    }

    function formatTemplate(selector, variation, slots, opts) {
        const s0 = (slots[0] || '').trim();
        const s1 = (slots[1] || '').trim();
        const s2 = (slots[2] || '').trim();
        const useHeva = opts.useHeva !== false;

        switch (selector) {
            case 0: // Angle brackets
                return '\\left\\langle ' + s0 + ' \\right\\rangle';
            case 1: // Parentheses
                return (variation & 0x03) === 1
                    ? '\\left(' + s0 + '\\right.'
                    : ((variation & 0x03) === 2 ? '\\left.' + s0 + '\\right)' : '\\left(' + s0 + '\\right)');
            case 2: // Braces
                if ((variation & 0x03) === 1 && s0.includes('\\\\')) {
                    return useHeva ? '\\heva{' + s0 + '}' : '\\begin{cases} ' + s0 + ' \\end{cases}';
                }
                if ((variation & 0x03) === 1) {
                    return useHeva ? '\\heva{' + s0 + '}' : '\\left\\{' + s0 + '\\right.';
                }
                if ((variation & 0x03) === 2) return '\\left.' + s0 + '\\right\\}';
                return '\\left\\{' + s0 + '\\right\\}';
            case 3: // Brackets
                if ((variation & 0x03) === 1 && s0.includes('\\\\')) {
                    return useHeva ? '\\hoac{' + s0 + '}' : '\\left[\\begin{aligned} ' + s0 + ' \\end{aligned}\\right.';
                }
                if ((variation & 0x03) === 1) return '\\left[' + s0 + '\\right.';
                if ((variation & 0x03) === 2) return '\\left.' + s0 + '\\right]';
                return '\\left[' + s0 + '\\right]';
            case 4: // Vertical bars
                return '\\left|' + s0 + '\\right|';
            case 5: // Double vertical bars
                return '\\left\\|' + s0 + '\\right\\|';
            case 6: // Floor
                return '\\left\\lfloor ' + s0 + ' \\right\\rfloor';
            case 7: // Ceiling
                return '\\left\\lceil ' + s0 + ' \\right\\rceil';
            case 10: // Root (tmROOT)
                return s1 ? '\\sqrt[' + s1 + ']{' + s0 + '}' : '\\sqrt{' + s0 + '}';
            case 11: // Fraction (tmFRACT)
                return '\\frac{' + s0 + '}{' + s1 + '}';
            case 12: // Underbar / Overbar (v3) or Slash fraction
                return (variation & 0x01) ? '\\underline{' + s0 + '}' : '\\overline{' + s0 + '}';
            case 13: // Slash fraction
                return s0 + '/' + s1;
            case 14: // Integral
                return '\\int' + (s1 ? '_{' + s1 + '}' : '') + (s2 ? '^{' + s2 + '}' : '') + ' ' + s0;
            case 15: // Sum
                return '\\sum' + (s1 ? '_{' + s1 + '}' : '') + (s2 ? '^{' + s2 + '}' : '') + ' ' + s0;
            case 16: // Product
                return '\\prod' + (s1 ? '_{' + s1 + '}' : '') + (s2 ? '^{' + s2 + '}' : '') + ' ' + s0;
            case 17: // Coproduct
                return '\\coprod' + (s1 ? '_{' + s1 + '}' : '') + (s2 ? '^{' + s2 + '}' : '') + ' ' + s0;
            case 18: // Union
                return '\\bigcup' + (s1 ? '_{' + s1 + '}' : '') + (s2 ? '^{' + s2 + '}' : '') + ' ' + s0;
            case 19: // Intersection
                return '\\bigcap' + (s1 ? '_{' + s1 + '}' : '') + (s2 ? '^{' + s2 + '}' : '') + ' ' + s0;
            case 20: // Limit
                return s0 + (s1 ? '_{' + s1 + '}' : '') + (s2 ? '^{' + s2 + '}' : '');
            case 21: // Horizontal brace
                return (variation & 0x01)
                    ? '\\overbrace{' + s0 + '}' + (s1 ? '^{' + s1 + '}' : '')
                    : '\\underbrace{' + s0 + '}' + (s1 ? '_{' + s1 + '}' : '');
            case 22: // Horizontal bracket
                return '\\overline{' + s0 + '}';
            case 25: // Arrow / Vector box
                if (s1) return '\\xrightarrow[' + s1 + ']{' + s0 + '}';
                return '\\overrightarrow{' + s0 + '}';
            case 27: // Subscript (tmSUB)
                return '_' + wrapGroup(s0);
            case 28: // Superscript (tmSUP)
                return '^' + wrapGroup(s0 || s1);
            case 29: // Sub+Superscript (tmSUPSUB)
                return (s0 ? '_' + wrapGroup(s0) : '') + (s1 ? '^' + wrapGroup(s1) : '');
            case 30: // Prescript
                return '{}' + (s0 ? '_' + wrapGroup(s0) : '') + (s1 ? '^' + wrapGroup(s1) : '');
            case 31: // Overbar / Underbar
                return '\\overline{' + s0 + '}';
            case 32: // Tilde / Hat / Arc (joint status / roof)
                if (variation === 1) return '\\wideparen{' + s0 + '}';
                if (variation === 2) return '\\widetilde{' + s0 + '}';
                return '\\widehat{' + s0 + '}';
            case 33: // Hat (angle)
                return '\\widehat{' + s0 + '}';
            case 34: // Arc (wideparen)
                return '\\wideparen{' + s0 + '}';
            case 35: // Vector arrow
                return s0.length > 1 ? '\\overrightarrow{' + s0 + '}' : '\\vec{' + s0 + '}';
            case 36: // Overline
                return '\\overline{' + s0 + '}';
            case 37: // Underline
                return '\\underline{' + s0 + '}';
            default:
                return slots.filter(Boolean).join(' ');
        }
    }

    function decodeMtef(inputBytes, options) {
        const opts = Object.assign({ useHeva: true }, options || {});
        const bytes = inputBytes instanceof Uint8Array ? inputBytes : new Uint8Array(inputBytes);
        if (bytes.length < 8) {
            return { ok: false, latex: '', warning: 'Dữ liệu MTEF quá ngắn.' };
        }

        let start = 0;
        const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
        // Check EQNOLEFILEHDR (cbHdr == 28)
        if (bytes.length > 32 && dv.getUint16(0, true) === 28) {
            start = 28;
        }

        const r = new ByteReader(bytes, start);
        const mtefVer = r.u8();
        if (mtefVer !== 3 && mtefVer !== 5) {
            // Try scanning for version 5 or 3 header if offset slightly shifted
            let found = -1;
            for (let i = 0; i < Math.min(64, bytes.length - 6); i++) {
                if ((bytes[i] === 5 || bytes[i] === 3) && (bytes[i + 1] === 0 || bytes[i + 1] === 1) && (bytes[i + 2] === 0 || bytes[i + 2] === 1)) {
                    found = i;
                    break;
                }
            }
            if (found < 0) {
                return { ok: false, latex: '', warning: 'Không nhận diện được phiên bản MTEF (' + mtefVer + ').' };
            }
            r.pos = found + 1;
        }
        const version = bytes[r.pos - 1];
        /* platform */ r.u8();
        /* product */ r.u8();
        /* prodVer */ r.u8();
        /* prodSubVer */ r.u8();

        if (version >= 5) {
            r.cstr(); // application key e.g. "DSMT4"
            r.u8();   // equation options
        }

        const fontNames = {};
        let nextFontIndex = 1;
        let unknownHits = 0;
        let safetySteps = 0;
        const MAX_STEPS = 20000;

        function readEmbellList() {
            const list = [];
            while (!r.eof() && safetySteps++ < MAX_STEPS) {
                const tag = r.u8();
                const type = version >= 5 ? (tag & 0x7F) : (tag & 0x0F);
                if (type === 0) break;
                if (type === 6) {
                    const opt = version >= 5 ? r.u8() : ((tag >> 4) & 0x0F);
                    if (opt & 0x08) r.skipNudge();
                    list.push(r.u8());
                } else {
                    break;
                }
            }
            return list;
        }

        function readRuler() {
            const nStops = r.u8();
            for (let i = 0; i < nStops && !r.eof(); i++) {
                r.u8();  // type
                r.u16(); // offset
            }
        }

        function readRecordList(stopAtEnd) {
            const parts = [];
            while (!r.eof() && safetySteps++ < MAX_STEPS) {
                const rawTag = r.u8();
                const recType = version >= 5 ? (rawTag & 0x7F) : (rawTag & 0x0F);
                const v3Opt = (rawTag >> 4) & 0x0F;

                if (recType === 0) { // END
                    if (stopAtEnd) break;
                    continue;
                }

                if (recType === 1) { // LINE
                    const opt = version >= 5 ? r.u8() : v3Opt;
                    if (opt & 0x08) r.skipNudge();
                    if (opt & 0x04) r.s16(); // line spacing
                    if (opt & 0x02) readRuler();
                    if (opt & 0x01) {
                        parts.push('');
                    } else {
                        parts.push(readRecordList(true).join(''));
                    }
                    continue;
                }

                if (recType === 2) { // CHAR
                    const opt = version >= 5 ? r.u8() : v3Opt;
                    if (opt & 0x08) r.skipNudge();
                    const typeface = version >= 5 ? r.readSignedInt() : (r.u8() - 128);
                    let mtcode = 0;
                    let fontChar = 0;
                    if (version >= 5) {
                        if (!(opt & 0x04)) { // xfLM_NO_MTCODE not set -> 16-bit MTCode present
                            mtcode = r.u16();
                        }
                        if (opt & 0x10) { // 8-bit font position
                            fontChar = r.u8();
                        } else if (opt & 0x20) { // 16-bit font position
                            fontChar = r.u16();
                        }
                    } else {
                        fontChar = r.u16();
                        mtcode = fontChar;
                    }
                    let chLatex = mapCharToLatex(mtcode, fontChar, typeface, fontNames);
                    if (opt & 0x01) { // has embellishments
                        const embells = readEmbellList();
                        chLatex = applyEmbellishments(chLatex, embells);
                    }
                    parts.push(chLatex);
                    continue;
                }

                if (recType === 3) { // TMPL
                    const opt = version >= 5 ? r.u8() : v3Opt;
                    if (opt & 0x08) r.skipNudge();
                    const selector = r.u8();
                    let variation = r.u8();
                    if (variation & 0x80) {
                        variation = (variation & 0x7F) | (r.u8() << 8);
                    }
                    /* tmplOptions */ r.u8();
                    const slots = readRecordList(true);
                    parts.push(formatTemplate(selector, variation, slots, opts));
                    continue;
                }

                if (recType === 4) { // PILE
                    const opt = version >= 5 ? r.u8() : v3Opt;
                    if (opt & 0x08) r.skipNudge();
                    /* halign */ r.u8();
                    /* valign */ r.u8();
                    if (opt & 0x02) readRuler();
                    const lines = readRecordList(true).filter(function (x) { return x !== ''; });
                    parts.push(lines.join(' \\\\ '));
                    continue;
                }

                if (recType === 5) { // MATRIX
                    const opt = version >= 5 ? r.u8() : v3Opt;
                    if (opt & 0x08) r.skipNudge();
                    /* valign */ r.u8();
                    /* h_just */ r.u8();
                    /* v_just */ r.u8();
                    const rows = r.u8();
                    const cols = r.u8();
                    // Skip row & col partition lines (2 bits per partition)
                    const rowPartBytes = Math.ceil((rows + 1) / 4);
                    const colPartBytes = Math.ceil((cols + 1) / 4);
                    for (let i = 0; i < rowPartBytes + colPartBytes; i++) r.u8();
                    const cells = readRecordList(true);
                    const rowStrs = [];
                    for (let rr = 0; rr < rows; rr++) {
                        const rowCells = [];
                        for (let cc = 0; cc < cols; cc++) {
                            rowCells.push((cells[rr * cols + cc] || '').trim());
                        }
                        rowStrs.push(rowCells.join(' & '));
                    }
                    parts.push('\\begin{matrix} ' + rowStrs.join(' \\\\ ') + ' \\end{matrix}');
                    continue;
                }

                if (recType === 6) { // EMBELL standalone
                    const opt = version >= 5 ? r.u8() : v3Opt;
                    if (opt & 0x08) r.skipNudge();
                    r.u8();
                    continue;
                }

                if (recType === 7) { // RULER
                    readRuler();
                    continue;
                }

                if (recType === 8) { // FONT_STYLE_DEF
                    r.readUnsignedInt();
                    r.u8();
                    continue;
                }

                if (recType === 9) { // SIZE
                    const lsize = r.u8();
                    if (lsize === 101) {
                        r.s16();
                    } else if (lsize === 100) {
                        r.u8();
                        r.s16();
                    } else {
                        r.u8();
                    }
                    continue;
                }

                if (recType >= 10 && recType <= 14) { // FULL / SUB / SUB2 / SYM / SUBSYM
                    continue;
                }

                if (recType === 15) { // COLOR
                    r.readUnsignedInt();
                    continue;
                }

                if (recType === 16) { // COLOR_DEF
                    const opt = r.u8();
                    const model = opt & 0x03;
                    const vals = model === 1 ? 4 : 3;
                    for (let i = 0; i < vals; i++) r.u16();
                    if (opt & 0x04) r.cstr();
                    continue;
                }

                if (recType === 17) { // FONT_DEF
                    /* encDefIndex */ r.readUnsignedInt();
                    const fname = r.cstr();
                    fontNames[nextFontIndex++] = fname;
                    continue;
                }

                if (recType === 18) { // EQN_PREFS
                    /* options */ r.u8();
                    const nSizes = r.u8();
                    r.skipDimensionArray(nSizes);
                    const nSpaces = r.u8();
                    r.skipDimensionArray(nSpaces);
                    const nStyles = r.u8();
                    for (let i = 0; i < nStyles && !r.eof(); i++) {
                        const c = r.u8();
                        if (c !== 0) r.u8();
                    }
                    continue;
                }

                if (recType === 19) { // ENCODING_DEF
                    r.cstr();
                    continue;
                }

                unknownHits++;
                if (unknownHits > 12) break;
            }
            return parts;
        }

        const rawLatex = readRecordList(false).join('').replace(/\s{2,}/g, ' ').trim();
        if (!rawLatex) {
            return { ok: false, latex: '', warning: 'Không trích xuất được biểu thức từ MTEF.' };
        }
        return {
            ok: unknownHits <= 4,
            latex: rawLatex,
            warning: unknownHits > 4 ? 'Công thức MathType có thành phần đặc biệt, cần rà soát lại.' : ''
        };
    }

    function oleBinToLatex(binBytes, options) {
        const bytes = binBytes instanceof Uint8Array ? binBytes : new Uint8Array(binBytes);
        const eqNative = extractEquationNative(bytes);
        if (eqNative) {
            return decodeMtef(eqNative, options);
        }
        // Fallback: maybe raw MTEF or WMF passed directly
        const wmfMtef = extractMtefFromWmf(bytes);
        if (wmfMtef) {
            return decodeMtef(wmfMtef, options);
        }
        return decodeMtef(bytes, options);
    }

    return {
        isOle2: isOle2,
        extractEquationNative: extractEquationNative,
        extractMtefFromWmf: extractMtefFromWmf,
        decodeMtef: decodeMtef,
        oleBinToLatex: oleBinToLatex
    };
});
