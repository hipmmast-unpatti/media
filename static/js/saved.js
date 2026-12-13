import {
  isStorageAvailable,
  readBookmarks,
  syncBookmarkButtons,
  writeBookmarks,
} from './bookmarks.js';

const SVG_NS = 'http://www.w3.org/2000/svg';

const CATEGORY_TONES = {
  berita: ['bg-cat-berita', 'text-on-cat-berita'],
  kampus: ['bg-cat-kampus', 'text-on-cat-kampus'],
  budaya: ['bg-cat-budaya', 'text-on-cat-budaya'],
  beasiswa: ['bg-cat-beasiswa', 'text-on-cat-beasiswa'],
  opini: ['bg-cat-opini', 'text-on-cat-opini'],
};

function loadArticleIndex() {
  const el = document.getElementById('article-index');
  if (!el || !el.textContent) return [];
  try {
    const parsed = JSON.parse(el.textContent);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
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

function createBookmarkSvg() {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 -960 960 960');
  svg.setAttribute('fill', 'currentColor');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('class', 'icon-svg w-5 h-5');

  const outlinePath = document.createElementNS(SVG_NS, 'path');
  outlinePath.setAttribute('class', 'icon-bookmark-outline');
  outlinePath.setAttribute(
    'd',
    'M200-120v-640q0-33 23.5-56.5T280-840h400q33 0 56.5 23.5T760-760v640L480-240 200-120Zm80-122 200-86 200 86v-518H280v518Zm0-518h400-400Z'
  );

  const filledPath = document.createElementNS(SVG_NS, 'path');
  filledPath.setAttribute('class', 'icon-bookmark-filled');
  filledPath.setAttribute(
    'd',
    'M200-120v-640q0-33 23.5-56.5T280-840h400q33 0 56.5 23.5T760-760v640L480-240 200-120Z'
  );

  svg.appendChild(outlinePath);
  svg.appendChild(filledPath);
  return svg;
}

function createCategoryChip(article) {
  const span = document.createElement('span');
  const tones = CATEGORY_TONES[article.kategori] || ['bg-indigo-tint', 'text-on-indigo-tint'];
  span.className = `inline-flex items-center rounded-full font-label whitespace-nowrap shrink-0 px-gutter-md py-gutter-xs text-label-md ${tones[0]} ${tones[1]}`;
  span.textContent = article.kategori_nama || article.kategori || '';
  return span;
}

function createBookmarkToggleButton(article) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className =
    'bookmark-toggle inline-flex items-center justify-center w-11 h-11 rounded-full bg-indigo-tint border border-indigo-tint text-primary hover:opacity-90 transition-colors duration-state-change ease-state-change shrink-0';
  btn.setAttribute('data-requires-storage', '');
  btn.setAttribute('data-bookmark-slug', article.slug);
  btn.setAttribute('data-bookmark-title', article.title);
  btn.setAttribute('data-card-bookmark', 'true');
  btn.setAttribute('aria-pressed', 'true');
  btn.setAttribute('aria-label', `Hapus dari tersimpan: ${article.title}`);
  btn.appendChild(createBookmarkSvg());
  return btn;
}

function createThumbnail(article, sizeClasses) {
  const link = document.createElement('a');
  link.href = article.url;
  link.className = `${sizeClasses} rounded-md overflow-hidden bg-lavender-surface shrink-0 block`;

  if (article.cover) {
    const img = document.createElement('img');
    img.src = article.cover;
    img.alt = article.cover_alt || article.title;
    img.width = 96;
    img.height = 96;
    img.loading = 'lazy';
    img.decoding = 'async';
    img.className = 'w-full h-full object-cover';
    link.appendChild(img);
  } else {
    const fallback = document.createElement('div');
    fallback.className = 'cover-fallback w-full h-full flex items-center justify-center text-on-primary/30';
    fallback.setAttribute('aria-hidden', 'true');
    fallback.appendChild(createBrandLogoSvg('w-8 h-8'));
    link.appendChild(fallback);
  }

  return link;
}

function createSavedPageRow(article) {
  const row = document.createElement('article');
  row.className =
    'p-gutter-base flex items-start gap-gutter-md hover:bg-lavender-surface/40 transition-colors duration-state-change';

  row.appendChild(createThumbnail(article, 'w-24 h-24'));

  const body = document.createElement('div');
  body.className = 'flex-1 min-w-0 flex flex-col justify-between min-h-[96px] gap-gutter-xs';

  const topLink = document.createElement('a');
  topLink.href = article.url;
  topLink.className = 'flex flex-col items-start gap-gutter-xs rounded-md group';
  topLink.appendChild(createCategoryChip(article));

  const title = document.createElement('h2');
  title.className =
    'font-headline text-title-brand text-on-surface group-hover:text-primary transition-colors duration-state-change line-clamp-2 text-balance';
  title.textContent = article.title;
  topLink.appendChild(title);

  body.appendChild(topLink);

  const metaRow = document.createElement('div');
  metaRow.className = 'flex items-center justify-between gap-gutter-xs';

  const meta = document.createElement('span');
  meta.className = 'font-body text-body-sm text-on-surface-muted tabular-nums';
  meta.textContent = `${article.date_label} · ${article.minutes} menit baca`;
  metaRow.appendChild(meta);
  metaRow.appendChild(createBookmarkToggleButton(article));

  body.appendChild(metaRow);
  row.appendChild(body);
  return row;
}

function createHomeSavedCard(article) {
  const card = document.createElement('article');
  card.className =
    'w-[272px] shrink-0 snap-start bg-surface border border-outline rounded-lg p-gutter-md flex items-start gap-gutter-sm';

  card.appendChild(createThumbnail(article, 'w-16 h-16'));

  const content = document.createElement('div');
  content.className = 'flex-1 min-w-0 flex flex-col gap-gutter-xs';

  const link = document.createElement('a');
  link.href = article.url;
  link.className = 'flex flex-col items-start gap-gutter-xs group';
  link.appendChild(createCategoryChip(article));

  const title = document.createElement('h3');
  title.className =
    'font-headline text-label-lg text-on-surface group-hover:text-primary transition-colors duration-state-change line-clamp-2 text-balance';
  title.textContent = article.title;
  link.appendChild(title);
  content.appendChild(link);

  const footer = document.createElement('div');
  footer.className = 'flex items-center justify-between gap-gutter-xs';

  const meta = document.createElement('span');
  meta.className = 'font-body text-body-sm text-on-surface-muted tabular-nums truncate';
  meta.textContent = article.date_label;
  footer.appendChild(meta);
  footer.appendChild(createBookmarkToggleButton(article));

  content.appendChild(footer);
  card.appendChild(content);
  return card;
}

function resolveSavedArticles(index) {
  if (!isStorageAvailable()) return [];
  const rawSlugs = readBookmarks();
  if (rawSlugs.length === 0) return [];

  const bySlug = new Map();
  for (const item of index) {
    if (item && typeof item.slug === 'string') {
      bySlug.set(item.slug, item);
    }
  }

  const validArticles = [];
  const validSlugs = [];
  for (const slug of rawSlugs) {
    const match = bySlug.get(slug);
    if (match) {
      validArticles.push(match);
      validSlugs.push(slug);
    }
  }

  if (validSlugs.length !== rawSlugs.length) {
    writeBookmarks(validSlugs);
    syncBookmarkButtons(validSlugs);
  }

  return validArticles;
}

function renderSavedViews() {
  const index = loadArticleIndex();
  const savedArticles = resolveSavedArticles(index);

  const savedPageList = document.getElementById('saved-articles-list');
  const savedEmptyState = document.getElementById('saved-empty-state');
  if (savedPageList && savedEmptyState) {
    savedPageList.replaceChildren();
    if (savedArticles.length === 0) {
      savedPageList.hidden = true;
      savedEmptyState.hidden = false;
    } else {
      for (const article of savedArticles) {
        savedPageList.appendChild(createSavedPageRow(article));
      }
      savedPageList.hidden = false;
      savedEmptyState.hidden = true;
    }
  }

  const homeSection = document.getElementById('home-saved-section');
  const homeList = document.getElementById('home-saved-list');
  if (homeSection && homeList) {
    homeList.replaceChildren();
    if (savedArticles.length === 0) {
      homeSection.hidden = true;
    } else {
      for (const article of savedArticles.slice(0, 6)) {
        homeList.appendChild(createHomeSavedCard(article));
      }
      homeSection.hidden = false;
    }
  }
}

function initSorotanDots() {
  const carousel = document.getElementById('sorotan-carousel');
  const dots = document.querySelectorAll('#sorotan-dots > span');
  if (!carousel || dots.length === 0) return;

  carousel.addEventListener(
    'scroll',
    () => {
      const idx = Math.min(
        dots.length - 1,
        Math.max(0, Math.round(carousel.scrollLeft / 332))
      );
      dots.forEach((dot, i) => {
        if (i === idx) {
          dot.className = 'h-2 rounded-full transition-all duration-state-change w-6 bg-primary';
        } else {
          dot.className = 'h-2 rounded-full transition-all duration-state-change w-2 bg-outline';
        }
      });
    },
    { passive: true }
  );
}

function initSaved() {
  initSorotanDots();
  renderSavedViews();
  window.addEventListener('hm:bookmarks-changed', renderSavedViews);
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initSaved);
} else {
  initSaved();
}
