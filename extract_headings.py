import sys, zipfile, xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding='utf-8')

docx_path = r'c:\Users\User\Desktop\Жанар сс\Қазақ 1.docx'
out_path = r'c:\Users\User\Desktop\Жанар сс\headings_out.txt'
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

with zipfile.ZipFile(docx_path) as z:
    doc = ET.fromstring(z.read('word/document.xml'))

paragraphs = doc.findall('.//w:p', ns)
results = []
for p in paragraphs:
    style_elem = p.find('.//w:pStyle', ns)
    style = style_elem.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', '') if style_elem is not None else ''
    text = ''.join(r.text or '' for r in p.findall('.//w:t', ns)).strip()
    if text and ('Heading' in style or 'heading' in style or style in ('1','2','3')):
        results.append(f'[{style}] {text}')
    elif text and ('абақ' in text or 'лекция' in text.lower()) and len(text) < 400:
        results.append(f'[para] {text}')

with open(out_path, 'w', encoding='utf-8') as f:
    for r in results:
        f.write(r + '\n')

print(f"Done. {len(results)} items written.")
