import { isStorageAvailable, showSnackbar } from './bookmarks.js';
import { copyText } from './share.js';

const GUIDE_CHECKLIST_KEY = 'hm.guide-checklist.v1';

function readCheckedIds() {
  try {
    const raw = window.localStorage.getItem(GUIDE_CHECKLIST_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter((item) => typeof item === 'string');
  } catch {
    return [];
  }
}

function writeCheckedIds(ids) {
  try {
    window.localStorage.setItem(GUIDE_CHECKLIST_KEY, JSON.stringify(ids));
  } catch {
    // Storage unavailable; keep session checkbox state in DOM only
  }
}

function initGuideChecklist() {
  const container = document.getElementById('guide-checklist');
  if (!container) return;

  const checkboxes = container.querySelectorAll('input[type="checkbox"][data-guide-check]');
  if (checkboxes.length === 0) return;

  const canStore = isStorageAvailable();
  if (canStore) {
    const saved = readCheckedIds();
    for (const box of checkboxes) {
      const id = box.getAttribute('data-guide-check');
      if (id && saved.includes(id)) {
        box.checked = true;
      }
    }
  }

  container.addEventListener('change', (event) => {
    const box = event.target;
    if (!(box instanceof HTMLInputElement) || !box.hasAttribute('data-guide-check')) return;
    if (!canStore) return;

    const checkedIds = [];
    for (const item of checkboxes) {
      if (item.checked) {
        const id = item.getAttribute('data-guide-check');
        if (id) checkedIds.push(id);
      }
    }
    writeCheckedIds(checkedIds);
  });
}

function initCopyMarkdownButtons() {
  const canCopy = Boolean(
    (navigator && navigator.clipboard && typeof navigator.clipboard.writeText === 'function') ||
      typeof document.execCommand === 'function'
  );
  if (!canCopy) return;

  const buttons = document.querySelectorAll('.copy-md-btn[data-requires-js="copy"]');
  for (const btn of buttons) {
    btn.hidden = false;
  }

  document.addEventListener('click', async (event) => {
    const btn = event.target instanceof Element ? event.target.closest('.copy-md-btn') : null;
    if (!btn) return;
    const code = btn.getAttribute('data-copy-code') || '';
    if (!code) return;
    const ok = await copyText(code);
    showSnackbar(ok ? 'Sintaks disalin' : 'Gagal menyalin sintaks');
  });
}

function initTocHighlight() {
  const nav = document.querySelector('nav[aria-label="Daftar isi panduan"]');
  if (!nav) return;
  const links = nav.querySelectorAll('a[href^="#"]');
  if (links.length === 0) return;

  const activeClasses = ['bg-primary', 'text-on-primary'];
  const inactiveClasses = ['bg-surface', 'border', 'border-outline', 'text-on-surface', 'hover:bg-lavender-surface'];

  const setActive = (hash) => {
    const targetHash = hash || '#mulai';
    let matched = false;
    for (const link of links) {
      if (link.getAttribute('href') === targetHash) {
        matched = true;
        break;
      }
    }
    const effectiveHash = matched ? targetHash : '#mulai';
    for (const link of links) {
      const isMatch = link.getAttribute('href') === effectiveHash;
      if (isMatch) {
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
      const href = link.getAttribute('href');
      if (href) setActive(href);
    });
  }
}

function initGuide() {
  initGuideChecklist();
  initCopyMarkdownButtons();
  initTocHighlight();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initGuide);
} else {
  initGuide();
}
