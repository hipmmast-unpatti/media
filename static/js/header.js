import {
  isStorageAvailable,
  readBookmarks,
  showSnackbar,
  syncBookmarkButtons,
  writeBookmarks,
} from './bookmarks.js';

const SVG_NS = 'http://www.w3.org/2000/svg';
const MODE_STORAGE_KEY = 'hm.mode.v1';

function readStoredMode() {
  try {
    const val = window.localStorage.getItem(MODE_STORAGE_KEY);
    return val === 'organisasi' || val === 'umum' ? val : '';
  } catch {
    return '';
  }
}

function writeStoredMode(mode) {
  try {
    window.localStorage.setItem(MODE_STORAGE_KEY, mode);
    return true;
  } catch {
    return false;
  }
}

function applyModeAttributes(btn, mode) {
  const normalized = mode === 'organisasi' ? 'organisasi' : 'umum';
  btn.setAttribute('data-mode', normalized);
  btn.setAttribute(
    'aria-label',
    normalized === 'organisasi'
      ? 'Media, mode organisasi. Beralih ke mode umum'
      : 'Media, mode umum. Beralih ke mode organisasi'
  );
  document.documentElement.setAttribute('data-mode', normalized);
}

function initModeToggle() {
  const btn = document.getElementById('mode-toggle-btn');
  if (!btn) return;

  const routeMode = btn.getAttribute('data-mode') === 'organisasi' ? 'organisasi' : 'umum';
  applyModeAttributes(btn, routeMode);
  if (isStorageAvailable()) {
    // Keep stored mode aligned with the active route while retaining fallback read helper.
    if (readStoredMode() !== routeMode) {
      writeStoredMode(routeMode);
    }
  }

  btn.addEventListener('click', () => {
    const current = btn.getAttribute('data-mode') === 'organisasi' ? 'organisasi' : 'umum';
    const next = current === 'organisasi' ? 'umum' : 'organisasi';
    applyModeAttributes(btn, next);
    writeStoredMode(next);
    window.dispatchEvent(new CustomEvent('hm:close-overlays', { detail: { source: 'mode-toggle' } }));
  });
}

function loadArticleIndex() {
  const el = document.getElementById('article-index');
  if (!el || !el.textContent) return null;
  try {
    const parsed = JSON.parse(el.textContent);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function createFilledBookmarkSvg() {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'currentColor');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('class', 'icon-svg w-5 h-5');

  const path = document.createElementNS(SVG_NS, 'path');
  path.setAttribute('d', 'M6 2a2 2 0 0 0-2 2v18l8-4 8 4V4a2 2 0 0 0-2-2H6z');
  svg.appendChild(path);
  return svg;
}

function createSavedPanelItem(article) {
  const li = document.createElement('li');
  li.className = 'px-gutter-base py-gutter-md flex items-center justify-between gap-gutter-sm';

  const link = document.createElement('a');
  link.href = article.url;
  link.className = 'flex-1 min-w-0 flex flex-col gap-gutter-xs group rounded-sm';

  const title = document.createElement('span');
  title.className =
    'font-label text-label-lg text-on-surface line-clamp-2 group-hover:text-primary transition-colors duration-state-change';
  title.textContent = article.title;

  const date = document.createElement('span');
  date.className = 'font-body text-body-sm text-on-surface-muted tabular-nums';
  date.textContent = article.date_label;

  link.appendChild(title);
  link.appendChild(date);

  const removeBtn = document.createElement('button');
  removeBtn.type = 'button';
  removeBtn.setAttribute('data-panel-remove', article.slug);
  removeBtn.setAttribute('aria-pressed', 'true');
  removeBtn.setAttribute('aria-label', `Hapus dari tersimpan: ${article.title}`);
  removeBtn.className =
    'inline-flex items-center justify-center w-11 h-11 rounded-full bg-indigo-tint border border-indigo-tint text-primary hover:opacity-90 transition-colors duration-state-change shrink-0';
  removeBtn.appendChild(createFilledBookmarkSvg());

  li.appendChild(link);
  li.appendChild(removeBtn);
  return li;
}

function initSavedPanel() {
  const fallback = document.getElementById('saved-panel-fallback');
  const trigger = document.getElementById('saved-panel-trigger');
  const overlay = document.getElementById('saved-panel-overlay');
  const panel = document.getElementById('saved-articles-panel');
  const closeBtn = document.getElementById('close-saved-panel');
  const listEl = document.getElementById('saved-panel-list');
  const emptyEl = document.getElementById('saved-panel-empty');

  if (!trigger || !overlay || !panel || !listEl || !emptyEl) return;

  if (fallback) fallback.hidden = true;
  trigger.hidden = false;
  trigger.setAttribute('aria-expanded', 'false');

  const isOpen = () => !overlay.hidden;

  const setTriggerActive = (active) => {
    trigger.setAttribute('aria-expanded', active ? 'true' : 'false');
    if (active) {
      trigger.classList.remove('bg-surface', 'border-outline', 'text-on-surface');
      trigger.classList.add('bg-indigo-tint', 'border-indigo-tint', 'text-primary');
    } else {
      trigger.classList.remove('bg-indigo-tint', 'border-indigo-tint', 'text-primary');
      trigger.classList.add('bg-surface', 'border-outline', 'text-on-surface');
    }
  };

  const renderList = () => {
    const slugs = isStorageAvailable() ? readBookmarks() : [];
    const index = loadArticleIndex();
    const articles = [];

    if (slugs.length > 0 && Array.isArray(index)) {
      const bySlug = new Map();
      for (const item of index) {
        if (item && typeof item.slug === 'string') {
          bySlug.set(item.slug, item);
        }
      }
      for (const slug of slugs) {
        const match = bySlug.get(slug);
        if (match) articles.push(match);
      }
    }

    listEl.replaceChildren();
    if (articles.length === 0) {
      listEl.hidden = true;
      emptyEl.hidden = false;
    } else {
      for (const article of articles.slice(0, 6)) {
        listEl.appendChild(createSavedPanelItem(article));
      }
      listEl.hidden = false;
      emptyEl.hidden = true;
    }
  };

  const openPanel = () => {
    window.dispatchEvent(new CustomEvent('hm:close-overlays', { detail: { source: 'saved-panel' } }));
    renderList();
    overlay.hidden = false;
    setTriggerActive(true);
    window.requestAnimationFrame(() => {
      if (!overlay.hidden) {
        overlay.classList.add('is-open');
      }
    });
  };

  const closePanel = ({ restoreFocus = false } = {}) => {
    if (overlay.hidden) return;
    overlay.classList.remove('is-open');
    overlay.hidden = true;
    setTriggerActive(false);
    if (restoreFocus) {
      trigger.focus();
    }
  };

  trigger.addEventListener('click', () => {
    if (isOpen()) {
      closePanel();
    } else {
      openPanel();
    }
  });

  if (closeBtn) {
    closeBtn.addEventListener('click', () => closePanel({ restoreFocus: true }));
  }

  listEl.addEventListener('click', (event) => {
    const target = event.target instanceof Element ? event.target : null;
    if (!target) return;

    const removeBtn = target.closest('[data-panel-remove]');
    if (removeBtn) {
      const slug = removeBtn.getAttribute('data-panel-remove');
      if (!slug || !isStorageAvailable()) return;
      const next = readBookmarks().filter((item) => item !== slug);
      if (!writeBookmarks(next)) return;
      syncBookmarkButtons(next);
      renderList();
      showSnackbar('Dihapus dari tersimpan');
      window.dispatchEvent(new CustomEvent('hm:bookmarks-changed', { detail: { slugs: next } }));
      return;
    }

    if (target.closest('a[href]')) {
      closePanel();
    }
  });

  const allLink = document.getElementById('saved-panel-all-link');
  if (allLink) {
    allLink.addEventListener('click', () => closePanel());
  }

  document.addEventListener('click', (event) => {
    if (!isOpen()) return;
    const target = event.target instanceof Element ? event.target : null;
    if (!target) return;
    if (panel.contains(target) || trigger.contains(target)) return;
    closePanel();
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && isOpen()) {
      event.preventDefault();
      closePanel({ restoreFocus: true });
    }
  });

  window.addEventListener('hm:bookmarks-changed', () => {
    if (isOpen()) renderList();
  });
  window.addEventListener('hm:close-overlays', (event) => {
    const source = event && event.detail ? event.detail.source : '';
    if (source !== 'saved-panel') closePanel();
  });
  window.addEventListener('pagehide', () => closePanel());
  window.addEventListener('pageshow', () => closePanel());
  window.addEventListener('hashchange', () => closePanel());
  window.addEventListener('popstate', () => closePanel());
}

function initStickyCategoryNav() {
  const navSection = document.getElementById('category-nav-section');
  const header = document.getElementById('site-header');
  if (!navSection) return;

  let ticking = false;
  const update = () => {
    ticking = false;
    const headerBottom = header ? header.getBoundingClientRect().bottom : 64;
    const navTop = navSection.getBoundingClientRect().top;
    const stuck = window.scrollY > 0 && navTop <= headerBottom + 1;
    navSection.classList.toggle('is-stuck', stuck);
  };

  const requestUpdate = () => {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(update);
  };

  update();
  window.addEventListener('scroll', requestUpdate, { passive: true });
  window.addEventListener('resize', requestUpdate, { passive: true });
}

function initHeader() {
  initModeToggle();
  initSavedPanel();
  initStickyCategoryNav();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initHeader);
} else {
  initHeader();
}
