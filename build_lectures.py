import sys, json, html as html_mod

sys.stdout.reconfigure(encoding='utf-8')

json_path = r'c:\Users\User\Desktop\Жанар сс\lectures_content.json'
out_path  = r'c:\Users\User\Desktop\Жанар сс\lectures.html'

with open(json_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

meta = {
    1:  ("Алаш идеясы",                         "Жаңа атаулар емлесі",         "Тарих · Орфография"),
    2:  ("Ахмет Байтұрсынұлы кім?",              "Будан сөздер емлесі",          "Тұлға · Емле"),
    3:  ("Алаш арыстары тіл туралы",             "Діни мазмұндағы сөздер",       "Мәдениет · Лексика"),
    4:  ("Музыканың үлкен кітабы",               "Орыс тілінен енген сөздер",    "Өнер · Кірме сөздер"),
    5:  ("Білім жарысы",                          "Тіркесті сөздер емлесі",       "Оқу · Орфография"),
    6:  ("Қазақ мәдениеті: заңғар биік",         "Интонация. Пауза",             "Мәдениет · Фонетика"),
    7:  ("Мағжан мен Жүсіпбек",                  "Ритм",                         "Әдебиет · Поэзия"),
    8:  ("Отырар өркениеті",                      "Тембр",                        "Тарих · Фонетика"),
    9:  ("ТМД елдерінің тарихы",                  "Көркем әдебиет тілі",          "Тарих · Стиль"),
    10: ("Еуразиялық Одақ: болашақ стратегиясы", "Грамматикалық норма",          "Саясат · Грамматика"),
    11: ("Қаныш Сәтбаев ғылым-білім туралы",    "Көркем әдебиет стилі",         "Тұлға · Стиль"),
    12: ("Адам капиталы",                          "Публицистикалық және ғылыми стильдер", "Экономика · Стиль"),
    13: ("Тілдің пайда болуы туралы ілім",        "Тілдік норма",                 "Тіл тарихы · Норма"),
    14: ("Байлық пен кедейлік",                   "Сөзжасам",                     "Қоғам · Лексика"),
    15: ("Қазақстандағы әлеуметтік топтар",       "Туынды сөздер",                "Қоғам · Сөзжасам"),
    16: ("Ғаламдағы ғажайып ғимараттар",          "Сөз байланысының түрлері",     "Сәулет · Синтаксис"),
    17: ("Қожа Ахмет Ясауи кесенесі",             "Сөйлем",                       "Тарих · Синтаксис"),
    18: ("Киіз үйдің түрлері",                    "Сөйлемнің түрлері",            "Мәдениет · Синтаксис"),
    19: ("Әлемдік саясат",                         "Нүкте",                        "Саясат · Пунктуация"),
    20: ("Жаһандану: пайдасы мен зияны",          "Көп нүкте",                    "Қоғам · Пунктуация"),
    21: ("Әлемдік саясаттың көшбасшылары",        "Үтір",                         "Саясат · Пунктуация"),
    22: ("Шешендік өнер тарихы",                  "Нүктелі үтір",                 "Риторика · Пунктуация"),
    23: ("Шешендік сөздердің зерттелуі",          "Жақша",                        "Риторика · Пунктуация"),
    24: ("Сөйлеу мәдениеті",                      "Төл сөз бен автор сөз",        "Мәдениет · Синтаксис"),
}

# Build modal content for each lecture (limit to reasonable amount)
def build_content(lines, limit=60):
    result = []
    for line in lines[:limit]:
        line = line.strip()
        if not line or len(line) < 4:
            continue
        escaped = html_mod.escape(line)
        result.append(f'<p>{escaped}</p>')
    return '\n'.join(result)

# Build cards JS data
cards_js_parts = []
for num_str in sorted(data.keys(), key=lambda x: int(x)):
    num = int(num_str)
    lines = data[num_str]
    m = meta.get(num, (f"Лекция {num}", "", ""))
    main, sub, tag = m
    # limit content to 50 lines max so page doesn't get huge
    content_lines = [l.strip() for l in lines if l.strip() and len(l.strip()) > 3]
    content_html = build_content(content_lines, 55)
    content_html_escaped = content_html.replace('`', "'").replace('\\', '\\\\')
    cards_js_parts.append(f"""  {{
    num: {num},
    main: `{main}`,
    sub: `{sub}`,
    tag: `{tag}`,
    content: `{content_html_escaped}`
  }}""")

cards_js = 'const lectures = [\n' + ',\n'.join(cards_js_parts) + '\n];'

html_out = '''<!DOCTYPE html>
<html lang="kk">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Лекция материалдары – Тіл WIKI</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700;900&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="style.css" />
  <style>
    :root {
      --c-primary: #1a4fa8;
      --c-light: #3b82f6;
      --c-accent: #f97316;
      --c-bg1: #e8f0fe;
      --c-bg2: #d0e4ff;
      --c-card: rgba(255,255,255,0.9);
      --c-muted: #64748b;
      --c-text: #1e293b;
      --shadow: 0 8px 32px rgba(26,79,168,0.14);
      --radius: 18px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: \'Roboto\', sans-serif;
      background: linear-gradient(135deg, var(--c-bg1) 0%, var(--c-bg2) 100%);
      min-height: 100vh;
      color: var(--c-text);
      overflow-x: hidden;
    }
    /* Orbs */
    .orb { position:fixed; border-radius:50%; filter:blur(80px); opacity:0.32; pointer-events:none; z-index:0; animation:floatOrb 12s ease-in-out infinite alternate; }
    .orb-1 { width:420px;height:420px;background:radial-gradient(circle,#6ea8ff,#1a4fa8);top:-100px;left:-120px; }
    .orb-2 { width:340px;height:340px;background:radial-gradient(circle,#fbbf24,#f97316);bottom:0;right:-80px;animation-delay:4s; }
    .orb-3 { width:260px;height:260px;background:radial-gradient(circle,#a78bfa,#7c3aed);top:45%;left:78%;animation-delay:8s; }
    @keyframes floatOrb { from{transform:translate(0,0) scale(1);}to{transform:translate(28px,36px) scale(1.07);} }
    /* Floating letters */
    .fl { position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:0;overflow:hidden; }
    .fl span { position:absolute;font-size:3.5rem;font-weight:900;color:var(--c-primary);opacity:0.055;bottom:-80px;left:var(--x,50%);animation:riseUp 14s ease-in infinite;animation-delay:var(--d,0s); }
    @keyframes riseUp { 0%{transform:translateY(0) rotate(0deg);opacity:0;}10%{opacity:0.055;}90%{opacity:0.03;}100%{transform:translateY(-110vh) rotate(28deg);opacity:0;} }
    /* Wrapper */
    .pw { position:relative;z-index:1;max-width:1100px;margin:0 auto;padding:40px 24px 80px; }
    /* Back btn */
    .back-btn { display:inline-flex;align-items:center;gap:8px;padding:12px 28px;background:linear-gradient(135deg,var(--c-primary),var(--c-light));color:#fff;text-decoration:none;border-radius:40px;font-weight:700;font-size:.95rem;letter-spacing:.5px;box-shadow:0 4px 18px rgba(26,79,168,.35);transition:all .35s cubic-bezier(.175,.885,.32,1.275);margin-bottom:36px; }
    .back-btn:hover { transform:translateY(-4px) scale(1.03);box-shadow:0 10px 28px rgba(26,79,168,.48); }
    /* Title */
    .page-title { text-align:center;font-size:clamp(1.8rem,4vw,2.8rem);font-weight:900;color:var(--c-primary);letter-spacing:1px;margin-bottom:8px;line-height:1.2; }
    .page-sub { text-align:center;color:var(--c-muted);font-size:1rem;margin-bottom:40px; }
    /* Nav */
    .nav-box { background:var(--c-card);backdrop-filter:blur(18px);border-radius:var(--radius);padding:26px 28px;box-shadow:var(--shadow);border:1px solid rgba(255,255,255,.6);margin-bottom:38px;animation:fadeUp .6s ease-out forwards; }
    .nav-label { font-size:.8rem;font-weight:700;text-transform:uppercase;letter-spacing:1.5px;color:var(--c-muted);margin-bottom:16px; }
    .num-grid { display:flex;flex-wrap:wrap;gap:10px;align-items:center; }
    .all-btn { padding:10px 22px;border-radius:12px;border:2px solid var(--c-primary);background:transparent;color:var(--c-primary);font-weight:700;font-size:.9rem;cursor:pointer;transition:all .25s ease; }
    .all-btn:hover,.all-btn.active { background:linear-gradient(135deg,var(--c-primary),var(--c-light));color:#fff;border-color:transparent;box-shadow:0 4px 14px rgba(26,79,168,.35); }
    .num-btn { width:46px;height:46px;border-radius:12px;border:2px solid transparent;background:linear-gradient(135deg,#e8f0fe,#d0e4ff);color:var(--c-primary);font-weight:700;font-size:.95rem;cursor:pointer;transition:all .25s ease;display:flex;align-items:center;justify-content:center; }
    .num-btn:hover { background:linear-gradient(135deg,var(--c-primary),var(--c-light));color:#fff;transform:translateY(-3px);box-shadow:0 6px 16px rgba(26,79,168,.35); }
    .num-btn.active { background:linear-gradient(135deg,var(--c-primary),var(--c-light));color:#fff;box-shadow:0 6px 20px rgba(26,79,168,.45);transform:translateY(-3px) scale(1.08); }
    /* Cards */
    .cards-grid { display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:22px; }
    .lec-card { background:var(--c-card);backdrop-filter:blur(16px);border-radius:var(--radius);padding:24px 24px 20px;box-shadow:var(--shadow);border:1px solid rgba(255,255,255,.55);transition:all .35s cubic-bezier(.175,.885,.32,1.275);animation:fadeUp .5s ease-out forwards;opacity:0;display:flex;flex-direction:column;gap:14px;cursor:pointer;position:relative;overflow:hidden; }
    .lec-card::before { content:"";position:absolute;top:0;left:0;width:5px;height:100%;background:linear-gradient(to bottom,var(--c-primary),var(--c-light));border-radius:4px 0 0 4px; }
    .lec-card:hover { transform:translateY(-7px) scale(1.015);box-shadow:0 20px 42px rgba(26,79,168,.2); }
    .lec-card.hidden { display:none; }
    .card-num { display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:10px;background:linear-gradient(135deg,var(--c-primary),var(--c-light));color:#fff;font-weight:900;font-size:1rem;box-shadow:0 4px 12px rgba(26,79,168,.35);flex-shrink:0; }
    .card-header { display:flex;align-items:center;gap:14px; }
    .card-topics { flex:1; }
    .card-main { font-size:1rem;font-weight:700;color:var(--c-primary);line-height:1.35;margin-bottom:4px; }
    .card-sub { font-size:.82rem;color:var(--c-accent);font-weight:600;letter-spacing:.3px; }
    .card-divider { height:1px;background:linear-gradient(to right,transparent,rgba(26,79,168,.2),transparent); }
    .card-tag { display:inline-block;padding:4px 12px;border-radius:20px;background:rgba(26,79,168,.08);color:var(--c-primary);font-size:.78rem;font-weight:600;letter-spacing:.3px; }
    .card-read { display:inline-flex;align-items:center;gap:6px;font-size:.82rem;font-weight:700;color:var(--c-light);margin-top:2px; }
    @keyframes fadeUp { from{opacity:0;transform:translateY(24px);}to{opacity:1;transform:translateY(0);} }

    /* ── MODAL ─────────────────────────────────────────────── */
    .modal-overlay { position:fixed;inset:0;background:rgba(15,23,42,.65);backdrop-filter:blur(8px);z-index:1000;display:flex;align-items:center;justify-content:center;padding:20px;opacity:0;pointer-events:none;transition:opacity .3s ease; }
    .modal-overlay.open { opacity:1;pointer-events:all; }
    .modal-box { background:#fff;border-radius:24px;width:100%;max-width:780px;max-height:88vh;display:flex;flex-direction:column;box-shadow:0 30px 80px rgba(0,0,0,.25);transform:translateY(40px) scale(.97);transition:transform .35s cubic-bezier(.175,.885,.32,1.275); overflow: hidden; }
    .modal-overlay.open .modal-box { transform:translateY(0) scale(1); }
    .modal-head { padding:24px 28px 18px;border-bottom:1px solid #e2e8f0;display:flex;align-items:flex-start;gap:16px;flex-shrink:0; }
    .modal-num { display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:12px;background:linear-gradient(135deg,var(--c-primary),var(--c-light));color:#fff;font-weight:900;font-size:1.15rem;box-shadow:0 4px 14px rgba(26,79,168,.35);flex-shrink:0; }
    .modal-titles { flex:1; }
    .modal-title-main { font-size:1.2rem;font-weight:800;color:var(--c-primary);line-height:1.3; }
    .modal-title-sub { font-size:.92rem;color:var(--c-accent);font-weight:600;margin-top:3px; }
    .modal-close { width:36px;height:36px;border-radius:50%;border:none;background:#f1f5f9;color:#64748b;font-size:1.2rem;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all .2s ease;flex-shrink:0; }
    .modal-close:hover { background:#e2e8f0;color:#1e293b;transform:rotate(90deg); }
    .modal-body { padding:24px 28px;overflow-y:auto;flex:1; }
    .modal-body p { margin-bottom:12px;line-height:1.72;font-size:.97rem;color:#334155; }
    .modal-body p:first-child { font-weight:700;color:var(--c-primary);font-size:1.02rem; }
    @media(max-width:600px) { .num-btn{width:40px;height:40px;font-size:.88rem;} .cards-grid{grid-template-columns:1fr;} .modal-box{border-radius:16px;} .modal-head{padding:18px 20px 14px;} .modal-body{padding:18px 20px;} }
  </style>
</head>
<body>
  <div class="orb orb-1" aria-hidden="true"></div>
  <div class="orb orb-2" aria-hidden="true"></div>
  <div class="orb orb-3" aria-hidden="true"></div>
  <div class="fl" aria-hidden="true">
    <span style="--x:8%;--d:0s">Ә</span><span style="--x:22%;--d:3s">Ғ</span>
    <span style="--x:38%;--d:7s">Қ</span><span style="--x:55%;--d:1s">Ң</span>
    <span style="--x:70%;--d:5s">Ө</span><span style="--x:83%;--d:9s">Ұ</span>
    <span style="--x:93%;--d:2s">Ү</span><span style="--x:48%;--d:11s">І</span>
  </div>

  <div class="pw">
    <a href="index.html" class="back-btn">&#8592; Басты бетке қайту</a>
    <h1 class="page-title">📚 Лекция материалдары</h1>
    <p class="page-sub">Барлығы 24 сабақ · Қазақ тілі · 10-сынып · Лекцияны ашу үшін басыңыз</p>

    <div class="nav-box">
      <div class="nav-label">🔢 Лекцияны нөмірімен тандаңыз</div>
      <div class="num-grid" id="num-grid">
        <button class="all-btn active" id="all-btn" onclick="filterLecture(\'all\')">Барлығы</button>
      </div>
    </div>

    <div class="cards-grid" id="cards-grid"></div>
  </div>

  <!-- Modal -->
  <div class="modal-overlay" id="modal-overlay" onclick="closeModal(event)">
    <div class="modal-box" id="modal-box">
      <div class="modal-head">
        <div class="modal-num" id="modal-num">1</div>
        <div class="modal-titles">
          <div class="modal-title-main" id="modal-title-main"></div>
          <div class="modal-title-sub" id="modal-title-sub"></div>
        </div>
        <button class="modal-close" onclick="closeModalDirect()" aria-label="Жабу">&#10005;</button>
      </div>
      <div class="modal-body" id="modal-body"></div>
    </div>
  </div>

  <script>
''' + cards_js + '''

    const grid    = document.getElementById('cards-grid');
    const numGrid = document.getElementById('num-grid');

    // Build num buttons
    lectures.forEach(lec => {
      const btn = document.createElement('button');
      btn.className = 'num-btn';
      btn.id = `nb-${lec.num}`;
      btn.textContent = lec.num;
      btn.onclick = () => filterLecture(lec.num);
      numGrid.appendChild(btn);
    });

    // Build cards
    lectures.forEach((lec, i) => {
      const card = document.createElement('div');
      card.className = 'lec-card';
      card.id = `lc-${lec.num}`;
      card.style.animationDelay = `${(i % 12) * 0.05 + 0.05}s`;
      card.innerHTML = `
        <div class="card-header">
          <div class="card-num">${lec.num}</div>
          <div class="card-topics">
            <div class="card-main">${lec.main}</div>
            <div class="card-sub">${lec.sub}</div>
          </div>
        </div>
        <div class="card-divider"></div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span class="card-tag">${lec.tag}</span>
          <span class="card-read">Ашу &#8594;</span>
        </div>
      `;
      card.onclick = () => openModal(lec.num);
      grid.appendChild(card);
    });

    // Filter
    function filterLecture(num) {
      document.getElementById('all-btn').classList.toggle('active', num === 'all');
      lectures.forEach(lec => {
        document.getElementById(`nb-${lec.num}`)?.classList.toggle('active', num === lec.num);
        const c = document.getElementById(`lc-${lec.num}`);
        if (num === 'all' || num === lec.num) { c.classList.remove('hidden'); }
        else { c.classList.add('hidden'); }
      });
      if (num !== 'all') {
        document.getElementById(`lc-${num}`)?.scrollIntoView({behavior:'smooth',block:'center'});
      }
    }

    // Modal
    const overlay = document.getElementById('modal-overlay');
    function openModal(num) {
      const lec = lectures.find(l => l.num === num);
      if (!lec) return;
      document.getElementById('modal-num').textContent = num;
      document.getElementById('modal-title-main').textContent = lec.main;
      document.getElementById('modal-title-sub').textContent = lec.sub;
      document.getElementById('modal-body').innerHTML = lec.content;
      overlay.classList.add('open');
      document.body.style.overflow = 'hidden';
    }
    function closeModalDirect() {
      overlay.classList.remove('open');
      document.body.style.overflow = '';
    }
    function closeModal(e) {
      if (e.target === overlay) closeModalDirect();
    }
    document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModalDirect(); });
  </script>
</body>
</html>'''

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(html_out)

print(f"Done! lectures.html written ({len(html_out)} bytes)")
