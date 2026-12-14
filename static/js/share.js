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

function buildShareHref(platform, base, title, url) {
  const encodedUrl = encodeURIComponent(url);
  const encodedTitle = encodeURIComponent(title);
  if (platform === 'whatsapp') {
    return `${base}?text=${encodeURIComponent(`${title} ${url}`)}`;
  }
  if (platform === 'facebook') {
    return `${base}?u=${encodedUrl}`;
  }
  if (platform === 'x') {
    return `${base}?text=${encodedTitle}&url=${encodedUrl}`;
  }
  if (platform === 'telegram') {
    return `${base}?url=${encodedUrl}&text=${encodedTitle}`;
  }
  if (platform === 'email') {
    return `${base}?subject=${encodedTitle}&body=${encodeURIComponent(`${title}\n\n${url}`)}`;
  }
  return base;
}

function getFocusableElements(container) {
  const nodes = container.querySelectorAll(
    'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
  );
  const result = [];
  for (const node of nodes) {
    if (node instanceof HTMLElement && !node.hidden && node.offsetParent !== null) {
      result.push(node);
    }
  }
  return result;
}

export function createBottomSheet({
  sheet,
  panel,
  handle,
  closeBtn,
  source,
  getInitialFocus,
  onBeforeOpen,
}) {
  let lastTrigger = null;
  let closeTimer = null;

  const isReducedMotion = () =>
    Boolean(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  const isOpen = () => Boolean(sheet && !sheet.hidden);

  const finishClose = (restoreFocus) => {
    if (!sheet) return;
    sheet.hidden = true;
    if (panel) panel.style.transform = '';
    if (restoreFocus && lastTrigger instanceof HTMLElement && lastTrigger.isConnected) {
      lastTrigger.focus();
    }
    lastTrigger = null;
  };

  const close = ({ restoreFocus = true, immediate = false } = {}) => {
    if (!sheet || sheet.hidden) return;
    if (closeTimer !== null) {
      window.clearTimeout(closeTimer);
      closeTimer = null;
    }

    sheet.classList.remove('is-open');
    document.body.style.overflow = '';

    if (immediate || isReducedMotion()) {
      finishClose(restoreFocus);
      return;
    }

    closeTimer = window.setTimeout(() => {
      closeTimer = null;
      finishClose(restoreFocus);
    }, 220);
  };

  const open = ({ trigger, context } = {}) => {
    if (!sheet || !panel) return;
    if (closeTimer !== null) {
      window.clearTimeout(closeTimer);
      closeTimer = null;
    }

    window.dispatchEvent(new CustomEvent('hm:close-overlays', { detail: { source } }));
    lastTrigger = trigger || document.activeElement;

    if (typeof onBeforeOpen === 'function') {
      onBeforeOpen(context);
    }

    panel.style.transform = '';
    document.body.style.overflow = 'hidden';
    sheet.hidden = false;

    window.requestAnimationFrame(() => {
      if (!sheet.hidden) {
        sheet.classList.add('is-open');
      }
      const target = typeof getInitialFocus === 'function' ? getInitialFocus() : null;
      if (target instanceof HTMLElement) {
        target.focus();
      } else if (closeBtn instanceof HTMLElement) {
        closeBtn.focus();
      }
    });
  };

  if (closeBtn) {
    closeBtn.addEventListener('click', () => close({ restoreFocus: true }));
  }

  if (sheet) {
    sheet.addEventListener('click', (event) => {
      if (event.target === sheet) {
        close({ restoreFocus: true });
      }
    });
  }

  document.addEventListener('keydown', (event) => {
    if (!isOpen()) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      close({ restoreFocus: true });
      return;
    }
    if (event.key === 'Tab' && panel) {
      const focusables = getFocusableElements(panel);
      if (focusables.length === 0) return;
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (event.shiftKey && (document.activeElement === first || !panel.contains(document.activeElement))) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });

  if (handle && panel) {
    let startY = null;
    let deltaY = 0;

    handle.addEventListener(
      'touchstart',
      (event) => {
        if (!isOpen() || !event.touches || event.touches.length !== 1) return;
        startY = event.touches[0].clientY;
        deltaY = 0;
        panel.style.transition = 'none';
      },
      { passive: true }
    );

    handle.addEventListener(
      'touchmove',
      (event) => {
        if (startY === null || !event.touches || event.touches.length !== 1) return;
        deltaY = Math.max(0, event.touches[0].clientY - startY);
        panel.style.transform = `translateY(${deltaY}px)`;
      },
      { passive: true }
    );

    const endSwipe = () => {
      if (startY === null) return;
      startY = null;
      panel.style.transition = '';
      if (deltaY > 64) {
        close({ restoreFocus: true });
      } else {
        panel.style.transform = '';
      }
      deltaY = 0;
    };

    handle.addEventListener('touchend', endSwipe, { passive: true });
    handle.addEventListener('touchcancel', endSwipe, { passive: true });
  }

  window.addEventListener('hm:close-overlays', (event) => {
    const incoming = event && event.detail ? event.detail.source : '';
    if (incoming !== source) {
      close({ restoreFocus: false, immediate: true });
    }
  });
  window.addEventListener('pagehide', () => close({ restoreFocus: false, immediate: true }));
  window.addEventListener('pageshow', () => close({ restoreFocus: false, immediate: true }));

  return { open, close, isOpen };
}

function initShare() {
  const buttons = document.querySelectorAll('.share-btn[data-requires-js="share"]');
  for (const btn of buttons) {
    btn.hidden = false;
  }

  const sheet = document.getElementById('share-sheet');
  const panel = document.getElementById('share-sheet-panel');
  const handle = document.getElementById('share-sheet-handle');
  const subtitle = document.getElementById('share-sheet-subtitle');
  const closeBtn = document.getElementById('close-share-sheet-btn');
  const copyBtn = sheet ? sheet.querySelector('[data-share-copy]') : null;
  const nativeBtn = sheet ? sheet.querySelector('[data-share-native]') : null;
  const shareLinks = sheet ? sheet.querySelectorAll('[data-share-link]') : [];

  if (!sheet || !panel) return;

  const hasNativeShare = Boolean(navigator && typeof navigator.share === 'function');
  if (nativeBtn) {
    nativeBtn.hidden = !hasNativeShare;
  }

  let currentShare = { title: document.title, url: window.location.href };

  const updateLinks = (title, url) => {
    for (const link of shareLinks) {
      const platform = link.getAttribute('data-share-link') || '';
      const base = link.getAttribute('data-share-base') || link.getAttribute('href') || '';
      link.setAttribute('href', buildShareHref(platform, base, title, url));
    }
  };

  const controller = createBottomSheet({
    sheet,
    panel,
    handle,
    closeBtn,
    source: 'share-sheet',
    getInitialFocus: () => (copyBtn instanceof HTMLElement ? copyBtn : closeBtn),
    onBeforeOpen: (ctx) => {
      currentShare = {
        title: (ctx && ctx.title) || document.title,
        url: (ctx && ctx.url) || window.location.href,
      };
      if (subtitle) {
        subtitle.textContent = currentShare.title;
        subtitle.hidden = !currentShare.title;
      }
      updateLinks(currentShare.title, currentShare.url);
    },
  });

  document.addEventListener('click', (event) => {
    const btn = event.target instanceof Element ? event.target.closest('.share-btn') : null;
    if (!btn) return;
    const title = btn.getAttribute('data-share-title') || document.title;
    const url = btn.getAttribute('data-share-url') || window.location.href;
    controller.open({ trigger: btn, context: { title, url } });
  });

  for (const link of shareLinks) {
    link.addEventListener('click', () => {
      controller.close({ restoreFocus: false });
    });
  }

  if (copyBtn) {
    copyBtn.addEventListener('click', async () => {
      const copied = await copyText(currentShare.url);
      controller.close({ restoreFocus: true });
      showSnackbar(copied ? 'Tautan disalin' : 'Salin tautan dari bilah alamat');
    });
  }

  if (nativeBtn && hasNativeShare) {
    nativeBtn.addEventListener('click', async () => {
      try {
        await navigator.share({ title: currentShare.title, url: currentShare.url });
        controller.close({ restoreFocus: true });
      } catch (err) {
        if (err && err.name === 'AbortError') {
          return;
        }
        const copied = await copyText(currentShare.url);
        controller.close({ restoreFocus: true });
        showSnackbar(copied ? 'Tautan disalin' : 'Salin tautan dari bilah alamat');
      }
    });
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initShare);
} else {
  initShare();
}
