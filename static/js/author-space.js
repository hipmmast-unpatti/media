import { isStorageAvailable, showSnackbar } from './bookmarks.js';
import { copyText } from './share.js';

const SVG_NS = 'http://www.w3.org/2000/svg';
const AUTHOR_STORAGE_KEY = 'hm.author.v1';
const STARTER_STORAGE_KEY = 'hm.starter.v1';
const RING_CIRCUMFERENCE = 163.36;

const CATEGORY_TONES = {
  berita: ['bg-cat-berita', 'text-on-cat-berita'],
  kampus: ['bg-cat-kampus', 'text-on-cat-kampus'],
  budaya: ['bg-cat-budaya', 'text-on-cat-budaya'],
  beasiswa: ['bg-cat-beasiswa', 'text-on-cat-beasiswa'],
  opini: ['bg-cat-opini', 'text-on-cat-opini'],
};

const TEMPLATES = {
  berita: [
    ['## Pembuka', 'Ceritakan apa yang terjadi, siapa yang terlibat, kapan, dan di mana.'],
    ['## Jalannya kegiatan', 'Susun kronologi atau poin utama acara secara ringkas.'],
    ['## Dampak bagi mahasiswa', 'Jelaskan manfaat atau tindak lanjut kegiatan ini.'],
    ['## Penutup', 'Tutup dengan informasi penting atau agenda berikutnya.'],
  ],
  opini: [
    ['## Pembuka', 'Ceritakan intinya dalam 2 kalimat.'],
    ['## Latar belakang', 'Kenapa ini penting buat mahasiswa?'],
    ['## Pendapatku', 'Tulis 2 sampai 3 alasan.'],
    ['## Penutup', 'Apa yang kamu harapkan dari pembaca?'],
  ],
  cerita: [
    ['## Awal cerita', 'Gambarkan suasana atau pengalaman yang memulai kisah ini.'],
    ['## Momen berkesan', 'Ceritakan kejadian atau tantangan utama yang kamu alami.'],
    ['## Pelajaran', 'Bagikan hal paling berharga yang kamu pelajari.'],
    ['## Penutup', 'Tutup dengan pesan singkat untuk sesama mahasiswa.'],
  ],
};

function readJsonScript(id, fallback) {
  const el = document.getElementById(id);
  if (!el || !el.textContent) return fallback;
  try {
    return JSON.parse(el.textContent);
  } catch {
    return fallback;
  }
}

function getInitials(name) {
  const words = String(name || '')
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  let out = '';
  for (const w of words) {
    if (out.length < 2) {
      out += w.charAt(0).toUpperCase();
    }
  }
  return out || 'HM';
}

function createAuthorAvatar(author, sizeClass, px, textClass = 'text-label-lg') {
  if (author.foto) {
    const img = document.createElement('img');
    img.src = author.foto;
    img.alt = author.title;
    img.width = px;
    img.height = px;
    img.loading = 'lazy';
    img.decoding = 'async';
    img.className = `${sizeClass} rounded-full object-cover bg-lavender-surface shrink-0`;
    return img;
  }
  const avatar = document.createElement('div');
  avatar.className = `${sizeClass} rounded-full bg-gradient-to-br from-deep-indigo to-primary text-on-primary flex items-center justify-center shrink-0`;
  avatar.setAttribute('aria-hidden', 'true');
  const text = document.createElement('span');
  text.className = `font-headline font-bold ${textClass}`;
  text.textContent = getInitials(author.title);
  avatar.appendChild(text);
  return avatar;
}

function createIconSvg(pathData, className, viewBox = '0 -960 960 960') {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', viewBox);
  svg.setAttribute('fill', 'currentColor');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('class', className);

  const path = document.createElementNS(SVG_NS, 'path');
  path.setAttribute('d', pathData);
  svg.appendChild(path);
  return svg;
}

function createBrandLogoSvg(className) {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('class', className);

  const path = document.createElementNS(SVG_NS, 'path');
  path.setAttribute(
    'd',
    'M12 6.5C10.5 5.4 8.2 5 6 5C4.8 5 3.7 5.2 3 5.5V18.5C3.7 18.2 4.8 18 6 18C8.2 18 10.5 18.4 12 19.5M12 6.5C13.5 5.4 15.8 5 18 5C19.2 5 20.3 5.2 21 5.5V18.5C20.3 18.2 19.2 18 18 18C15.8 18 13.5 18.4 12 19.5M12 6.5V19.5'
  );
  path.setAttribute('stroke', 'currentColor');
  path.setAttribute('stroke-width', '2');
  path.setAttribute('stroke-linecap', 'round');
  path.setAttribute('stroke-linejoin', 'round');
  svg.appendChild(path);
  return svg;
}

function initTabs() {
  const links = document.querySelectorAll('[data-tab-link]');
  if (links.length === 0) return;

  const activeClasses = ['bg-primary', 'text-on-primary'];
  const inactiveClasses = ['text-on-surface-muted', 'hover:text-on-surface'];

  const setActive = (hash) => {
    const clean = (hash || '#mulai').replace(/^#/, '');
    const valid = clean === 'tulisanku' || clean === 'ide' ? clean : 'mulai';
    for (const link of links) {
      const key = link.getAttribute('data-tab-link');
      if (key === valid) {
        link.classList.remove(...inactiveClasses);
        link.classList.add(...activeClasses);
      } else {
        link.classList.remove(...activeClasses);
        link.classList.add(...inactiveClasses);
      }
    }
  };

  setActive(window.location.hash);
  window.addEventListener('hashchange', () => setActive(window.location.hash));
  for (const link of links) {
    link.addEventListener('click', () => {
      const key = link.getAttribute('data-tab-link');
      if (key) setActive(`#${key}`);
    });
  }
}

function readStarterSteps() {
  try {
    const raw = window.localStorage.getItem(STARTER_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed.filter((s) => typeof s === 'string') : [];
  } catch {
    return [];
  }
}

function writeStarterSteps(steps) {
  try {
    window.localStorage.setItem(STARTER_STORAGE_KEY, JSON.stringify(steps));
  } catch {
    // Storage unavailable; keep DOM-only state for this visit
  }
}

function initStarterChecklist() {
  const checkboxes = document.querySelectorAll('.starter-check[data-starter-step]');
  const arc = document.getElementById('progress-ring-arc');
  const label = document.getElementById('progress-ring-label');
  const title = document.getElementById('progress-title');
  if (checkboxes.length === 0) return;

  const canStore = isStorageAvailable();
  if (canStore) {
    const saved = readStarterSteps();
    for (const box of checkboxes) {
      const step = box.getAttribute('data-starter-step');
      if (step && saved.includes(step)) {
        box.checked = true;
      }
    }
  }

  const updateProgress = () => {
    let completed = 0;
    for (const box of checkboxes) {
      const row = box.closest('.min-h-\\[56px\\]');
      const titleSpan = row ? row.querySelector('.journey-title') : null;
      if (box.checked) {
        completed += 1;
        if (titleSpan) {
          titleSpan.classList.add('line-through', 'text-on-surface-muted');
          titleSpan.classList.remove('text-on-surface');
        }
      } else if (titleSpan) {
        titleSpan.classList.remove('line-through', 'text-on-surface-muted');
        titleSpan.classList.add('text-on-surface');
      }
    }

    const total = checkboxes.length;
    if (arc) {
      const offset = RING_CIRCUMFERENCE * (1 - completed / total);
      arc.setAttribute('stroke-dashoffset', offset.toFixed(2));
    }
    if (label) {
      label.textContent = `${completed}/${total}`;
    }
    if (title) {
      if (completed === 0) {
        title.textContent = 'Mulai dari langkah pertama';
      } else if (completed === total) {
        title.textContent = 'Semua langkah siap!';
      } else {
        title.textContent = `${completed} dari ${total} langkah selesai`;
      }
    }
  };

  updateProgress();

  for (const box of checkboxes) {
    box.addEventListener('change', () => {
      updateProgress();
      if (!canStore) return;
      const done = [];
      for (const item of checkboxes) {
        if (item.checked) {
          const step = item.getAttribute('data-starter-step');
          if (step) done.push(step);
        }
      }
      writeStarterSteps(done);
    });
  }
}

function initTemplates() {
  const tabsWrap = document.getElementById('template-tabs');
  const preview = document.getElementById('template-preview');
  const copyBtn = document.getElementById('copy-template-btn');
  const fallbackArea = document.getElementById('template-copy-fallback');
  if (!tabsWrap || !preview) return;

  tabsWrap.hidden = false;
  if (copyBtn) copyBtn.hidden = false;

  let activeKey = 'opini';
  const chips = tabsWrap.querySelectorAll('.template-chip[data-template-key]');
  const activeChipClasses = ['bg-primary', 'text-on-primary'];
  const inactiveChipClasses = ['bg-surface', 'border', 'border-outline', 'text-on-surface', 'hover:bg-lavender-surface'];

  const renderPreview = (key) => {
    const sections = TEMPLATES[key] || TEMPLATES.opini;
    activeKey = key in TEMPLATES ? key : 'opini';

    for (const chip of chips) {
      const chipKey = chip.getAttribute('data-template-key');
      const isSelected = chipKey === activeKey;
      chip.setAttribute('aria-selected', isSelected ? 'true' : 'false');
      if (isSelected) {
        chip.classList.remove(...inactiveChipClasses);
        chip.classList.add(...activeChipClasses);
      } else {
        chip.classList.remove(...activeChipClasses);
        chip.classList.add(...inactiveChipClasses);
      }
    }

    preview.replaceChildren();
    for (const [heading, hint] of sections) {
      const block = document.createElement('div');
      block.className = 'flex flex-col gap-gutter-xs';

      const h = document.createElement('span');
      h.className = 'font-label text-label-lg text-deep-indigo';
      h.textContent = heading;

      const p = document.createElement('p');
      p.className = 'font-body text-body-sm text-on-surface-muted';
      p.textContent = hint;

      block.appendChild(h);
      block.appendChild(p);
      preview.appendChild(block);
    }

    if (fallbackArea && !fallbackArea.hidden) {
      fallbackArea.value = buildTemplateMarkdown(activeKey);
    }
  };

  function buildTemplateMarkdown(key) {
    const sections = TEMPLATES[key] || TEMPLATES.opini;
    return sections.map(([heading, hint]) => `${heading}\n\n${hint}`).join('\n\n');
  }

  for (const chip of chips) {
    chip.addEventListener('click', () => {
      const key = chip.getAttribute('data-template-key') || 'opini';
      renderPreview(key);
    });
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const markdown = buildTemplateMarkdown(activeKey);
      const copied = await copyText(markdown);
      if (copied) {
        if (fallbackArea) fallbackArea.hidden = true;
        showSnackbar('Kerangka disalin');
      } else if (fallbackArea) {
        fallbackArea.value = markdown;
        fallbackArea.hidden = false;
        fallbackArea.focus();
        fallbackArea.select();
        showSnackbar('Salin teks kerangka dari kotak di bawah');
      }
    });
  }
}

function readStoredAuthorId() {
  try {
    const val = window.localStorage.getItem(AUTHOR_STORAGE_KEY);
    return typeof val === 'string' && val.length > 0 ? val : '';
  } catch {
    return '';
  }
}

function writeStoredAuthorId(authorId) {
  try {
    window.localStorage.setItem(AUTHOR_STORAGE_KEY, authorId);
    return true;
  } catch {
    return false;
  }
}

function createAchievementCard(badge) {
  const card = document.createElement('div');
  if (badge.unlocked) {
    card.className =
      'w-[140px] shrink-0 snap-start bg-surface border border-outline rounded-lg p-gutter-base flex flex-col items-center text-center gap-gutter-sm';

    const circle = document.createElement('div');
    circle.className = `w-12 h-12 rounded-full ${badge.bgClass} ${badge.textClass} flex items-center justify-center`;
    circle.appendChild(createIconSvg(badge.iconPath, 'icon-svg w-6 h-6'));

    const title = document.createElement('span');
    title.className = 'font-label text-label-lg text-on-surface text-balance';
    title.textContent = badge.title;

    card.appendChild(circle);
    card.appendChild(title);
    return card;
  }

  card.className =
    'w-[140px] shrink-0 snap-start bg-lavender-surface/60 border border-dashed border-outline rounded-lg p-gutter-base flex flex-col items-center text-center gap-gutter-sm';

  const circle = document.createElement('div');
  circle.className =
    'w-12 h-12 rounded-full bg-surface border border-outline text-on-surface-muted flex items-center justify-center';
  circle.appendChild(
    createIconSvg(
      'M240-80q-33 0-56.5-23.5T160-160v-400q0-33 23.5-56.5T240-640h40v-80q0-83 58.5-141.5T480-920q83 0 141.5 58.5T680-720v80h40q33 0 56.5 23.5T800-560v400q0 33-23.5 56.5T720-80H240Zm0-80h480v-400H240v400Zm240-120q33 0 56.5-23.5T560-360q0-33-23.5-56.5T480-440q-33 0-56.5 23.5T400-360q0 33 23.5 56.5T480-280ZM360-640h240v-80q0-50-35-85t-85-35q-50 0-85 35t-35 85v80ZM240-160v-400 400Z',
      'icon-svg w-[22px] h-[22px]'
    )
  );

  const info = document.createElement('div');
  info.className = 'w-full flex flex-col items-center gap-gutter-xs';

  const title = document.createElement('span');
  title.className = 'font-label text-label-lg text-on-surface-muted';
  title.textContent = badge.title;

  const track = document.createElement('div');
  track.className = 'w-full h-1.5 rounded-full bg-outline overflow-hidden';
  track.setAttribute('aria-hidden', 'true');

  const fill = document.createElement('div');
  fill.className = 'h-full rounded-full bg-primary/50';
  const pct = badge.target > 0 ? Math.min(100, Math.round((badge.current / badge.target) * 100)) : 0;
  fill.style.width = `${pct}%`;
  track.appendChild(fill);

  const status = document.createElement('span');
  status.className = 'font-body text-body-sm text-on-surface-muted tabular-nums';
  status.textContent = `${badge.current} dari ${badge.target}`;

  info.appendChild(title);
  info.appendChild(track);
  info.appendChild(status);

  card.appendChild(circle);
  card.appendChild(info);
  return card;
}

function createAuthorArticleCard(article, editorUrl) {
  const card = document.createElement('article');
  card.className =
    'w-full bg-surface border border-outline rounded-lg p-gutter-base flex flex-col gap-gutter-md';

  const top = document.createElement('div');
  top.className = 'flex items-start gap-gutter-md';

  const thumbWrap = document.createElement('a');
  thumbWrap.href = article.url;
  thumbWrap.className = 'w-[72px] h-[72px] rounded-md overflow-hidden shrink-0 bg-lavender-surface block';
  if (article.cover) {
    const img = document.createElement('img');
    img.src = article.cover;
    img.alt = article.cover_alt || article.title;
    img.width = 72;
    img.height = 72;
    img.loading = 'lazy';
    img.decoding = 'async';
    img.className = 'w-full h-full object-cover';
    thumbWrap.appendChild(img);
  } else {
    const fb = document.createElement('div');
    fb.className = 'cover-fallback w-full h-full flex items-center justify-center text-on-primary/30';
    fb.setAttribute('aria-hidden', 'true');
    fb.appendChild(createBrandLogoSvg('w-7 h-7'));
    thumbWrap.appendChild(fb);
  }

  const info = document.createElement('div');
  info.className = 'flex-1 min-w-0 flex flex-col gap-gutter-xs';

  const chipsRow = document.createElement('div');
  chipsRow.className = 'flex items-center justify-between gap-gutter-sm';

  const catChip = document.createElement('span');
  const tones = CATEGORY_TONES[article.kategori] || ['bg-indigo-tint', 'text-on-indigo-tint'];
  catChip.className = `inline-flex items-center px-gutter-sm py-0.5 rounded-full font-label text-label-md ${tones[0]} ${tones[1]}`;
  catChip.textContent = article.kategori_nama || article.kategori || '';

  const statusChip = document.createElement('span');
  statusChip.className =
    'inline-flex items-center px-gutter-sm py-0.5 rounded-full bg-cat-beasiswa text-on-cat-beasiswa font-label text-label-md';
  statusChip.textContent = 'Terbit';

  chipsRow.appendChild(catChip);
  chipsRow.appendChild(statusChip);

  const titleLink = document.createElement('a');
  titleLink.href = article.url;
  titleLink.className = 'group';

  const heading = document.createElement('h4');
  heading.className =
    'font-headline text-title-brand text-on-surface group-hover:text-primary transition-colors duration-state-change line-clamp-2';
  heading.textContent = article.title;
  titleLink.appendChild(heading);

  const meta = document.createElement('p');
  meta.className = 'font-body text-body-sm text-on-surface-muted tabular-nums';
  meta.textContent = `${article.date_label} · ${article.minutes} menit baca`;

  info.appendChild(chipsRow);
  info.appendChild(titleLink);
  info.appendChild(meta);

  top.appendChild(thumbWrap);
  top.appendChild(info);
  card.appendChild(top);

  const entryDeepLink = `${editorUrl}#/collections/artikel/entries/${encodeURIComponent(article.slug)}/index`;
  const actions = document.createElement('div');
  actions.className = 'grid grid-cols-2 gap-gutter-sm';

  const editLink = document.createElement('a');
  editLink.href = entryDeepLink;
  editLink.className =
    'h-11 px-gutter-md rounded-full bg-surface border border-outline text-on-surface font-label text-label-lg inline-flex items-center justify-center gap-gutter-xs hover:bg-lavender-surface transition-colors duration-state-change';
  editLink.appendChild(
    createIconSvg(
      'M200-200h57l391-391-57-57-391 391v57Zm-80 80v-170l528-527q12-11 26.5-17t30.5-6q16 0 31 6t26 18l55 56q12 11 17.5 26t5.5 30q0 16-5.5 30.5T817-647L290-120H120Zm640-584-56-56 56 56Zm-141 85-28-29 57 57-29-28Z',
      'icon-svg w-[18px] h-[18px]'
    )
  );
  const editText = document.createElement('span');
  editText.textContent = 'Ubah';
  editLink.appendChild(editText);

  const withdrawLink = document.createElement('a');
  withdrawLink.href = entryDeepLink;
  withdrawLink.className =
    'h-11 px-gutter-md rounded-full bg-surface border border-outline text-on-surface font-label text-label-lg inline-flex items-center justify-center gap-gutter-xs hover:bg-lavender-surface transition-colors duration-state-change';
  withdrawLink.appendChild(
    createIconSvg(
      'm644-428-58-58q9-47-27-88t-93-32l-58-58q17-8 34.5-12t37.5-4q75 0 127.5 52.5T660-500q0 20-4 37.5T644-428Zm128 126-58-56q38-29 67.5-63.5T832-500q-50-101-143.5-160.5T480-720q-29 0-57 4t-55 12l-62-62q41-17 84-25.5t90-8.5q151 0 269 83.5T920-500q-23 59-60.5 109.5T772-302Zm20 246L624-222q-35 11-70.5 16.5T480-200q-151 0-269-83.5T40-500q21-53 53-98.5t73-81.5L56-792l56-56 736 736-56 56ZM222-624q-29 26-53 57t-41 67q50 101 143.5 160.5T480-280q20 0 39-2.5t39-5.5l-36-38q-11 3-21 4.5t-21 1.5q-75 0-127.5-52.5T300-500q0-11 1.5-21t4.5-21l-84-82Zm319 93Zm-151 75Z',
      'icon-svg w-[18px] h-[18px]'
    )
  );
  const withdrawText = document.createElement('span');
  withdrawText.textContent = 'Tarik dari publik';
  withdrawLink.appendChild(withdrawText);

  actions.appendChild(editLink);
  actions.appendChild(withdrawLink);
  card.appendChild(actions);

  return card;
}

function initAuthorWorkspace() {
  const noJsFallback = document.getElementById('author-nojs-fallback');
  const pickerPrompt = document.getElementById('author-picker-prompt');
  const workspace = document.getElementById('author-workspace');
  const openBtn = document.getElementById('open-author-picker-btn');
  const changeBtn = document.getElementById('change-author-btn');
  const sheet = document.getElementById('author-picker-sheet');
  const closeBtn = document.getElementById('close-author-picker-btn');
  const pickerList = document.getElementById('author-picker-list');

  if (!pickerPrompt || !workspace) return;
  if (!isStorageAvailable()) return;

  const allAuthors = readJsonScript('author-list', []);
  const authors = allAuthors.filter(
    (a) => a && typeof a.author_id === 'string' && a.role === 'author'
  );
  const articles = readJsonScript('article-index', []);
  const spaceConfig = readJsonScript('space-config', { tulisUrl: '../tulis/' });
  const tulisUrl = typeof spaceConfig.tulisUrl === 'string' ? spaceConfig.tulisUrl : '../tulis/';
  const tulisBase = tulisUrl.endsWith('/') ? tulisUrl : `${tulisUrl}/`;

  if (noJsFallback) noJsFallback.hidden = true;

  const findAuthor = (aid) =>
    authors.find((a) => a && typeof a.author_id === 'string' && a.author_id === aid) || null;

  const authorEditorUrl = (author) => {
    if (!author || author.role !== 'author') return tulisUrl;
    return `${tulisBase}${encodeURIComponent(author.author_id)}/`;
  };

  const applyEditorLinks = (author) => {
    const editorUrl = authorEditorUrl(author);
    const newUrl = author && author.role === 'author' ? `${editorUrl}#/collections/artikel/new` : tulisUrl;
    for (const link of document.querySelectorAll('[data-editor-link]')) {
      link.href = editorUrl;
    }
    for (const link of document.querySelectorAll('[data-editor-new]')) {
      link.href = newUrl;
    }
    const emptyLink = document.querySelector('#author-articles-empty a');
    if (emptyLink) emptyLink.href = newUrl;
  };

  const renderWorkspace = () => {
    const storedId = readStoredAuthorId();
    const author = findAuthor(storedId);
    applyEditorLinks(author);
    if (!author) {
      pickerPrompt.hidden = false;
      workspace.hidden = true;
      return;
    }

    pickerPrompt.hidden = true;
    workspace.hidden = false;

    const avatarEl = document.getElementById('selected-author-avatar');
    const nameEl = document.getElementById('selected-author-name');
    const metaEl = document.getElementById('selected-author-meta');
    if (avatarEl) {
      avatarEl.replaceChildren(createAuthorAvatar(author, 'w-12 h-12', 48, 'text-title-brand'));
    }
    if (nameEl) nameEl.textContent = author.title;
    if (metaEl) {
      if (author.author_id === 'redaksi') {
        metaEl.textContent = author.bidang || 'Tim Redaksi';
      } else {
        const parts = [author.jabatan, author.bidang].filter(Boolean);
        if (author.angkatan) parts.push(`Angkatan ${author.angkatan}`);
        metaEl.textContent = parts.join(' · ');
      }
    }

    const mine = articles.filter((art) => art && art.author_id === author.author_id);
    const uniqueCategories = new Set();
    let hasPick = false;
    for (const art of mine) {
      if (art.kategori) uniqueCategories.add(art.kategori);
      if (art.highlighted === true) hasPick = true;
    }

    const badges = [
      {
        title: 'Tulisan pertama',
        unlocked: mine.length >= 1,
        current: mine.length,
        target: 1,
        bgClass: 'bg-primary',
        textClass: 'text-on-primary',
        iconPath:
          'M160-400v-80h280v80H160Zm0-160v-80h440v80H160Zm0-160v-80h440v80H160Zm360 560v-123l221-220q9-9 20-13t22-4q12 0 23 4.5t20 13.5l37 37q8 9 12.5 20t4.5 22q0 11-4 22.5T863-380L643-160H520Zm300-263-37-37 37 37ZM580-220h38l121-122-18-19-19-18-122 121v38Zm141-140-19-18 37 37-18-19Z',
      },
      {
        title: '5 tulisan',
        unlocked: mine.length >= 5,
        current: Math.min(mine.length, 5),
        target: 5,
        bgClass: 'bg-on-cat-kampus',
        textClass: 'text-on-primary',
        iconPath:
          'M160-160q-33 0-56.5-23.5T80-240v-560q0-33 23.5-56.5T160-880h200q33 0 56.5 23.5T440-800v560q0 33-23.5 56.5T360-160H160Zm360 0q-33 0-56.5-23.5T440-240v-560q0-33 23.5-56.5T520-880h200q33 0 56.5 23.5T800-800v560q0 33-23.5 56.5T720-160H520Z',
      },
      {
        title: 'Pilihan editor',
        unlocked: hasPick,
        current: hasPick ? 1 : 0,
        target: 1,
        bgClass: 'bg-warm-gold',
        textClass: 'text-on-surface',
        iconPath:
          'm233-120 65-281L80-590l288-25 112-265 112 265 288 25-218 189 65 281-247-149-247 149Z',
      },
      {
        title: '3 kategori',
        unlocked: uniqueCategories.size >= 3,
        current: Math.min(uniqueCategories.size, 3),
        target: 3,
        bgClass: 'bg-deep-indigo',
        textClass: 'text-on-primary',
        iconPath:
          'm260-520 220-360 220 360H260ZM700-80q-75 0-127.5-52.5T520-260q0-75 52.5-127.5T700-440q75 0 127.5 52.5T880-260q0 75-52.5 127.5T700-80Zm-580-20v-320h320v320H120Z',
      },
      {
        title: '10 tulisan',
        unlocked: mine.length >= 10,
        current: Math.min(mine.length, 10),
        target: 10,
        bgClass: 'bg-on-cat-budaya',
        textClass: 'text-on-primary',
        iconPath:
          'M300-80q-58 0-99-41t-41-99v-520q0-58 41-99t99-41h500v600q-25 0-42.5 17.5T740-220q0 25 17.5 42.5T800-160v80H300Z',
      },
    ];

    const achievementsEl = document.getElementById('author-achievements');
    if (achievementsEl) {
      achievementsEl.replaceChildren();
      for (const badge of badges) {
        achievementsEl.appendChild(createAchievementCard(badge));
      }
    }

    const countEl = document.getElementById('author-article-count');
    if (countEl) countEl.textContent = String(mine.length);

    const emptyEl = document.getElementById('author-articles-empty');
    const listEl = document.getElementById('author-articles-list');
    if (emptyEl && listEl) {
      listEl.replaceChildren();
      if (mine.length === 0) {
        emptyEl.hidden = false;
        listEl.hidden = true;
      } else {
        emptyEl.hidden = true;
        listEl.hidden = false;
        for (const art of mine) {
          listEl.appendChild(createAuthorArticleCard(art, authorEditorUrl(author)));
        }
      }
    }
  };

  const renderPickerList = () => {
    if (!pickerList) return;
    pickerList.replaceChildren();
    const currentId = readStoredAuthorId();

    for (const author of authors) {
      const isSelected = author.author_id === currentId;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.setAttribute('role', 'radio');
      btn.setAttribute('aria-checked', isSelected ? 'true' : 'false');
      btn.className = `w-full px-gutter-base py-gutter-md flex items-center justify-between gap-gutter-md text-left hover:bg-lavender-surface transition-colors duration-state-change ${
        isSelected ? 'bg-indigo-tint/60' : 'bg-surface'
      }`;

      const left = document.createElement('div');
      left.className = 'flex items-center gap-gutter-md min-w-0';

      const avatar = createAuthorAvatar(author, 'w-10 h-10', 40, 'text-label-md');

      const textCol = document.createElement('div');
      textCol.className = 'flex flex-col min-w-0';

      const nameSpan = document.createElement('span');
      nameSpan.className = 'font-label text-label-lg text-on-surface truncate';
      nameSpan.textContent = author.title;

      const metaSpan = document.createElement('span');
      metaSpan.className = 'font-body text-body-sm text-on-surface-muted truncate';
      if (author.author_id === 'redaksi') {
        metaSpan.textContent = author.bidang || 'Tim Redaksi';
      } else {
        const parts = [author.jabatan, author.bidang].filter(Boolean);
        if (author.angkatan) parts.push(`Angkatan ${author.angkatan}`);
        metaSpan.textContent = parts.join(' · ');
      }

      textCol.appendChild(nameSpan);
      textCol.appendChild(metaSpan);
      left.appendChild(avatar);
      left.appendChild(textCol);
      btn.appendChild(left);

      if (isSelected) {
        const badge = document.createElement('span');
        badge.className =
          'inline-flex items-center px-gutter-sm py-0.5 rounded-full bg-primary text-on-primary font-label text-label-md shrink-0';
        badge.textContent = 'Dipilih';
        btn.appendChild(badge);
      }

      btn.addEventListener('click', () => {
        writeStoredAuthorId(author.author_id);
        if (sheet) sheet.hidden = true;
        renderWorkspace();
      });

      pickerList.appendChild(btn);
    }
  };

  const openPicker = () => {
    if (!sheet) return;
    renderPickerList();
    sheet.hidden = false;
    if (closeBtn) closeBtn.focus();
  };

  const closePicker = () => {
    if (!sheet) return;
    sheet.hidden = true;
  };

  document.addEventListener('click', (event) => {
    const target = event.target instanceof Element ? event.target.closest('[data-editor-link], [data-editor-new]') : null;
    if (!target) return;
    if (findAuthor(readStoredAuthorId())) return;
    event.preventDefault();
    openPicker();
  });

  if (openBtn) openBtn.addEventListener('click', openPicker);
  if (changeBtn) changeBtn.addEventListener('click', openPicker);
  if (closeBtn) closeBtn.addEventListener('click', closePicker);
  if (sheet) {
    sheet.addEventListener('click', (event) => {
      if (event.target === sheet) {
        closePicker();
      }
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && !sheet.hidden) {
        closePicker();
      }
    });
  }

  renderWorkspace();
}

function initAuthorSpace() {
  initTabs();
  initStarterChecklist();
  initTemplates();
  initAuthorWorkspace();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initAuthorSpace);
} else {
  initAuthorSpace();
}
