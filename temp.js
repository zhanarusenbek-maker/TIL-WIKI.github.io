
    /* в”Ђв”Ђ Optional Auth guard & user bar for inclusive.html в”Ђв”Ђ */
    (function() {
      if (typeof TilWikiAuth === 'undefined') return;
      const s = TilWikiAuth.getSession();
      
      // Admin should be redirected
      if (s && s.role === 'admin') { window.location.href = 'admin.html'; return; }

      // Inject floating user bar
      const bar = document.createElement('div');
      bar.style.cssText = [
        'position:fixed;top:12px;right:16px;z-index:99999;',
        'display:flex;align-items:center;gap:10px;',
        'background:rgba(5,150,105,.85);backdrop-filter:blur(12px);',
        'border:1px solid rgba(255,255,255,.25);border-radius:30px;',
        'padding:8px 18px;font-size:.82rem;font-weight:700;color:#fff;',
        'box-shadow:0 4px 16px rgba(5,150,105,.4);'
      ].join('');
      
      if (s) {
        bar.innerHTML = `
          <span>рџ‘¤ ${s.name}</span>
          <button onclick="TilWikiAuth.logout()" style="background:rgba(255,255,255,.2);border:none;color:#fff;padding:4px 12px;border-radius:20px;cursor:pointer;font-weight:700;font-size:.78rem;">РЁС‹Т“Сѓ</button>
        `;
      } else {
        // Guest mode
        bar.innerHTML = `
          <span>рџ‘¤ ТљРѕРЅР°Т›</span>
          <button onclick="window.location.href='login.html'" style="background:linear-gradient(135deg,#ffd166,#f97316);border:none;color:#0d2e6e;padding:6px 14px;border-radius:20px;cursor:pointer;font-weight:800;font-size:.8rem;box-shadow:0 4px 10px rgba(249,115,22,.3);transition:transform .2s;">РљС–СЂСѓ в†’</button>
        `;
      }
      document.body.appendChild(bar);

      // Track open lecture for activity logging
      const origOpen = window.openModal;
      window.openModal = function(num) {
        if (origOpen) origOpen(num);
        const lec = (typeof lectures !== 'undefined') ? lectures.find(l => l.num === num) : null;
        _currentLec = lec || { num, main: 'Р›РµРєС†РёСЏ в„–' + num };
      };
    })();
  
