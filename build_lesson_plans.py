import sys, zipfile, xml.etree.ElementTree as ET, html as html_mod, re

sys.stdout.reconfigure(encoding='utf-8')

docx_path = r'c:\Users\User\Desktop\Жанар сс\Қазақ 1.docx'
out_path  = r'c:\Users\User\Desktop\Жанар сс\lesson_plans.html'

ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

with zipfile.ZipFile(docx_path) as z:
    doc = ET.fromstring(z.read('word/document.xml'))

body = doc.find('.//w:body', ns)

# ── URL → clickable link ───────────────────────────────────────────────────────
URL_RE = re.compile(r'(https?://[^\s<>"\']+)', re.IGNORECASE)

def linkify(text):
    """Replace bare URLs with <a href> links; escape the rest."""
    parts = URL_RE.split(text)
    out = ''
    for i, part in enumerate(parts):
        if i % 2 == 1:   # URL match
            url = part.rstrip('.,;:!?)')
            trail = part[len(url):]
            out += f'<a href="{url}" target="_blank" rel="noopener" class="doc-link">{html_mod.escape(url)}</a>{html_mod.escape(trail)}'
        else:
            out += html_mod.escape(part)
    return out

# ── Helpers ────────────────────────────────────────────────────────────────────
def esc(t):
    return html_mod.escape(t or '')

def para_text(p):
    return ''.join(r.text or '' for r in p.findall('.//w:t', ns))

def para_style(p):
    s = p.find('.//w:pStyle', ns)
    return s.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', '') if s is not None else ''

def is_bold(p):
    return p.find('.//w:rPr/w:b', ns) is not None

def get_cell_paras(tc):
    result = []
    for p in tc.findall('w:p', ns):
        t = para_text(p).strip()
        result.append(t)
    return result

# ── Smart table builder ────────────────────────────────────────────────────────
def build_table(tbl_elem):
    trs = tbl_elem.findall('.//w:tr', ns)
    if not trs:
        return ''

    grid = []
    for tr in trs:
        row = []
        for tc in tr.findall('w:tc', ns):
            row.append(get_cell_paras(tc))
        grid.append(row)

    if not grid:
        return ''

    ncols = max(len(r) for r in grid)
    for row in grid:
        while len(row) < ncols:
            row.append([''])

    def smart_merge(texts):
        if not texts:
            return []
        merged, buf = [], ''
        for t in texts:
            if not buf:
                buf = t
            elif not buf.endswith(' ') and t and (t[0].islower() or not t[0].isupper()):
                buf += t
            else:
                merged.append(buf)
                buf = t
        if buf:
            merged.append(buf)
        return merged

    def is_continuation(col0_str):
        if not col0_str:
            return True
        return col0_str[0].islower()

    # Group rows
    logical_rows, current = [], []
    for ri, row in enumerate(grid):
        col0 = ' '.join(t for t in row[0] if t).strip() if row else ''
        if ri == 0:
            current = [row]
        elif is_continuation(col0):
            current.append(row)
        else:
            logical_rows.append(current)
            current = [row]
    if current:
        logical_rows.append(current)

    def collapse(group):
        nc = max(len(r) for r in group)
        merged_row = []
        for ci in range(nc):
            texts = []
            for row in group:
                if ci < len(row):
                    for t in row[ci]:
                        if t.strip():
                            texts.append(t.strip())
            final = smart_merge(texts)
            merged_row.append(' '.join(final) if final else '')
        return merged_row

    final_grid = [collapse(g) for g in logical_rows]
    if not final_grid:
        return ''

    html = '<div class="tbl-wrap"><table class="sp-table">\n'
    for ri, row in enumerate(final_grid):
        if not any(c.strip() for c in row):
            continue
        html += '  <tr>\n'
        tag = 'th' if ri == 0 else 'td'
        for cell in row:
            content = linkify(cell.strip()) if cell.strip() else '&nbsp;'
            html += f'    <{tag}>{content}</{tag}>\n'
        html += '  </tr>\n'
    html += '</table></div>\n'
    return html

# ── Paragraph renderer ─────────────────────────────────────────────────────────
def render_paragraph(p):
    text = para_text(p).strip()
    if not text:
        return ''
    style = para_style(p)

    if style in ('1', 'Heading1', 'heading1'):
        if 'жоспары үлгілері' in text:
            return f'<h1 class="page-title">{esc(text)}</h1>\n'
        return f'<h2 class="section-heading">{esc(text)}</h2>\n'
    if style in ('2', 'Heading2', 'heading2'):
        return f'<h2 class="section-heading">{esc(text)}</h2>\n'
    if style in ('3', 'Heading3', 'heading3'):
        return f'<h3 class="sub-heading">{esc(text)}</h3>\n'
    if is_bold(p) and len(text) < 120 and not URL_RE.match(text):
        return f'<h3 class="sub-heading">{esc(text)}</h3>\n'

    # Linkify paragraphs that contain URLs
    return f'<p>{linkify(text)}</p>\n'

# ── Section boundaries ─────────────────────────────────────────────────────────
children = list(body)
start_idx = end_idx = None

for i, c in enumerate(children):
    tag = c.tag.split('}')[-1]
    if tag == 'p':
        t = para_text(c)
        if start_idx is None and 'жоспары үлгілері' in t:
            start_idx = i
        if start_idx and i > start_idx + 10 and 'Қорытынды' in t:
            end_idx = i
            break

if start_idx is None:
    print("ERROR: start not found"); sys.exit(1)
if end_idx is None:
    end_idx = len(children) - 1

print(f"Section: [{start_idx}:{end_idx+1}], total={end_idx-start_idx+1}")

# ── Build body HTML ────────────────────────────────────────────────────────────
body_html = ''
tbl_count = 0
for child in children[start_idx:end_idx+1]:
    tag = child.tag.split('}')[-1]
    if tag == 'p':
        body_html += render_paragraph(child)
    elif tag == 'tbl':
        tbl_count += 1
        body_html += build_table(child)

print(f"body_html: {len(body_html):,} chars, {tbl_count} tables")

# ── Full HTML ──────────────────────────────────────────────────────────────────
full_html = '''<!DOCTYPE html>
<html lang="kk">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Сабақ жоспарлары – Тіл WIKI</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700;900&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="style.css" />
  <style>
    :root { --c-pri:#1a4fa8; --c-lgt:#3b82f6; --c-acc:#f97316; }

    body {
      background: linear-gradient(120deg,#e0eafc 0%,#cfdef3 100%);
      font-family: 'Roboto', sans-serif;
      margin: 0; padding: 0; min-height: 100vh; color: #334155;
    }

    /* Orbs */
    .orb { position:fixed;border-radius:50%;filter:blur(90px);opacity:.28;pointer-events:none;z-index:-2;animation:floatOrb 12s ease-in-out infinite alternate; }
    .o1  { width:420px;height:420px;background:radial-gradient(circle,#6ea8ff,#1a4fa8);top:-100px;left:-120px; }
    .o2  { width:320px;height:320px;background:radial-gradient(circle,#fbbf24,#f97316);bottom:0;right:-80px;animation-delay:4s; }
    @keyframes floatOrb { from{transform:translate(0,0);}to{transform:translate(28px,36px);} }

    /* Floating letters */
    .fl { position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:0;overflow:hidden; }
    .fl span { position:absolute;font-size:3.5rem;font-weight:900;color:var(--c-pri);opacity:.055;bottom:-80px;left:var(--x,50%);animation:riseUp 14s ease-in infinite;animation-delay:var(--d,0s); }
    @keyframes riseUp { 0%{transform:translateY(0) rotate(0);opacity:0;}10%{opacity:.055;}90%{opacity:.03;}100%{transform:translateY(-110vh) rotate(28deg);opacity:0;} }

    /* Container */
    .lp-wrap {
      position: relative; z-index: 1;
      max-width: 1180px; margin: 40px auto;
      padding: 48px 56px;
      background: rgba(255,255,255,.93);
      backdrop-filter: blur(16px);
      border-radius: 22px;
      box-shadow: 0 15px 40px rgba(0,0,0,.1);
      border: 1px solid rgba(255,255,255,.5);
      animation: fadeIn .7s ease-out forwards;
      /* KEY: contain content, no overflow */
      overflow: hidden;
      box-sizing: border-box;
    }
    @keyframes fadeIn { from{opacity:0;transform:translateY(28px);}to{opacity:1;transform:translateY(0);} }

    /* Back button */
    .back-btn {
      display:inline-flex;align-items:center;gap:8px;
      margin-bottom:36px;padding:12px 28px;
      background:linear-gradient(135deg,var(--c-pri),var(--c-lgt));
      color:#fff;text-decoration:none;border-radius:30px;
      font-weight:700;font-size:1rem;
      box-shadow:0 4px 15px rgba(26,79,168,.3);
      transition:all .35s cubic-bezier(.175,.885,.32,1.275);
    }
    .back-btn:hover { transform:translateY(-4px) scale(1.02); box-shadow:0 8px 25px rgba(26,79,168,.5); }

    /* Headings */
    h1.page-title {
      text-align:center;color:var(--c-pri);font-size:2.3rem;font-weight:900;
      margin-bottom:40px;padding-bottom:18px;
      border-bottom:3px solid transparent;
      border-image:linear-gradient(to right,transparent,rgba(26,79,168,.35),transparent) 1;
    }
    h2.section-heading {
      color:var(--c-pri);font-size:1.5rem;font-weight:800;
      margin:48px 0 14px;padding-left:16px;border-left:5px solid var(--c-acc);
      word-break:break-word;
    }
    h3.sub-heading {
      color:#1e40af;font-size:1.1rem;font-weight:700;
      margin:26px 0 10px;padding-left:12px;border-left:3px solid var(--c-lgt);
      word-break:break-word;
    }
    p {
      line-height:1.85;margin-bottom:14px;font-size:1.02rem;
      text-align:justify;word-break:break-word;overflow-wrap:anywhere;
    }

    /* Clickable links from document */
    .doc-link {
      color: var(--c-lgt);
      font-weight: 500;
      text-decoration: none;
      border-bottom: 1px solid rgba(59,130,246,.4);
      word-break: break-all;
      overflow-wrap: anywhere;
      transition: color .2s, border-color .2s;
    }
    .doc-link:hover {
      color: var(--c-pri);
      border-bottom-color: var(--c-pri);
    }

    /* Table wrapper — scrolls horizontally, never overflows page */
    .tbl-wrap {
      width: 100%;
      overflow-x: auto;
      margin: 24px 0 36px;
      border-radius: 14px;
      box-shadow: 0 6px 20px rgba(26,79,168,.1);
    }

    /* Premium tables — auto column sizing so content-heavy cells expand */
    .sp-table {
      width: 100%;
      min-width: 700px;
      border-collapse: collapse;
      font-size: .92rem;
      table-layout: auto;          /* columns size by content */
    }
    /* Give narrow helper columns a fixed small width */
    .sp-table td:nth-child(1),
    .sp-table th:nth-child(1) { width: 14%; }
    .sp-table td:nth-child(2),
    .sp-table th:nth-child(2) { width: 8%; }
    /* Main content column (3rd) gets the rest — expands automatically */
    .sp-table td:nth-child(3),
    .sp-table th:nth-child(3) { width: auto; min-width: 340px; }
    .sp-table td:nth-child(4),
    .sp-table th:nth-child(4) { width: 16%; }
    .sp-table td:nth-child(5),
    .sp-table th:nth-child(5) { width: 12%; }
    .sp-table th {
      background: linear-gradient(135deg,#1a4fa8,#3b82f6);
      color: #fff; font-weight:700;
      padding: 14px 18px; text-align:left;
      border: 1px solid rgba(255,255,255,.2);
      font-size: .88rem; vertical-align:top;
      word-break: break-word; overflow-wrap: anywhere;
      white-space: normal;
    }
    .sp-table td {
      padding: 14px 18px; border:1px solid #e2e8f0;
      vertical-align:top; line-height:1.85; background:#fff;
      word-break: break-word; overflow-wrap: anywhere;
      white-space: normal;
    }
    .sp-table tr:nth-child(even) td { background:#f8fafc; }
    .sp-table tr:hover td { background:#eff6ff; transition:background .18s; }

    /* Links inside table cells */
    .sp-table .doc-link { font-size:.82rem; }

    @media(max-width:900px) {
      .lp-wrap { padding:28px 18px; }
    }
    @media(max-width:700px) {
      .lp-wrap { padding:20px 12px; }
      h1.page-title { font-size:1.6rem; }
      .sp-table { font-size:.78rem; min-width:500px; }
      .sp-table th,.sp-table td { padding:10px 12px; }
    }
  </style>
</head>
<body>
  <div class="orb o1" aria-hidden="true"></div>
  <div class="orb o2" aria-hidden="true"></div>
  <div class="fl" aria-hidden="true">
    <span style="--d:0s;--x:8%;">Ә</span>
    <span style="--d:3s;--x:22%;">Ғ</span>
    <span style="--d:7s;--x:38%;">Қ</span>
    <span style="--d:1s;--x:55%;">Ң</span>
    <span style="--d:5s;--x:70%;">Ө</span>
    <span style="--d:9s;--x:83%;">Ұ</span>
    <span style="--d:2s;--x:93%;">Ү</span>
  </div>

  <div class="lp-wrap">
    <a href="index.html" class="back-btn">&#8592; Басты бетке қайту</a>
''' + body_html + '''
  </div>
</body>
</html>'''

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(full_html)

print(f"Done — {len(full_html):,} bytes → lesson_plans.html")
