/**
 * ТІЛ WIKI — Скрипт специальных возможностей и интерактивности
 * Комментарии на русском языке
 */

'use strict';

/* ============================================================
   1. УПРАВЛЕНИЕ РАЗМЕРОМ ШРИФТА
   ============================================================ */

// Размер шрифта: минимум 14px, максимум 32px, шаг 2px
const FONT_SIZE_STEP = 2;
const FONT_SIZE_MIN  = 14;
const FONT_SIZE_MAX  = 32;

/**
 * Изменяет корневой размер шрифта.
 * @param {number} direction - +1 для увеличения, -1 для уменьшения
 */
function changeFontSize(direction) {
  const html = document.documentElement;

  // Считываем текущий размер из стиля или из вычисленного значения
  const currentStr = html.style.fontSize || getComputedStyle(html).fontSize;
  const current = parseFloat(currentStr) || 20;

  // Вычисляем новый размер с ограничением
  const next = Math.min(FONT_SIZE_MAX, Math.max(FONT_SIZE_MIN, current + direction * FONT_SIZE_STEP));

  html.style.fontSize = next + 'px';

  // Сохраняем в localStorage для запоминания между сессиями
  localStorage.setItem('til-wiki-font-size', next);

  // Объявляем изменение для скринридеров
  announceToScreenReader(`Шрифт өлшемі: ${next} пиксель`);
}

/* ============================================================
   2. ВЫСОКОКОНТРАСТНЫЙ РЕЖИМ
   ============================================================ */

/**
 * Переключает высококонтрастный режим.
 */
function toggleContrast() {
  const body = document.body;
  const btn  = document.getElementById('btn-contrast');
  const isActive = body.classList.toggle('high-contrast');

  // Обновляем aria-pressed для программных читалок
  btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');

  // Добавляем или убираем визуальный класс кнопки
  btn.classList.toggle('active', isActive);

  // Сохраняем предпочтение
  localStorage.setItem('til-wiki-contrast', isActive ? '1' : '0');

  announceToScreenReader(isActive ? 'Жоғары контраст қосылды' : 'Жоғары контраст өшірілді');
}

/* ============================================================
   4. МОДАЛЬНОЕ ОКНО (Modal Dialog)
   ============================================================ */

// Контент для каждого раздела
const MODAL_CONTENT = {
  'copyright': {
    title: '© Авторлық құқық, плагиат, ISBN',
    body: `
      <!-- PDF ҚҰЖАТ БӨЛІМІ (СВЕРХУ ОТДЕЛЬНАЯ СЕКЦИЯ) -->
      <div style="background: rgba(26, 79, 168, 0.08); padding: 20px; border-radius: 12px; margin-bottom: 25px; border-left: 5px solid var(--clr-primary);">
        <h3 style="margin-top: 0; color: var(--clr-primary); font-size: 1.3rem;">М. Мәметова атындағы Қызылорда педагогикалық жоғары колледжі</h3>
        <p style="margin-bottom: 15px; font-size: 0.95rem;">Колледждің нормативтік-құқықтық және дербес паспорты.</p>
        <button onclick="openPdfModal('М.Мэметова атындаты Кызылорда педагогикалык жогары.pdf')" style="padding: 10px 20px; background: var(--clr-primary); color: #fff; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; display: inline-flex; align-items: center; gap: 8px; font-size: 0.95rem; box-shadow: 0 4px 10px rgba(26,79,168,0.3); transition: transform 0.2s, box-shadow 0.2s;" onmouseover="this.style.transform='translateY(-2px)';" onmouseout="this.style.transform='translateY(0)';">
          <span class="icon" aria-hidden="true">📄</span>
          Құжатты мини-бетте ашу
        </button>
      </div>

      <div style="background: rgba(26, 79, 168, 0.08); padding: 20px; border-radius: 12px; margin-bottom: 25px; border-left: 5px solid var(--clr-primary);">
        <h3 style="margin-top: 0; color: var(--clr-primary); font-size: 1.3rem;">ISBN куәлігі</h3>
        <p style="margin-bottom: 15px; font-size: 0.95rem;">Оқу-әдістемелік кешеннің ISBN тіркеу куәлігі.</p>
        <button onclick="openPdfModal('isbn.pdf')" style="padding: 10px 20px; background: var(--clr-primary); color: #fff; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; display: inline-flex; align-items: center; gap: 8px; font-size: 0.95rem; box-shadow: 0 4px 10px rgba(26,79,168,0.3); transition: transform 0.2s, box-shadow 0.2s;" onmouseover="this.style.transform='translateY(-2px)';" onmouseout="this.style.transform='translateY(0)';">
          <span class="icon" aria-hidden="true">📄</span>
          Құжатты мини-бетте ашу
        </button>
      </div>

      <div style="background: rgba(26, 79, 168, 0.08); padding: 20px; border-radius: 12px; margin-bottom: 25px; border-left: 5px solid var(--clr-primary);">
        <h3 style="margin-top: 0; color: var(--clr-primary); font-size: 1.3rem;">Тютебаева Жанар Усенбековна — Сертификат</h3>
        <p style="margin-bottom: 15px; font-size: 0.95rem;">Авторлық құқық бойынша берілген сертификат (2025).</p>
        <button onclick="openPdfModal('Certificate_22_20251127_Тютебаева_Жанар_Усенбековна.pdf')" style="padding: 10px 20px; background: var(--clr-primary); color: #fff; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; display: inline-flex; align-items: center; gap: 8px; font-size: 0.95rem; box-shadow: 0 4px 10px rgba(26,79,168,0.3); transition: transform 0.2s, box-shadow 0.2s;" onmouseover="this.style.transform='translateY(-2px)';" onmouseout="this.style.transform='translateY(0)';">
          <span class="icon" aria-hidden="true">📄</span>
          Құжатты мини-бетте ашу
        </button>
      </div>
      
      <h3>Авторлық құқық туралы</h3>
      <p>
        Авторлық құқық — зияткерлік меншікті қорғайтын заңды тетік.
        Оқу материалдарын жасаушы педагог өз еңбегін авторлық құқықпен қорғай алады.
      </p>
      <h3>Плагиатқа қарсы ережелер</h3>
      <ul>
        <li>Басқа автордың мәтінін сілтемесіз пайдалану тыйым салынады</li>
        <li>Дәйексөздерге дереккөзді міндетті түрде көрсетіңіз</li>
        <li>Оригиналды мазмұн жасаңыз немесе лицензиясы ашық материалдарды пайдаланыңыз</li>
        <li>Плагиат академиялық тәртіп бұзушылық болып саналады</li>
      </ul>
      <h3>ISBN туралы</h3>
      <p>
        ISBN (International Standard Book Number) — кітаптың бірегей сандық идентификаторы.
        Оқулықтар мен оқу-әдістемелік кешендерді шығару үшін ISBN алу міндетті.
      </p>
      <div style="margin-top: 30px; text-align: center;">
        <a href="copyright.html" target="_blank" class="full-read-link" style="padding: 15px 30px; font-size: 1.1rem; display: inline-flex; align-items: center; gap: 10px; background: var(--clr-primary); color: #fff; text-decoration: none; border-radius: 30px; font-weight: 700; box-shadow: 0 4px 15px rgba(26, 79, 168, 0.4);">
          <span class="icon">📄</span>
          <span>Жоба паспортын толық оқу</span>
        </a>
      </div>
    `
  },
  'normative': {
    title: '📋 Нормативтік құжаттар',
    body: `
      <h3>Негізгі нормативтік актілер</h3>
      <ul>
        <li>Қазақстан Республикасының «Білім туралы» Заңы</li>
        <li>Қазақ тілі пәнінің оқу бағдарламасы (жалпы білім беретін пән)</li>
        <li>Педагог мәртебесі туралы Заң</li>
        <li>Инклюзивті білім беру стандарттары</li>
      </ul>
      <h3>Ішкі ережелер мен нұсқаулықтар</h3>
      <ul>
        <li>Сабақты жоспарлау нұсқаулығы</li>
        <li>Бағалау критерийлері мен рубрикалар</li>
        <li>Оқушылардың жетістіктерін тіркеу тәртібі</li>
      </ul>
      <p class="modal-badge">⏳ Материал толықтырылуда</p>
    `
  },
  'lesson-plans': {
    title: '📝 Сабақ жоспарлары',
    body: `
      <h3>Ұзақ мерзімді жоспарлар</h3>
      <p>
        Семестр немесе оқу жылына арналған тематикалық жоспарлар.
        Тақырыптар мен сабақ санын реттейді.
      </p>
      <h3>Қысқа мерзімді жоспарлар (ҚМЖ)</h3>
      <ul>
        <li>Бір сабаққа арналған толық жоспар</li>
        <li>Мақсат пен міндеттер бөлімі</li>
        <li>Дифференциалды тапсырмалар</li>
        <li>Бағалау критерийлері</li>
        <li>ЕББҚ оқушыларына арналған бейімдеу</li>
      </ul>
      <h3>Интерактивті сабақтар</h3>
      <p>
        Цифрлық технологияларды пайдаланатын сабақ жоспарлары:
        презентациялар, бейнематериалдар, онлайн тест жасаушылар.
      </p>
      
      <div style="margin-top: 30px; text-align: center;">
        <a href="lesson_plans.html" target="_blank" class="full-read-link" style="padding: 15px 30px; font-size: 1.1rem; display: inline-flex; align-items: center; gap: 10px; background: var(--clr-primary); color: #fff; text-decoration: none; border-radius: 30px; font-weight: 700; box-shadow: 0 4px 15px rgba(26, 79, 168, 0.4);">
          <span class="icon">📝</span>
          <span>Сабақ жоспарларын толық оқу</span>
        </a>
      </div>
    `
  },
  'lectures': {
    title: '🎓 Лекция материалдары',
    body: `
      <h3>Дәріс конспектілері</h3>
      <p>
        Қазақ тілі пәніндегі негізгі тақырыптар бойынша
        толық дәріс жазбалары мен конспектілер.
      </p>
      <h3>Тақырыптар бойынша бөлімдер</h3>
      <ul>
        <li>Қазақ тілінің фонетикасы</li>
        <li>Сөзжасам және морфология</li>
        <li>Синтаксис негіздері</li>
        <li>Стилистика және пунктуация</li>
        <li>Мәтін түрлері: сипаттама, баяндау, пайымдау</li>
      </ul>
      <h3>Мультимедиялық материалдар</h3>
      <p>
        Презентациялар мен схемалар, инфографиктер,
        аудио-бейне дидактикалық материалдар.
      </p>
      
      <div style="margin-top: 30px; text-align: center;">
        <a href="lectures.html" target="_blank" class="full-read-link" style="padding: 15px 30px; font-size: 1.1rem; display: inline-flex; align-items: center; gap: 10px; background: var(--clr-primary); color: #fff; text-decoration: none; border-radius: 30px; font-weight: 700; box-shadow: 0 4px 15px rgba(26, 79, 168, 0.4);">
          <span class="icon">📖</span>
          <span>Лекция материалдарын толық оқу</span>
        </a>
      </div>
    `
  },
  'checklists': {
    title: '✅ Чек-парақтар',
    body: `
      <h3>Чек-парақ дегеніміз не?</h3>
      <p>
        Чек-парақ — оқушының белгілі бір дағды немесе
        тапсырманы орындауын бақылауға арналған тізім.
        Өзін-өзі бағалауда да, мұғалім бағалауында да қолданылады.
      </p>
      <h3>Дайын чек-парақтар</h3>
      <ul>
        <li>Эссе жазу чек-парағы</li>
        <li>Ауызша жауап бағалау чек-парағы</li>
        <li>Топтық жобаны бағалау чек-парағы</li>
        <li>Оқу мақсаттарына жету чек-парағы</li>
      </ul>
      <h3>Рубрикалар</h3>
      <p>
        Рубрика — критерийлер мен баллдар жүйесін
        нақты сипаттайтын бағалау кестесі.
      </p>
      
      <div style="margin-top: 30px; text-align: center;">
        <a href="checklists.html" target="_blank" class="full-read-link" style="padding: 15px 30px; font-size: 1.1rem; display: inline-flex; align-items: center; gap: 10px; background: var(--clr-primary); color: #fff; text-decoration: none; border-radius: 30px; font-weight: 700; box-shadow: 0 4px 15px rgba(26, 79, 168, 0.4);">
          <span class="icon">✅</span>
          <span>Чек-парақтарды толық оқу</span>
        </a>
      </div>
    `
  },
  'inclusive': {
    title: '♿ ЕББҚ білім алушылар үшін',
    body: `
      <h3>ЕББҚ — Ерекше білім берудегі қажеттіліктері</h3>
      <p>
        Бұл бөлім ерекше білім берудегі қажеттіліктері бар
        оқушыларға арнайы бейімделген лекция материалдарын қамтиды.
        Барлығы <strong>24 лекция</strong> — толық мазмұнымен.
      </p>
      <h3>Бейімдеу принциптері</h3>
      <ul>
        <li>Материалды оқушының даму ерекшелігіне сай икемдеу</li>
        <li>Нақты нұсқаулықтар мен мысалдар қолдану</li>
        <li>Кезеңдік тапсырмалар арқылы жүктемені реттеу</li>
        <li>Балама бағалау тәсілдерін пайдалану</li>
        <li>Көрнекі-дидактикалық материалдарды кеңінен қолдану</li>
      </ul>
      <h3>Лекция тақырыптары (24 сабақ)</h3>
      <ul>
        <li>№1 – Алаш идеясы. Жаңа атаулар емлесі</li>
        <li>№2 – Ахмет Байтұрсынұлы. Будан сөздер емлесі</li>
        <li>№3 – Мағжан Жұмабаев. Фонетикалық заңдылықтар</li>
        <li>№4 – Жүсіпбек Аймауытов. Сөз таптары</li>
        <li>№5 – Жазушы тілі. Қос сөздер емлесі</li>
        <li>№6–24 – Барлық тақырыптар толық беттеде</li>
      </ul>

      <div style="margin-top: 30px; text-align: center;">
        <a href="inclusive.html" target="_blank" class="full-read-link" style="padding: 15px 30px; font-size: 1.1rem; display: inline-flex; align-items: center; gap: 10px; background: linear-gradient(135deg,#059669,#10b981); color: #fff; text-decoration: none; border-radius: 30px; font-weight: 700; box-shadow: 0 4px 15px rgba(5,150,105,0.4);">
          <span class="icon">♿</span>
          <span>ЕББҚ лекция материалдарын ашу</span>
        </a>
      </div>
    `
  },
  'assessment': {
    title: '📊 Білім бақылау тапсырмалары',
    body: `
      <h3>Тест тапсырмалары</h3>
      <p>
        Оқушылардың білімін тексеруге арналған
        тест сұрақтары мен дескрипторлар жинағы.
      </p>
      <h3>Тапсырма түрлері</h3>
      <ul>
        <li>Таңдамалы жауапты тапсырмалар (тест)</li>
        <li>Ашық жауапты сұрақтар</li>
        <li>Мәтінмен жұмыс тапсырмалары</li>
        <li>Шығармашылық жазба тапсырмалары</li>
        <li>Жобалық тапсырмалар</li>
      </ul>
      <h3>Диагностикалық жұмыстар</h3>
      <p>
        Семестр басындағы кіріс бақылауы,
        аралық тексеру жұмыстары,
        семестр соңындағы қорытынды бақылау.
      </p>
      <h3>Критериалды бағалау</h3>
      <p>
        ҚМЖ-мен байланысқан бағалау материалдары.
        Формативті және суммативті бағалау жүйесі.
      </p>
      
      <div style="margin-top: 30px; text-align: center;">
        <a href="tasks.html" target="_blank" class="full-read-link" style="padding: 15px 30px; font-size: 1.1rem; display: inline-flex; align-items: center; gap: 10px; background: var(--clr-primary); color: #fff; text-decoration: none; border-radius: 30px; font-weight: 700; box-shadow: 0 4px 15px rgba(26, 79, 168, 0.4);">
          <span class="icon">🎯</span>
          <span>Интерактивті тапсырмаларға өту</span>
        </a>
      </div>
    `
  }
};

// Элемент, с которого была открыта модалка (для возврата фокуса)
let lastFocusedElement = null;

/**
 * Открывает модальное окно для заданного раздела.
 * @param {string} sectionKey - ключ раздела из MODAL_CONTENT
 */
function openModal(sectionKey) {
  const overlay = document.getElementById('modal-overlay');
  const title   = document.getElementById('modal-title');
  const body    = document.getElementById('modal-body');
  const content = MODAL_CONTENT[sectionKey];

  if (!overlay || !content) return;

  // Сохраняем элемент, с которого открыли модалку
  lastFocusedElement = document.activeElement;

  // Заполняем содержимое
  title.textContent  = content.title;
  body.innerHTML     = content.body;

  // Показываем модалку
  overlay.removeAttribute('hidden');

  // Блокируем прокрутку фона
  document.body.style.overflow = 'hidden';

  // Переносим фокус на кнопку закрытия
  const closeBtn = document.getElementById('modal-close');
  if (closeBtn) {
    // Небольшая задержка для завершения анимации
    setTimeout(() => closeBtn.focus(), 50);
  }

  // Объявляем для скринридеров
  announceToScreenReader(`${content.title} бөлімі ашылды`);
}

/**
 * Закрывает модальное окно.
 */
function closeModal() {
  const overlay = document.getElementById('modal-overlay');
  if (!overlay) return;

  overlay.setAttribute('hidden', '');
  document.body.style.overflow = '';

  // Возвращаем фокус на элемент, с которого открыли модалку
  if (lastFocusedElement) {
    lastFocusedElement.focus();
    lastFocusedElement = null;
  }
}

/**
 * Открывает мини-бет (модальное окно) для PDF документа
 */
function openPdfModal(pdfUrl) {
  const pdfModal = document.getElementById('pdf-modal');
  const pdfFrame = document.getElementById('pdf-frame');
  if (pdfModal && pdfFrame) {
    pdfFrame.src = encodeURI(pdfUrl);
    pdfModal.removeAttribute('hidden');
    announceToScreenReader('Құжат мини-бетте ашылды');
  } else {
    // В случае если окно не найдено, открываем как обычно
    window.open(encodeURI(pdfUrl), '_blank', 'width=800,height=600');
  }
}

/**
 * Закрывает мини-бет для PDF документа
 */
function closePdfModal() {
  const pdfModal = document.getElementById('pdf-modal');
  const pdfFrame = document.getElementById('pdf-frame');
  if (pdfModal && pdfFrame) {
    pdfModal.setAttribute('hidden', '');
    pdfFrame.src = '';
    announceToScreenReader('Құжат терезесі жабылды');
  }
}


/* ============================================================
   5. УПРАВЛЕНИЕ ФОКУСОМ ВНУТРИ МОДАЛЬНОГО ОКНА (Focus trap)
   ============================================================ */

/**
 * Удерживает фокус внутри модального окна при нажатии Tab.
 * Это важно для доступности при навигации с клавиатуры.
 */
function trapFocus(event) {
  const overlay = document.getElementById('modal-overlay');
  if (!overlay || overlay.hasAttribute('hidden')) return;

  // Все фокусируемые элементы внутри модалки
  const focusable = overlay.querySelectorAll(
    'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
  );
  const firstEl = focusable[0];
  const lastEl  = focusable[focusable.length - 1];

  if (event.key === 'Tab') {
    if (event.shiftKey) {
      // Shift+Tab — движение назад
      if (document.activeElement === firstEl) {
        event.preventDefault();
        lastEl.focus();
      }
    } else {
      // Tab — движение вперёд
      if (document.activeElement === lastEl) {
        event.preventDefault();
        firstEl.focus();
      }
    }
  }

  // Закрытие по Escape
  if (event.key === 'Escape') {
    closeModal();
  }
}

/* ============================================================
   6. ЖИВЫЕ РЕГИОНЫ ДЛЯ СКРИНРИДЕРОВ
   ============================================================ */

/**
 * Объявляет текст для вспомогательных технологий через aria-live.
 * @param {string} message
 */
function announceToScreenReader(message) {
  let announcer = document.getElementById('sr-announcer');

  // Создаём элемент-объявитель, если он ещё не существует
  if (!announcer) {
    announcer = document.createElement('div');
    announcer.id = 'sr-announcer';
    announcer.setAttribute('aria-live', 'polite');
    announcer.setAttribute('aria-atomic', 'true');
    // Визуально скрываем, но оставляем доступным для скринридеров
    announcer.style.cssText = `
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0,0,0,0);
      white-space: nowrap;
      border: 0;
    `;
    document.body.appendChild(announcer);
  }

  // Сбрасываем и обновляем текст (задержка нужна для срабатывания live region)
  announcer.textContent = '';
  setTimeout(() => { announcer.textContent = message; }, 50);
}

/* ============================================================
   7. ЗАКРЫТИЕ МОДАЛКИ КЛИКОМ НА ОВЕРЛЕЙ
   ============================================================ */

/**
 * Закрывает модальное окно при клике на тёмный фон (не на само окно).
 */
function handleOverlayClick(event) {
  const overlay = document.getElementById('modal-overlay');
  const pdfOverlay = document.getElementById('pdf-modal');
  // Если клик был именно на overlay (не на modal-box)
  if (event.target === overlay) {
    closeModal();
  } else if (event.target === pdfOverlay) {
    closePdfModal();
  }
}

/* ============================================================
   8. ВОССТАНОВЛЕНИЕ НАСТРОЕК ИЗ localStorage
   ============================================================ */

/**
 * Восстанавливает сохранённые настройки пользователя.
 */
function restoreSettings() {
  // Восстанавливаем размер шрифта
  const savedFontSize = localStorage.getItem('til-wiki-font-size');
  if (savedFontSize) {
    document.documentElement.style.fontSize = savedFontSize + 'px';
  }

  // Восстанавливаем режим контраста
  const savedContrast = localStorage.getItem('til-wiki-contrast');
  if (savedContrast === '1') {
    document.body.classList.add('high-contrast');
    const btn = document.getElementById('btn-contrast');
    if (btn) {
      btn.setAttribute('aria-pressed', 'true');
      btn.classList.add('active');
    }
  }
}

/* ============================================================
   9. ИНИЦИАЛИЗАЦИЯ — запускается после загрузки DOM
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  // Восстанавливаем настройки из предыдущего сеанса
  restoreSettings();

  // Привязываем обработчик клавиатурных событий для focus trap
  document.addEventListener('keydown', trapFocus);

  // Закрытие модалки кликом на оверлей
  const overlay = document.getElementById('modal-overlay');
  if (overlay) {
    overlay.addEventListener('click', handleOverlayClick);
  }
  const pdfOverlay = document.getElementById('pdf-modal');
  if (pdfOverlay) {
    pdfOverlay.addEventListener('click', handleOverlayClick);
  }
});

/* ============================================================
   10. КЕҢЕЙТІЛГЕН МӘТІНДІ АШУ/ЖАСЫРУ
   ============================================================ */
function toggleExtendedText() {
  const textContainer = document.getElementById('extended-text');
  const btn = document.getElementById('read-more-btn');
  if (!textContainer || !btn) return;

  const isExpanded = textContainer.classList.toggle('expanded');
  btn.classList.toggle('open', isExpanded);
  btn.setAttribute('aria-expanded', isExpanded);
  
  if (isExpanded) {
    btn.setAttribute('aria-label', 'Жасыру');
    announceToScreenReader('Мәтін толығымен ашылды');
  } else {
    btn.setAttribute('aria-label', 'Толық мәтінді ашу');
    announceToScreenReader('Мәтін жасырылды');
  }
}

/* ============================================================
   11. ИНТЕРАКТИВНОЕ СВЕЧЕНИЕ КУРСОРА (Cursor Glow)
   ============================================================ */
const cursorGlow = document.createElement('div');
cursorGlow.id = 'cursor-glow';
document.body.appendChild(cursorGlow);

/* ============================================================
   12. WOW-ЭФФЕКТЫ (Анимации, 3D, Частицы)
   ============================================================ */
document.addEventListener('DOMContentLoaded', () => {

  // 12.1. Печатающийся текст (Typewriter effect)
  const subtitle = document.getElementById('typewriter-subtitle');
  if (subtitle && !document.body.classList.contains('high-contrast')) {
    const fullText = "Қазақ тілін тиімді оқыту кешені";
    subtitle.innerHTML = '<span id="type-text-inner"></span><span class="blinking-cursor">|</span>';
    const innerText = document.getElementById('type-text-inner');
    let charIdx = 0;
    
    function typeWriter() {
      if (charIdx < fullText.length) {
        innerText.innerHTML += fullText.charAt(charIdx);
        charIdx++;
        setTimeout(typeWriter, 50); // скорость печати
      } else {
        document.querySelector('.blinking-cursor').style.display = 'none'; // Убираем курсор после конца
      }
    }
    setTimeout(typeWriter, 600);
  }

  // 12.2. Магнитная кнопка "Толығырақ..."
  const magnetBtn = document.querySelector('.read-more-btn');
  if(magnetBtn) {
    magnetBtn.addEventListener('mousemove', (e) => {
      if (document.body.classList.contains('high-contrast')) return;
      const rect = magnetBtn.getBoundingClientRect();
      const x = e.clientX - rect.left - rect.width / 2;
      const y = e.clientY - rect.top - rect.height / 2;
      magnetBtn.style.transform = `translate(${x * 0.4}px, ${y * 0.4}px) scale(1.15)`;
    });
    magnetBtn.addEventListener('mouseleave', () => {
      magnetBtn.style.transform = '';
    });
  }

  // 12.3. Dynamic 3D Tilt Effect для карточек-секций
  const cards = document.querySelectorAll('.card-btn');
  cards.forEach(card => {
    card.addEventListener('mousemove', (e) => {
      if (document.body.classList.contains('high-contrast')) return;
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      
      const xPct = (x / rect.width - 0.5) * 2;
      const yPct = (y / rect.height - 0.5) * 2;
      
      card.style.transform = `perspective(800px) rotateX(${-yPct * 10}deg) rotateY(${xPct * 10}deg) translateY(-8px) scale(1.03)`;
      card.style.boxShadow = `${-xPct * 15}px ${-yPct * 15 + 20}px 30px rgba(26, 79, 168, 0.3)`;
      card.style.transition = 'transform 0.1s ease-out, box-shadow 0.1s ease-out';
    });
    
    card.addEventListener('mouseleave', () => {
      card.style.transform = '';
      card.style.boxShadow = '';
      card.style.transition = '';
    });
  });

});

// Глобальный слушатель мыши (Glow + Sparkles)
let lastSparkleTime = 0;
document.addEventListener('mousemove', (e) => {
  // Cursor glow update
  requestAnimationFrame(() => {
    cursorGlow.style.left = e.clientX + 'px';
    cursorGlow.style.top = e.clientY + 'px';
  });

  // Magic Sparkles update
  if (document.body.classList.contains('high-contrast')) return;
  const now = Date.now();
  if (now - lastSparkleTime < 50) return; // limit rate
  if (Math.random() > 0.4) {
    lastSparkleTime = now;
    const sparkle = document.createElement('div');
    sparkle.className = 'magic-sparkle';
    sparkle.style.left = e.clientX + 'px';
    sparkle.style.top  = e.clientY + 'px';
    sparkle.style.setProperty('--rx', Math.random());
    document.body.appendChild(sparkle);
    
    setTimeout(() => sparkle.remove(), 800);
  }
});
