import { showSnackbar } from './bookmarks.js';

export async function copyText(text) {
  if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // Fall through to selection-based fallback
    }
  }

  try {
    const helper = document.createElement('textarea');
    helper.value = text;
    helper.setAttribute('readonly', '');
    helper.style.position = 'fixed';
    helper.style.opacity = '0';
    helper.style.pointerEvents = 'none';
    document.body.appendChild(helper);
    helper.focus();
    helper.select();
    const ok = typeof document.execCommand === 'function' && document.execCommand('copy');
    document.body.removeChild(helper);
    return Boolean(ok);
  } catch {
    return false;
  }
}

function initShare() {
  const canShare = Boolean(
    (navigator && typeof navigator.share === 'function') ||
      (navigator && navigator.clipboard && typeof navigator.clipboard.writeText === 'function') ||
      typeof document.execCommand === 'function'
  );
  if (!canShare) return;

  const buttons = document.querySelectorAll('.share-btn[data-requires-js="share"]');
  for (const btn of buttons) {
    btn.hidden = false;
  }

  document.addEventListener('click', async (event) => {
    const btn = event.target instanceof Element ? event.target.closest('.share-btn') : null;
    if (!btn) return;

    const title = btn.getAttribute('data-share-title') || document.title;
    const url = btn.getAttribute('data-share-url') || window.location.href;

    if (navigator && typeof navigator.share === 'function') {
      try {
        await navigator.share({ title, url });
        return;
      } catch (err) {
        if (err && err.name === 'AbortError') {
          return;
        }
        // Fall through to copy link fallback
      }
    }

    const copied = await copyText(url);
    showSnackbar(copied ? 'Tautan disalin' : 'Salin tautan dari bilah alamat');
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initShare);
} else {
  initShare();
}
