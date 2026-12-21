import zipfile, re

p = 'TROLYTHIEN/1_SOAN_KHBD/Ket_qua/19.12/HDTN6_KiemTraCuoiKiI_SanPham1_PhongChongThienTai.docx'
with zipfile.ZipFile(p) as z:
    doc = z.read('word/document.xml').decode('utf-8')
    hdr = z.read('word/header1.xml').decode('utf-8')
    ftr = z.read('word/footer1.xml').decode('utf-8')

texts = ' '.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', doc))
hdr_texts = ' '.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', hdr))
ftr_texts = ' '.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', ftr))

print('a:blip:', doc.count('a:blip'))
print('khbd-ill:', doc.count('khbd-ill:'))
print('***:', texts.count('***'))
print('**:', texts.count('**'))
print('straight quotes in text:', texts.count('"'))
print('phantom:', texts.count('phantom'))
print('equiv:', texts.count('⇔') + texts.count('Leftrightarrow'))
print('arc:', texts.count('⌒'))
print('hdr 5B9BD5:', hdr.count('5B9BD5'))
print('ftr 5B9BD5:', ftr.count('5B9BD5'))
print('hdr text:', hdr_texts)
print('ftr text:', ftr_texts)
