import { isStorageAvailable } from './bookmarks.js';
import { createBottomSheet } from './share.js';

const SVG_NS = 'http://www.w3.org/2000/svg';
const AUTHOR_STORAGE_KEY = 'hm.author.v1';
const GUIDE_TIP_SEEN_KEY = 'hm.guide-tip-seen.v1';
const INITIAL_ARTICLE_LIMIT = 3;

const CATEGORY_TONES = {
  berita: ['bg-cat-berita', 'text-on-cat-berita'],
  kampus: ['bg-cat-kampus', 'text-on-cat-kampus'],
  budaya: ['bg-cat-budaya', 'text-on-cat-budaya'],
  beasiswa: ['bg-cat-beasiswa', 'text-on-cat-beasiswa'],
  opini: ['bg-cat-opini', 'text-on-cat-opini'],
};

const ARTICLE_STATUS_STYLES = {
  tayang: { label: 'Tayang', classes: 'bg-cat-beasiswa text-on-cat-beasiswa' },
  draf: { label: 'Draf', classes: 'bg-lavender-surface border border-outline text-on-surface' },
  ditinjau: { label: 'Menunggu tinjauan', classes: 'bg-indigo-tint text-on-indigo-tint' },
  revisi: { label: 'Perlu revisi', classes: 'bg-cat-budaya text-on-cat-budaya' },
  ditarik: { label: 'Ditarik', classes: 'bg-surface border border-outline text-on-surface-muted' },
};

const AVATAR_GRADIENTS = [
  'linear-gradient(135deg, #2A1570, #4535C7)',
  'linear-gradient(135deg, #0B4F47, #178577)',
  'linear-gradient(135deg, #7A2E0B, #9C3D12)',
  'linear-gradient(135deg, #1F5A1A, #296B23)',
  'linear-gradient(135deg, #7A1744, #B8326B)',
  'linear-gradient(135deg, #17123D, #2A1570)',
];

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

function createAuthorAvatar(author, sizeClass, px, textClass = 'text-label-lg', gradientIdx = 0) {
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
  avatar.className = `${sizeClass} rounded-full text-on-primary flex items-center justify-center shrink-0`;
  avatar.style.background = AVATAR_GRADIENTS[gradientIdx % AVATAR_GRADIENTS.length];
  avatar.setAttribute('aria-hidden', 'true');
  const text = document.createElement('span');
  text.className = `font-headline font-bold ${textClass}`;
  text.textContent = getInitials(author.title);
  avatar.appendChild(text);
  return avatar;
}

function formatAuthorMeta(author) {
  if (author.author_id === 'redaksi') {
    return author.bidang ? `${author.bidang} · Cab. Unpatti` : 'Tim Redaksi · Cab. Unpatti';
  }
  const parts = [];
  if (author.bidang) {
    parts.push(author.bidang);
  } else if (author.jabatan) {
    parts.push(author.jabatan);
  }
  if (author.angkatan) {
    parts.push(`Angkatan ${author.angkatan}`);
  }
  return parts.join(' · ');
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

function createStrokeIcon(type, className) {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '2');
  svg.setAttribute('stroke-linecap', 'round');
  svg.setAttribute('stroke-linejoin', 'round');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('class', className);

  if (type === 'edit') {
    const p = document.createElementNS(SVG_NS, 'path');
    p.setAttribute('d', 'M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z');
    svg.appendChild(p);
  } else if (type === 'visibility_off') {
    const p = document.createElementNS(SVG_NS, 'path');
    p.setAttribute(
      'd',
      'M3 3l18 18M10.6 10.6a2 2 0 0 0 2.8 2.8M9.9 5.1A10.7 10.7 0 0 1 12 5c6.5 0 10 7 10 7a17 17 0 0 1-3.4 4.4M6.6 6.6C4 8.4 2 12 2 12s3.5 7 10 7c1.6 0 3-.4 4.2-1'
    );
    svg.appendChild(p);
  }
  return svg;
}

function createRadioSvg(checked) {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '2');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute(
    'class',
    `radio-icon icon-svg w-[22px] h-[22px] shrink-0 ${checked ? 'text-primary' : 'text-outline'}`
  );

  const outer = document.createElementNS(SVG_NS, 'circle');
  outer.setAttribute('cx', '12');
  outer.setAttribute('cy', '12');
  outer.setAttribute('r', '9');
  svg.appendChild(outer);

  if (checked) {
    const inner = document.createElementNS(SVG_NS, 'circle');
    inner.setAttribute('cx', '12');
    inner.setAttribute('cy', '12');
    inner.setAttribute('r', '4.5');
    inner.setAttribute('fill', 'currentColor');
    svg.appendChild(inner);
  }
  return svg;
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

function readGuideTipSeen() {
  try {
    return window.localStorage.getItem(GUIDE_TIP_SEEN_KEY) === '1';
  } catch {
    return false;
  }
}

function markGuideTipSeen() {
  try {
    window.localStorage.setItem(GUIDE_TIP_SEEN_KEY, '1');
  } catch {
    // Storage unavailable; keep session only
  }
}

function createAuthorArticleCard(article, editorUrl) {
  const card = document.createElement('article');
  card.className =
    'w-full bg-surface border border-outline rounded-lg p-gutter-base flex flex-col gap-gutter-md';

  const top = document.createElement('div');
  top.className = 'flex items-start gap-gutter-md';

  const thumbWrap = document.createElement('a');
  thumbWrap.href = article.url;
  thumbWrap.className =
    'w-[72px] h-[72px] rounded-md overflow-hidden shrink-0 bg-lavender-surface block';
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
    fb.className =
      'cover-fallback w-full h-full flex items-center justify-center text-on-primary/30';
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

  const statusKey = typeof article.status === 'string' && article.status in ARTICLE_STATUS_STYLES
    ? article.status
    : 'tayang';
  const statusInfo = ARTICLE_STATUS_STYLES[statusKey];
  const statusChip = document.createElement('span');
  statusChip.className = `inline-flex items-center px-gutter-sm py-0.5 rounded-full font-label text-label-md ${statusInfo.classes}`;
  statusChip.textContent = statusInfo.label;

  chipsRow.appendChild(catChip);
  chipsRow.appendChild(statusChip);

  const titleLink = document.createElement('a');
  titleLink.href = article.url;
  titleLink.className = 'group';

  const heading = document.createElement('h3');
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
  editLink.appendChild(createStrokeIcon('edit', 'icon-svg w-[18px] h-[18px]'));
  const editText = document.createElement('span');
  editText.textContent = 'Ubah';
  editLink.appendChild(editText);

  const withdrawLink = document.createElement('a');
  withdrawLink.href = entryDeepLink;
  withdrawLink.className =
    'h-11 px-gutter-md rounded-full bg-surface border border-outline text-on-surface font-label text-label-lg inline-flex items-center justify-center gap-gutter-xs hover:bg-lavender-surface transition-colors duration-state-change';
  withdrawLink.appendChild(createStrokeIcon('visibility_off', 'icon-svg w-[18px] h-[18px]'));
  const withdrawText = document.createElement('span');
  withdrawText.textContent = 'Tarik dari publik';
  withdrawLink.appendChild(withdrawText);

  actions.appendChild(editLink);
  actions.appendChild(withdrawLink);
  card.appendChild(actions);

  return card;
}

function redirectLegacyHashIfNeeded(panduanUrl) {
  const h = window.location.hash.toLowerCase();
  if (h === '#mulai' || h === '#ide' || h === '#panduan') {
    window.location.replace(`${panduanUrl}${h}`);
    return true;
  }
  if (h === '#panduan-penulis') {
    window.location.replace(`${panduanUrl}#panduan`);
    return true;
  }
  return false;
}

function initAuthorSpace() {
  const spaceConfig = readJsonScript('space-config', {
    tulisUrl: '../tulis/',
    panduanUrl: '../panduan-penulis/',
  });
  const tulisUrl = typeof spaceConfig.tulisUrl === 'string' ? spaceConfig.tulisUrl : '../tulis/';
  const panduanUrl =
    typeof spaceConfig.panduanUrl === 'string' ? spaceConfig.panduanUrl : '../panduan-penulis/';
  const tulisBase = tulisUrl.endsWith('/') ? tulisUrl : `${tulisUrl}/`;

  if (redirectLegacyHashIfNeeded(panduanUrl)) {
    return;
  }

  const noJsFallback = document.getElementById('author-nojs-fallback');
  const identitySection = document.getElementById('author-identity-section');
  const pickerPrompt = document.getElementById('author-picker-prompt');
  const emptySection = document.getElementById('author-articles-empty');
  const articlesSection = document.getElementById('author-articles-section');
  const stickyWriteBar = document.getElementById('sticky-write-bar');
  const siteFooter = document.getElementById('site-footer');
  const guideTooltip = document.getElementById('guide-tooltip');
  const guideBulbLink = document.getElementById('guide-lightbulb-link');

  const openBtn = document.getElementById('open-author-picker-btn');
  const changeBtn = document.getElementById('change-author-btn');
  const showAllBtn = document.getElementById('show-all-articles-btn');

  const sheet = document.getElementById('author-picker-sheet');
  const sheetPanel = document.getElementById('author-picker-panel');
  const sheetHandle = document.getElementById('author-sheet-handle');
  const closeBtn = document.getElementById('close-author-picker-btn');
  const confirmBtn = document.getElementById('confirm-author-picker-btn');
  const pickerList = document.getElementById('author-picker-list');

  if (!pickerPrompt || !emptySection || !articlesSection) return;
  if (!isStorageAvailable()) return;

  const allAuthors = readJsonScript('author-list', []);
  const authors = allAuthors.filter(
    (a) => a && typeof a.author_id === 'string' && a.role === 'author'
  );
  const articles = readJsonScript('article-index', []);

  if (noJsFallback) noJsFallback.hidden = true;

  let showAllArticles = false;
  let pendingAuthorId = '';

  const findAuthor = (aid) =>
    authors.find((a) => a && typeof a.author_id === 'string' && a.author_id === aid) || null;

  const authorEditorUrl = (author) => {
    if (!author || author.role !== 'author') return tulisUrl;
    return `${tulisBase}${encodeURIComponent(author.author_id)}/`;
  };

  const applyEditorLinks = (author) => {
    const editorUrl = authorEditorUrl(author);
    const newUrl =
      author && author.role === 'author' ? `${editorUrl}#/collections/artikel/new` : tulisUrl;
    for (const link of document.querySelectorAll('[data-editor-link]')) {
      link.href = editorUrl;
    }
    for (const link of document.querySelectorAll('[data-editor-new]')) {
      link.href = newUrl;
    }
  };

  const setStickyBarVisible = (visible) => {
    if (stickyWriteBar) stickyWriteBar.hidden = !visible;
    if (siteFooter) {
      if (visible) {
        siteFooter.classList.remove('py-gutter-xl');
        siteFooter.classList.add('pt-gutter-xl', 'pb-28');
      } else {
        siteFooter.classList.remove('pt-gutter-xl', 'pb-28');
        siteFooter.classList.add('py-gutter-xl');
      }
    }
  };

  const updateGuideTooltip = (isEmptyAuthor) => {
    if (!guideTooltip) return;
    guideTooltip.hidden = !(isEmptyAuthor && !readGuideTipSeen());
  };

  if (guideBulbLink) {
    guideBulbLink.addEventListener('click', () => {
      markGuideTipSeen();
      if (guideTooltip) guideTooltip.hidden = true;
    });
  }
  for (const link of document.querySelectorAll('[data-guide-link]')) {
    link.addEventListener('click', () => {
      markGuideTipSeen();
      if (guideTooltip) guideTooltip.hidden = true;
    });
  }

  const renderWorkspace = () => {
    const storedId = readStoredAuthorId();
    const author = findAuthor(storedId);
    applyEditorLinks(author);

    if (!author) {
      if (identitySection) identitySection.hidden = true;
      pickerPrompt.hidden = false;
      emptySection.hidden = true;
      articlesSection.hidden = true;
      setStickyBarVisible(false);
      updateGuideTooltip(false);
      return;
    }

    pickerPrompt.hidden = true;
    if (identitySection) identitySection.hidden = false;
    setStickyBarVisible(true);

    const avatarEl = document.getElementById('selected-author-avatar');
    const nameEl = document.getElementById('selected-author-name');
    const metaEl = document.getElementById('selected-author-meta');
    if (avatarEl) {
      avatarEl.replaceChildren(createAuthorAvatar(author, 'w-12 h-12', 48, 'text-title-brand', 0));
    }
    if (nameEl) nameEl.textContent = author.title;
    if (metaEl) metaEl.textContent = formatAuthorMeta(author);

    const mine = articles.filter((art) => art && art.author_id === author.author_id);
    const countEl = document.getElementById('author-article-count');
    if (countEl) countEl.textContent = String(mine.length);

    if (mine.length === 0) {
      emptySection.hidden = false;
      articlesSection.hidden = true;
      updateGuideTooltip(true);
      return;
    }

    emptySection.hidden = true;
    articlesSection.hidden = false;
    updateGuideTooltip(false);

    const listEl = document.getElementById('author-articles-list');
    if (listEl) {
      listEl.replaceChildren();
      const visibleItems = showAllArticles ? mine : mine.slice(0, INITIAL_ARTICLE_LIMIT);
      for (const art of visibleItems) {
        listEl.appendChild(createAuthorArticleCard(art, authorEditorUrl(author)));
      }
    }

    if (showAllBtn) {
      showAllBtn.hidden = showAllArticles || mine.length <= INITIAL_ARTICLE_LIMIT;
    }
  };

  if (showAllBtn) {
    showAllBtn.addEventListener('click', () => {
      showAllArticles = true;
      renderWorkspace();
    });
  }

  const updateRadioRowSelection = (selectedId) => {
    pendingAuthorId = selectedId;
    if (!pickerList) return;
    const rows = pickerList.querySelectorAll('[role="radio"]');
    for (const row of rows) {
      const aid = row.getAttribute('data-author-id') || '';
      const isSelected = aid === pendingAuthorId;
      row.setAttribute('aria-checked', isSelected ? 'true' : 'false');
      row.setAttribute('tabindex', isSelected ? '0' : '-1');
      if (isSelected) {
        row.classList.remove('bg-surface', 'hover:bg-lavender-surface');
        row.classList.add('bg-indigo-tint');
      } else {
        row.classList.remove('bg-indigo-tint');
        row.classList.add('bg-surface', 'hover:bg-lavender-surface');
      }
      const oldIcon = row.querySelector('.radio-icon');
      if (oldIcon) {
        oldIcon.replaceWith(createRadioSvg(isSelected));
      }
    }
    if (confirmBtn) {
      confirmBtn.disabled = !pendingAuthorId;
    }
  };

  const renderPickerList = () => {
    if (!pickerList) return;
    pickerList.replaceChildren();
    const storedId = readStoredAuthorId();
    const initialId =
      findAuthor(storedId)?.author_id || (authors.length > 0 ? authors[0].author_id : '');
    pendingAuthorId = initialId;

    authors.forEach((author, index) => {
      const isSelected = author.author_id === pendingAuthorId;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.setAttribute('role', 'radio');
      btn.setAttribute('aria-checked', isSelected ? 'true' : 'false');
      btn.setAttribute('tabindex', isSelected ? '0' : '-1');
      btn.setAttribute('data-author-id', author.author_id);
      btn.className = `author-radio-row min-h-[64px] w-full px-gutter-base py-gutter-sm flex items-center justify-between gap-gutter-md text-left transition-colors duration-state-change ${
        isSelected ? 'bg-indigo-tint' : 'bg-surface hover:bg-lavender-surface'
      }`;

      const left = document.createElement('div');
      left.className = 'flex items-center gap-gutter-md min-w-0';

      const avatar = createAuthorAvatar(author, 'w-10 h-10', 40, 'text-label-lg', index);

      const textCol = document.createElement('div');
      textCol.className = 'flex flex-col min-w-0';

      const nameSpan = document.createElement('span');
      nameSpan.className = 'font-label text-label-lg text-on-surface truncate';
      nameSpan.textContent = author.title;

      const metaSpan = document.createElement('span');
      metaSpan.className = 'font-body text-body-sm text-on-surface-muted truncate';
      metaSpan.textContent = formatAuthorMeta(author);

      textCol.appendChild(nameSpan);
      textCol.appendChild(metaSpan);
      left.appendChild(avatar);
      left.appendChild(textCol);

      btn.appendChild(left);
      btn.appendChild(createRadioSvg(isSelected));

      btn.addEventListener('click', () => {
        updateRadioRowSelection(author.author_id);
      });

      btn.addEventListener('keydown', (event) => {
        if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
        event.preventDefault();
        const nextIdx =
          event.key === 'ArrowDown'
            ? (index + 1) % authors.length
            : (index - 1 + authors.length) % authors.length;
        const nextAuthor = authors[nextIdx];
        if (!nextAuthor) return;
        updateRadioRowSelection(nextAuthor.author_id);
        const nextRow = pickerList.querySelector(`[data-author-id="${nextAuthor.author_id}"]`);
        if (nextRow instanceof HTMLElement) nextRow.focus();
      });

      pickerList.appendChild(btn);
    });

    if (confirmBtn) {
      confirmBtn.disabled = !pendingAuthorId;
    }
  };

  const sheetController = createBottomSheet({
    sheet,
    panel: sheetPanel,
    handle: sheetHandle,
    closeBtn,
    source: 'author-picker',
    getInitialFocus: () => {
      const checkedRow = pickerList ? pickerList.querySelector('[aria-checked="true"]') : null;
      return checkedRow instanceof HTMLElement ? checkedRow : closeBtn;
    },
    onBeforeOpen: () => {
      renderPickerList();
    },
  });

  document.addEventListener('click', (event) => {
    const target =
      event.target instanceof Element
        ? event.target.closest('[data-editor-link], [data-editor-new]')
        : null;
    if (!target) return;
    if (findAuthor(readStoredAuthorId())) return;
    event.preventDefault();
    sheetController.open({ trigger: target });
  });

  if (openBtn) openBtn.addEventListener('click', () => sheetController.open({ trigger: openBtn }));
  if (changeBtn) changeBtn.addEventListener('click', () => sheetController.open({ trigger: changeBtn }));

  if (confirmBtn) {
    confirmBtn.addEventListener('click', () => {
      if (!pendingAuthorId || !findAuthor(pendingAuthorId)) return;
      const previousId = readStoredAuthorId();
      writeStoredAuthorId(pendingAuthorId);
      if (previousId !== pendingAuthorId) {
        showAllArticles = false;
      }
      sheetController.close({ restoreFocus: false });
      renderWorkspace();
      if (changeBtn instanceof HTMLElement && !changeBtn.hidden) {
        changeBtn.focus();
      }
    });
  }

  renderWorkspace();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initAuthorSpace);
} else {
  initAuthorSpace();
}
