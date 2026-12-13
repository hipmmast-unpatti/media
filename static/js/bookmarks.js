const STORAGE_KEY = 'hm.bookmarks.v1';

let snackTimer = null;

export function showSnackbar(message) {
  const snackbar = document.getElementById('hm-snackbar');
  if (!snackbar) return;
  snackbar.textContent = message;
  snackbar.hidden = false;
  if (snackTimer !== null) {
    window.clearTimeout(snackTimer);
  }
  snackTimer = window.setTimeout(() => {
    snackbar.hidden = true;
    snackTimer = null;
  }, 2400);
}

export function isStorageAvailable() {
  try {
    const testKey = '__hm_storage_test__';
    window.localStorage.setItem(testKey, '1');
    window.localStorage.removeItem(testKey);
    return true;
  } catch {
    return false;
  }
}

export function readBookmarks() {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    const unique = [];
    for (const item of parsed) {
      if (typeof item === 'string' && item.length > 0 && !unique.includes(item)) {
        unique.push(item);
      }
    }
    return unique;
  } catch {
    return [];
  }
}

export function writeBookmarks(slugs) {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(slugs));
    return true;
  } catch {
    return false;
  }
}

export function syncBookmarkButtons(slugs) {
  const buttons = document.querySelectorAll('.bookmark-toggle');
  for (const btn of buttons) {
    const slug = btn.getAttribute('data-bookmark-slug') || '';
    const title = btn.getAttribute('data-bookmark-title') || 'artikel';
    const isSaved = slugs.includes(slug);

    btn.hidden = false;
    btn.setAttribute('aria-pressed', isSaved ? 'true' : 'false');
    btn.setAttribute(
      'aria-label',
      isSaved ? `Hapus dari tersimpan: ${title}` : `Simpan artikel: ${title}`
    );

    if (btn.hasAttribute('data-card-bookmark')) {
      if (isSaved) {
        btn.classList.remove('bg-surface', 'border-outline', 'text-on-surface');
        btn.classList.add('bg-indigo-tint', 'border-indigo-tint', 'text-primary');
      } else {
        btn.classList.remove('bg-indigo-tint', 'border-indigo-tint', 'text-primary');
        btn.classList.add('bg-surface', 'border-outline', 'text-on-surface');
      }
    }

    const labelEl = btn.querySelector('.bookmark-label');
    if (labelEl) {
      labelEl.textContent = isSaved ? 'Tersimpan' : 'Simpan';
    }
  }
}

function initCategoryScroll() {
  const scrollBtn = document.getElementById('scroll-categories-btn');
  const catRow = document.getElementById('category-row');
  if (!scrollBtn || !catRow) return;

  const updateVisibility = () => {
    const overflow = catRow.scrollWidth - catRow.clientWidth > 4;
    const atEnd = catRow.scrollLeft + catRow.clientWidth >= catRow.scrollWidth - 4;
    scrollBtn.hidden = !overflow || atEnd;
  };

  updateVisibility();
  catRow.addEventListener('scroll', updateVisibility, { passive: true });
  window.addEventListener('resize', updateVisibility, { passive: true });

  scrollBtn.addEventListener('click', () => {
    const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    catRow.scrollBy({ left: 160, behavior: reduceMotion ? 'auto' : 'smooth' });
  });
}

function initBookmarks() {
  initCategoryScroll();

  if (!isStorageAvailable()) {
    return;
  }

  let current = readBookmarks();
  syncBookmarkButtons(current);

  document.addEventListener('click', (event) => {
    const target = event.target instanceof Element ? event.target.closest('.bookmark-toggle') : null;
    if (!target) return;

    const slug = target.getAttribute('data-bookmark-slug');
    if (!slug) return;

    current = readBookmarks();
    const exists = current.includes(slug);
    const next = exists ? current.filter((s) => s !== slug) : [slug, ...current];

    if (!writeBookmarks(next)) {
      return;
    }

    syncBookmarkButtons(next);
    showSnackbar(exists ? 'Dihapus dari tersimpan' : 'Disimpan ke daftar bacaan');
    window.dispatchEvent(new CustomEvent('hm:bookmarks-changed', { detail: { slugs: next } }));
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initBookmarks);
} else {
  initBookmarks();
}
