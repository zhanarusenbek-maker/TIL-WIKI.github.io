import sys, zipfile, xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding='utf-8')

docx_path = r'c:\Users\User\Desktop\Жанар сс\Қазақ 1.docx'
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

with zipfile.ZipFile(docx_path) as z:
    doc = ET.fromstring(z.read('word/document.xml'))

body = doc.find('.//w:body', ns)

def para_text(p):
    return ''.join(r.text or '' for r in p.findall('.//w:t', ns))

# Find the first table after "Сабақ жоспары үлгілері"
children = list(body)
start_tables = []
in_section = False
for child in children:
    tag = child.tag.split('}')[-1]
    if tag == 'p':
        t = para_text(child)
        if 'жоспары үлгілері' in t:
            in_section = True
    if in_section and tag == 'tbl':
        start_tables.append(child)
        if len(start_tables) >= 2:
            break

# Inspect first table
tbl = start_tables[0]
print("=== FIRST TABLE ===")
for ri, tr in enumerate(tbl.findall('.//w:tr', ns)):
    print(f"\n--- Row {ri} ---")
    for ci, tc in enumerate(tr.findall('w:tc', ns)):
        # Check for vMerge
        vmerge = tc.find('./w:tcPr/w:vMerge', ns)
        gridspan = tc.find('./w:tcPr/w:gridSpan', ns)
        tcpr_text = ''
        if vmerge is not None:
            val = vmerge.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'continue')
            tcpr_text += f' [vMerge={val}]'
        if gridspan is not None:
            val = gridspan.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', '1')
            tcpr_text += f' [gridSpan={val}]'
        
        cell_text = ' | '.join(para_text(p).strip() for p in tc.findall('.//w:p', ns) if para_text(p).strip())
        print(f"  Cell {ci}{tcpr_text}: {cell_text[:60]!r}")
    if ri > 6:
        print("... (truncated)")
        break
