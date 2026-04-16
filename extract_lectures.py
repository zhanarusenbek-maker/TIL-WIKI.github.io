import sys, zipfile, xml.etree.ElementTree as ET, json, re

sys.stdout.reconfigure(encoding='utf-8')

docx_path = r'c:\Users\User\Desktop\Жанар сс\Қазақ 1.docx'
out_path = r'c:\Users\User\Desktop\Жанар сс\lectures_content.json'
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

with zipfile.ZipFile(docx_path) as z:
    doc = ET.fromstring(z.read('word/document.xml'))

paragraphs = doc.findall('.//w:p', ns)

# Extract all paragraphs with style info
all_paras = []
for p in paragraphs:
    style_elem = p.find('.//w:pStyle', ns)
    style = style_elem.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', '') if style_elem is not None else 'Normal'
    text = ''.join(r.text or '' for r in p.findall('.//w:t', ns)).strip()
    if text:
        all_paras.append({'style': style, 'text': text})

# Lecture boundaries - find heading-1 paragraphs that match lecture numbers
lecture_markers = {}
for i, para in enumerate(all_paras):
    t = para['text']
    # Match №N. pattern in heading-1
    m = re.match(r'[#№]?(\d+)[.\s].*[Сс]абақтың\s*тақырыбы[:\s]*(.+)', t)
    if not m:
        m = re.match(r'[#№](\d+)\.[Сс]абақтың\s*тақырыбы[:\s]*(.+)', t)
    if m and para['style'] in ('1', 'Heading1', 'heading1'):
        num = int(m.group(1))
        if 1 <= num <= 24:
            lecture_markers[num] = i

# Also search in para style
for i, para in enumerate(all_paras):
    t = para['text']
    m = re.match(r'[№#](\d+)[.]\s*[Сс]абақтың\s*тақырыбы[:\s]*(.+)', t)
    if m:
        num = int(m.group(1))
        if 1 <= num <= 24 and num not in lecture_markers:
            lecture_markers[num] = i

print(f"Found markers: {sorted(lecture_markers.keys())}")

# Extract content between markers
lectures_data = {}
sorted_nums = sorted(lecture_markers.keys())

for idx, num in enumerate(sorted_nums):
    start = lecture_markers[num]
    end = lecture_markers[sorted_nums[idx+1]] if idx+1 < len(sorted_nums) else len(all_paras)
    
    content_paras = all_paras[start:end]
    # Filter out very short or irrelevant lines
    content_lines = []
    for p in content_paras:
        t = p['text']
        if len(t) > 3:
            content_lines.append(t)
    
    lectures_data[num] = content_lines

with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(lectures_data, f, ensure_ascii=False, indent=2)

print(f"Done. Extracted content for {len(lectures_data)} lectures.")
for k in sorted(lectures_data.keys()):
    print(f"  Lecture {k}: {len(lectures_data[k])} paragraphs — {lectures_data[k][0][:60]}")
