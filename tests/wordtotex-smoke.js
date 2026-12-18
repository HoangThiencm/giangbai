const assert = require('assert');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const OMML = require(path.join(ROOT, 'js', 'wordtotex-omml.js'));
const MathType = require(path.join(ROOT, 'js', 'wordtotex-mathtype.js'));
const ExTest = require(path.join(ROOT, 'js', 'wordtotex-extest.js'));
const Preview = require(path.join(ROOT, 'js', 'wordtotex-preview.js'));

function buildSyntheticMtefV5Fraction() {
    // Encodes \frac{x+1}{2}=3 in MTEF v5 preceded by 28-byte EQNOLEFILEHDR
    const hdr = new Array(28).fill(0);
    hdr[0] = 28; // cbHdr = 28 (LE)

    const mtef = [
        5, 1, 0, 6, 9, // ver=5, win, mathtype, prodVer, prodSubVer
        68, 83, 77, 84, 52, 0, // "DSMT4\0"
        0, // eqOptions
        // LINE (type 1, opt 0)
        1, 0,
        // TMPL fraction (type 3, opt 0, selector=11, variation=0, tmplOpt=0)
        3, 0, 11, 0, 0,
        // Slot 0: LINE "x+1"
        1, 0,
        2, 0, 129, 0x78, 0x00, // CHAR 'x'
        2, 0, 129, 0x2B, 0x00, // CHAR '+'
        2, 0, 129, 0x31, 0x00, // CHAR '1'
        0, // END slot 0
        // Slot 1: LINE "2"
        1, 0,
        2, 0, 129, 0x32, 0x00, // CHAR '2'
        0, // END slot 1
        0, // END TMPL
        // CHAR '='
        2, 0, 129, 0x3D, 0x00,
        // CHAR '3'
        2, 0, 129, 0x33, 0x00,
        0 // END LINE
    ];
    return new Uint8Array(hdr.concat(mtef));
}

function buildMinimalOle2WithEquationNative(payload) {
    // 512-byte sectors: Header + Sec0(FAT) + Sec1(Dir) + Sec2..N(Equation Native, padded to >= 4096 so regular stream)
    const streamSize = Math.max(4096, Math.ceil(payload.length / 512) * 512);
    const dataSectors = streamSize / 512;
    const totalSectors = 2 + dataSectors;
    const buf = new Uint8Array((1 + totalSectors) * 512);
    const dv = new DataView(buf.buffer);

    // Header magic
    const magic = [0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1];
    magic.forEach((b, i) => { buf[i] = b; });
    dv.setUint16(24, 0x003E, true);
    dv.setUint16(26, 0x0003, true);
    dv.setUint16(28, 0xFFFE, true);
    dv.setUint16(30, 9, true);  // sectorShift = 9 (512)
    dv.setUint16(32, 6, true);  // miniSectorShift = 6 (64)
    dv.setUint32(44, 1, true);  // numFatSectors = 1
    dv.setUint32(48, 1, true);  // firstDirSector = 1
    dv.setUint32(56, 4096, true); // miniStreamCutoff
    dv.setUint32(60, 0xFFFFFFFE, true); // firstMiniFatSector
    dv.setUint32(68, 0xFFFFFFFE, true); // firstDifatSector
    dv.setUint32(72, 0, true);
    // DIFAT
    dv.setUint32(76, 0, true); // FAT is at sector 0
    for (let i = 1; i < 109; i++) dv.setUint32(76 + i * 4, 0xFFFFFFFF, true);

    // Sector 0: FAT
    const fatBase = 512;
    for (let i = 0; i < 128; i++) dv.setUint32(fatBase + i * 4, 0xFFFFFFFF, true);
    dv.setUint32(fatBase + 0 * 4, 0xFFFFFFFD, true); // FATSECT
    dv.setUint32(fatBase + 1 * 4, 0xFFFFFFFE, true); // Dir ENDOFCHAIN
    for (let s = 0; s < dataSectors; s++) {
        const secId = 2 + s;
        dv.setUint32(fatBase + secId * 4, s + 1 < dataSectors ? (secId + 1) : 0xFFFFFFFE, true);
    }

    // Sector 1: Directory entries (0: Root Entry, 1: Equation Native)
    const dirBase = 1024;
    function writeDirEntry(slot, name, objType, startSec, size) {
        const off = dirBase + slot * 128;
        for (let i = 0; i < name.length; i++) {
            dv.setUint16(off + i * 2, name.charCodeAt(i), true);
        }
        dv.setUint16(off + name.length * 2, 0, true);
        dv.setUint16(off + 64, (name.length + 1) * 2, true);
        buf[off + 66] = objType;
        dv.setUint32(off + 116, startSec, true);
        dv.setUint32(off + 120, size, true);
    }
    writeDirEntry(0, 'Root Entry', 5, 0xFFFFFFFE, 0);
    writeDirEntry(1, 'Equation Native', 2, 2, streamSize);

    // Sector 2+: Payload
    buf.set(payload, 1536);
    return buf;
}

// 1. Test OMML -> LaTeX
{
    const ommlFracRad = '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">' +
        '<m:f><m:num><m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:e><m:r><m:t>x</m:t></m:r></m:e></m:rad><m:r><m:t>+2</m:t></m:r></m:num>' +
        '<m:den><m:sSup><m:e><m:r><m:t>x</m:t></m:r></m:e><m:sup><m:r><m:t>2</m:t></m:r></m:sup></m:sSup><m:r><m:t>−1</m:t></m:r></m:den></m:f>' +
        '</m:oMath>';
    const tex1 = OMML.ommlToLatex(ommlFracRad);
    assert.strictEqual(tex1, '\\frac{\\sqrt{x}+2}{x^2-1}', 'OMML fraction+radical+power failed: ' + tex1);

    const ommlSys = '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">' +
        '<m:d><m:dPr><m:begChr m:val="{"/><m:endChr m:val=""/></m:dPr>' +
        '<m:e><m:eqArr><m:e><m:r><m:t>2x+y=5</m:t></m:r></m:e><m:e><m:r><m:t>x-y=1</m:t></m:r></m:e></m:eqArr></m:e></m:d></m:oMath>';
    const tex2 = OMML.ommlToLatex(ommlSys, { useHeva: true });
    assert.strictEqual(tex2, '\\heva{2x+y=5 \\\\ x-y=1}', 'OMML system failed: ' + tex2);

    const ommlGeo = '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">' +
        '<m:acc><m:accPr><m:chr m:val="\u0302"/></m:accPr><m:e><m:r><m:t>ABC</m:t></m:r></m:e></m:acc>' +
        '<m:r><m:t>=60°,</m:t></m:r>' +
        '<m:acc><m:accPr><m:chr m:val="\u23DC"/></m:accPr><m:e><m:r><m:t>AB</m:t></m:r></m:e></m:acc>' +
        '</m:oMath>';
    const tex3 = OMML.ommlToLatex(ommlGeo);
    assert.ok(tex3.includes('\\widehat{ABC}') && tex3.includes('60^\\circ') && tex3.includes('\\wideparen{AB}'), 'OMML geometry failed: ' + tex3);
    console.log('[PASS] 1. OMML -> LaTeX');
}

// 2. Test MathType OLE2/CFBF + MTEF v5 -> LaTeX
{
    const mtefPayload = buildSyntheticMtefV5Fraction();
    const oleBuf = buildMinimalOle2WithEquationNative(mtefPayload);
    assert.strictEqual(MathType.isOle2(oleBuf), true, 'OLE2 detection failed');
    const res = MathType.oleBinToLatex(oleBuf);
    assert.strictEqual(res.ok, true, 'MathType decode failed: ' + res.warning);
    assert.strictEqual(res.latex, '\\frac{x+1}{2}=3', 'MathType fraction mismatch: ' + res.latex);
    console.log('[PASS] 2. MathType OLE2/CFBF + MTEF v5 -> LaTeX');
}

// 3. Test DOCX Parts -> ex_test LaTeX
{
    const oleBuf = buildMinimalOle2WithEquationNative(buildSyntheticMtefV5Fraction());
    const fakePng = new Uint8Array([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]);
    const relsXml = '<?xml version="1.0" encoding="UTF-8"?>' +
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
        '<Relationship Id="rIdOle1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/oleObject" Target="embeddings/oleObject1.bin"/>' +
        '<Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image1.png"/>' +
        '</Relationships>';

    const docXml = '<?xml version="1.0" encoding="UTF-8"?>' +
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" ' +
        'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" ' +
        'xmlns:o="urn:schemas-microsoft-com:office:office" ' +
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ' +
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">' +
        '<w:body>' +
        '<w:p><w:r><w:t>PHẦN I. TRẮC NGHIỆM</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>Câu 1. Giá trị của </w:t></w:r>' +
        '<m:oMath><m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:e><m:r><m:t>9</m:t></m:r></m:e></m:rad></m:oMath>' +
        '<w:r><w:t> là</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>A. 2</w:t></w:r></w:p>' +
        '<w:p><w:r><w:rPr><w:u w:val="single"/></w:rPr><w:t>B. 3</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>C. 4</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>D. 9</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>Lời giải: Vì 3^2 = 9 nên chọn B.</w:t></w:r></w:p>' +

        '<w:p><w:r><w:t>Câu 2. Giải phương trình </w:t></w:r>' +
        '<w:r><w:object><o:OLEObject ProgID="Equation.DSMT4" r:id="rIdOle1"/></w:object></w:r></w:p>' +
        '<w:tbl>' +
        '<w:tr><w:tc><w:p><w:r><w:t>A. x = 3</w:t></w:r></w:p></w:tc>' +
        '<w:tc><w:p><w:r><w:t>B. x = 4</w:t></w:r></w:p></w:tc></w:tr>' +
        '<w:tr><w:tc><w:p><w:r><w:rPr><w:color w:val="FF0000"/></w:rPr><w:t>C. x = 5</w:t></w:r></w:p></w:tc>' +
        '<w:tc><w:p><w:r><w:t>D. x = 6</w:t></w:r></w:p></w:tc></w:tr>' +
        '</w:tbl>' +

        '<w:p><w:r><w:t>PHẦN II. TRẮC NGHIỆM ĐÚNG SAI</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>Câu 3. Xét hàm số y = 2x + 1.</w:t></w:r></w:p>' +
        '<w:p><w:r><w:rPr><w:u w:val="single"/></w:rPr><w:t>a) Hệ số góc là 2.</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>b) Đồ thị đi qua gốc tọa độ.</w:t></w:r></w:p>' +

        '<w:p><w:r><w:t>PHẦN III. TRẢ LỜI NGẮN</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>Câu 4. Tính chu vi hình vuông cạnh 3 cm.</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>Đáp số: 12</w:t></w:r></w:p>' +

        '<w:p><w:r><w:t>PHẦN IV. TỰ LUẬN</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>Bài 1. Cho hình vẽ sau:</w:t></w:r><w:r><w:drawing><a:blip r:embed="rIdImg1"/></w:drawing></w:r></w:p>' +
        '<w:p><w:r><w:t>a) Chứng minh tam giác cân.</w:t></w:r></w:p>' +
        '<w:p><w:r><w:t>b) Tính diện tích.</w:t></w:r></w:p>' +
        '</w:body></w:document>';

    const result = ExTest.convertDocxParts({
        documentXml: docXml,
        relsXml: relsXml,
        embeddings: { 'word/embeddings/oleObject1.bin': oleBuf },
        media: { 'word/media/image1.png': fakePng }
    }, { mode: 'loigiai' });

    assert.strictEqual(result.stats.ommlCount, 1, 'Expected 1 OMML');
    assert.strictEqual(result.stats.mathTypeTotal, 1, 'Expected 1 MathType');
    assert.strictEqual(result.stats.mathTypeSuccess, 1, 'Expected 1 MathType decoded');
    assert.strictEqual(result.stats.imageCount, 1, 'Expected 1 image');
    assert.strictEqual(result.stats.questionCount, 5, 'Expected 5 questions');
    assert.ok(result.latex.includes('\\usepackage[loigiai]{ex_test}'), 'Missing ex_test package');
    assert.ok(result.latex.includes('$\\sqrt{9}$'), 'Missing OMML radical');
    assert.ok(result.latex.includes('$\\frac{x+1}{2}=3$'), 'Missing MathType fraction');
    assert.ok(result.latex.includes('{\\True 3}'), 'Missing underlined True answer');
    assert.ok(result.latex.includes('{\\True x = 5}'), 'Missing red True answer from 2x2 table');
    assert.ok(result.latex.includes('\\choiceTF'), 'Missing choiceTF');
    assert.ok(result.latex.includes('\\shortans{12}'), 'Missing shortans');
    assert.ok(result.latex.includes('\\begin{bt}'), 'Missing essay bt env');
    assert.ok(result.latex.includes('\\includegraphics[width=0.45\\textwidth]{images/hinh_1.png}'), 'Missing image include');
    console.log('[PASS] 3. DOCX -> ex_test LaTeX (OMML + MathType + Table + Image + All 4 Question Types)');

    // 4. Test Preview Renderer
    const prev = Preview.renderExTestPreview(result.latex, {
        showSolutions: true,
        highlightTrue: true,
        images: result.images,
        headerMeta: { school: 'TRƯỜNG THCS TRẦN PHÚ', examTitle: 'ĐỀ KIỂM TRA', subject: 'Toán 9', duration: '90 phút', examCode: '101' }
    });
    assert.strictEqual(prev.exCount, 4, 'Preview exCount mismatch: ' + prev.exCount);
    assert.strictEqual(prev.btCount, 1, 'Preview btCount mismatch: ' + prev.btCount);
    assert.ok(prev.html.includes('Câu 1.') && prev.html.includes('Bài 1.'), 'Missing question labels');
    assert.ok(prev.html.includes('wt-choice-true'), 'Missing highlighted true choice');
    assert.ok(prev.html.includes('wt-solution'), 'Missing solution block');
    assert.ok(prev.html.includes('wt-exam-img'), 'Missing embedded image in preview');
    assert.ok(prev.html.includes('wt-short-val'), 'Missing short answer value');
    assert.ok(!prev.html.includes('@@RAWHTML@@') && !prev.html.includes('@@WTRAWSLOT_'), 'Raw HTML token leaked');

    // Regression: showExamCode=false hides exam code
    const prevNoCode = Preview.renderExTestPreview(result.latex, {
        headerMeta: { school: 'THCS', examTitle: 'DE', subject: 'Toan', duration: '90p', examCode: '101', showExamCode: false }
    });
    assert.ok(!prevNoCode.html.includes('Mã đề: 101'), 'showExamCode=false should hide exam code');
    console.log('[PASS] 4. ex_test Preview Renderer');
}

// 5. Test System Integration
{
    const htmlPage = fs.readFileSync(path.join(ROOT, 'wordtotex.html'), 'utf8');
    assert.ok(htmlPage.includes('js/wordtotex-omml.js'), 'wordtotex.html missing omml script');
    assert.ok(htmlPage.includes('js/wordtotex-mathtype.js'), 'wordtotex.html missing mathtype script');
    assert.ok(htmlPage.includes('js/wordtotex-extest.js'), 'wordtotex.html missing extest script');
    assert.ok(htmlPage.includes('js/wordtotex-preview.js'), 'wordtotex.html missing preview script');
    assert.ok(htmlPage.includes('katex.min.js'), 'wordtotex.html missing katex');
    assert.ok(htmlPage.includes('access-control.js'), 'wordtotex.html missing access-control.js');

    const indexHtml = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
    assert.ok(indexHtml.includes("wordtotex: 'wordtotex.html'"), 'index.html missing TOOL_PAGE_LINKS.wordtotex');
    assert.ok(indexHtml.includes('data-tool="wordtotex"'), 'index.html missing wordtotex tile');

    const accessJs = fs.readFileSync(path.join(ROOT, 'access-control.js'), 'utf8');
    assert.ok(accessJs.includes("'wordtotex.html': 'wordtotex'"), 'access-control.js missing pageKeys');
    assert.ok(accessJs.includes("wordtotex: 'wordtotex.html'"), 'access-control.js missing pageUrls');

    const adminHtml = fs.readFileSync(path.join(ROOT, 'admin.html'), 'utf8');
    assert.ok(adminHtml.includes('id="cfg_wordtotex"'), 'admin.html missing cfg_wordtotex');
    assert.ok(adminHtml.includes("wordtotex: { title:"), 'admin.html missing hostingPages.wordtotex');

    const helpersPhp = fs.readFileSync(path.join(ROOT, 'api', 'helpers.php'), 'utf8');
    assert.ok(helpersPhp.includes("'wordtotex' => ['title' =>"), 'api/helpers.php missing page_catalog entry');
    assert.ok(helpersPhp.includes("'wordtotex' => 'wordtotex'"), 'api/helpers.php missing feature key');
    console.log('[PASS] 5. giangbai System Integration (index, access-control, admin, helpers)');
}

console.log('\nALL WORDTOTEX SMOKE TESTS PASSED!');
