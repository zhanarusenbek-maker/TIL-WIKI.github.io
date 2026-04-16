import sys, zipfile, xml.etree.ElementTree as ET, json

sys.stdout.reconfigure(encoding='utf-8')

docx_path = r'c:\Users\User\Desktop\Жанар сс\Қазақ 1.docx'
out_path  = r'c:\Users\User\Desktop\Жанар сс\lesson_plans_raw.json'
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

with zipfile.ZipFile(docx_path) as z:
    doc = ET.fromstring(z.read('word/document.xml'))

body = doc.find('.//w:body', ns)

def get_text(elem):
    return ''.join(r.text or '' for r in elem.findall('.//w:t', ns)).strip()

def get_style(p):
    s = p.find('.//w:pStyle', ns)
    return s.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', '') if s is not None else ''

# Collect all block-level elements in order
blocks = []
for child in body:
    tag = child.tag.split('}')[-1]
    if tag == 'p':
        text = get_text(child)
        style = get_style(child)
        # check bold
        bold = child.find('.//w:b', ns) is not None
        blocks.append({'type': 'p', 'text': text, 'style': style, 'bold': bold})
    elif tag == 'tbl':
        rows = []
        for tr in child.findall('.//w:tr', ns):
            cells = []
            for tc in tr.findall('.//w:tc', ns):
                cell_text = '\n'.join(
                    get_text(p) for p in tc.findall('.//w:p', ns)
                ).strip()
                cells.append(cell_text)
            rows.append(cells)
        blocks.append({'type': 'table', 'rows': rows})

# Find start: "Сабақ жоспары үлгілері" 
# Find end: "Қорытынды"
start_idx = None
end_idx = None

for i, b in enumerate(blocks):
    if b['type'] == 'p':
        t = b['text']
        if start_idx is None and 'жоспары үлгілері' in t:
            start_idx = i
            print(f"START at {i}: {t[:80]}")
        if start_idx is not None and 'Қорытынды' in t and b['style'] in ('1','2','3','Heading1','heading1','') and i > start_idx + 5:
            end_idx = i
            print(f"END at {i}: {t[:80]}")
            break

if start_idx is None:
    print("START NOT FOUND - searching broadly...")
    for i, b in enumerate(blocks):
        if b['type'] == 'p' and 'жоспар' in b['text'].lower():
            print(f"  [{i}] {b['text'][:80]}")

section = blocks[start_idx:end_idx+1] if (start_idx is not None and end_idx is not None) else blocks[start_idx:start_idx+500] if start_idx else []

with open(out_path, 'w', encoding='utf-8') as f:
    json.dump({'start': start_idx, 'end': end_idx, 'blocks': section}, f, ensure_ascii=False, indent=2)

print(f"\nExtracted {len(section)} blocks (start={start_idx}, end={end_idx})")
# Show table count
tables = [b for b in section if b['type'] == 'table']
print(f"Tables: {len(tables)}")
