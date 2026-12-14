import { isStorageAvailable, showSnackbar } from './bookmarks.js';
import { copyText } from './share.js';

const AUTHOR_STORAGE_KEY = 'hm.author.v1';
const STARTER_STORAGE_KEY = 'hm.starter.v1';
const GUIDE_CHECKLIST_KEY = 'hm.guide-checklist.v1';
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

const LEGACY_SECTION_TO_ACCORDION = {
  struktur: 'acc-panel-3',
  gaya: 'acc-panel-4',
  gambar: 'acc-panel-5',
  markdown: 'acc-panel-6',
  checklist: 'acc-panel-7',
  kelola: 'acc-panel-8',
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

function readStoredAuthorId() {
  try {
    const val = window.localStorage.getItem(AUTHOR_STORAGE_KEY);
    return typeof val === 'string' && val.length > 0 ? val : '';
  } catch {
    return '';
  }
}

function applyAuthorEditorLinks() {
  const config = readJsonScript('guide-config', { tulisUrl: '../tulis/' });
  const tulisUrl = typeof config.tulisUrl === 'string' ? config.tulisUrl : '../tulis/';
  const tulisBase = tulisUrl.endsWith('/') ? tulisUrl : `${tulisUrl}/`;

  const storedId = readStoredAuthorId();
  if (!storedId) return;

  const authors = readJsonScript('author-list', []);
  const match = authors.find(
    (a) => a && typeof a.author_id === 'string' && a.author_id === storedId && a.role === 'author'
  );
  if (!match) return;

  const editorUrl = `${tulisBase}${encodeURIComponent(match.author_id)}/`;
  const newUrl = `${editorUrl}#/collections/artikel/new`;
  for (const link of document.querySelectorAll('[data-editor-link]')) {
    link.href = editorUrl;
  }
  for (const link of document.querySelectorAll('[data-editor-new]')) {
    link.href = newUrl;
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

function openAccordionPanel(panelId) {
  if (!panelId) return;
  const trigger = document.querySelector(`.acc-trigger[aria-controls="${panelId}"]`);
  const panel = document.getElementById(panelId);
  if (!trigger || !panel) return;
  trigger.setAttribute('aria-expanded', 'true');
  panel.hidden = false;
  const chevron = trigger.querySelector('.acc-chevron');
  if (chevron) chevron.classList.add('rotate-180');
  trigger.scrollIntoView({ block: 'center', behavior: 'auto' });
}

function resolveTabFromHash(rawHash) {
  const clean = String(rawHash || '')
    .replace(/^#/, '')
    .toLowerCase();
  if (clean === 'ide') return { tab: 'ide', accordionId: '' };
  if (clean === 'panduan' || clean === 'panduan-penulis') {
    return { tab: 'panduan', accordionId: '' };
  }
  if (clean in LEGACY_SECTION_TO_ACCORDION) {
    return { tab: 'panduan', accordionId: LEGACY_SECTION_TO_ACCORDION[clean] };
  }
  return { tab: 'mulai', accordionId: '' };
}

function initTabs() {
  const tabButtons = Array.from(document.querySelectorAll('.guide-tab[data-tab]'));
  if (tabButtons.length === 0) return;

  const panels = {
    mulai: document.getElementById('panel-mulai'),
    panduan: document.getElementById('panel-panduan'),
    ide: document.getElementById('panel-ide'),
  };

  const activeClasses = ['bg-primary', 'text-on-primary'];
  const inactiveClasses = ['text-on-surface-muted', 'hover:text-on-surface'];

  let currentTab = 'mulai';

  const activateTab = (tabKey, { updateHash = false, focusTab = false, scrollTop = false } = {}) => {
    const validKey = tabKey in panels && panels[tabKey] ? tabKey : 'mulai';
    currentTab = validKey;

    for (const btn of tabButtons) {
      const key = btn.getAttribute('data-tab');
      const isActive = key === validKey;
      btn.setAttribute('aria-selected', isActive ? 'true' : 'false');
      btn.setAttribute('tabindex', isActive ? '0' : '-1');
      if (isActive) {
        btn.classList.remove(...inactiveClasses);
        btn.classList.add(...activeClasses);
      } else {
        btn.classList.remove(...activeClasses);
        btn.classList.add(...inactiveClasses);
      }
      if (isActive && focusTab) {
        btn.focus();
      }
    }

    for (const [key, panel] of Object.entries(panels)) {
      if (panel) {
        panel.hidden = key !== validKey;
      }
    }

    if (updateHash) {
      const targetHash = `#${validKey}`;
      if (window.location.hash !== targetHash) {
        if (window.history && typeof window.history.pushState === 'function') {
          window.history.pushState(null, '', targetHash);
        } else {
          window.location.hash = targetHash;
        }
      }
    }

    if (scrollTop) {
      window.scrollTo({ top: 0, behavior: 'auto' });
    }
  };

  const syncFromLocation = ({ scrollTop = false } = {}) => {
    const { tab, accordionId } = resolveTabFromHash(window.location.hash);
    activateTab(tab, { updateHash: false, focusTab: false, scrollTop });
    if (accordionId) {
      openAccordionPanel(accordionId);
    }
  };

  tabButtons.forEach((btn, idx) => {
    btn.addEventListener('click', () => {
      const key = btn.getAttribute('data-tab') || 'mulai';
      activateTab(key, { updateHash: true, focusTab: false, scrollTop: true });
    });

    btn.addEventListener('keydown', (event) => {
      let nextIdx = -1;
      if (event.key === 'ArrowRight') {
        nextIdx = (idx + 1) % tabButtons.length;
      } else if (event.key === 'ArrowLeft') {
        nextIdx = (idx - 1 + tabButtons.length) % tabButtons.length;
      } else if (event.key === 'Home') {
        nextIdx = 0;
      } else if (event.key === 'End') {
        nextIdx = tabButtons.length - 1;
      }
      if (nextIdx < 0) return;
      event.preventDefault();
      const targetBtn = tabButtons[nextIdx];
      const key = targetBtn ? targetBtn.getAttribute('data-tab') || 'mulai' : 'mulai';
      activateTab(key, { updateHash: true, focusTab: true, scrollTop: false });
    });
  });

  document.addEventListener('click', (event) => {
    const trigger =
      event.target instanceof Element ? event.target.closest('[data-switch-tab]') : null;
    if (!trigger) return;
    event.preventDefault();
    const targetTab = trigger.getAttribute('data-switch-tab') || 'mulai';
    if (targetTab !== currentTab || window.scrollY > 0) {
      activateTab(targetTab, { updateHash: true, focusTab: false, scrollTop: true });
    }
  });

  window.addEventListener('hashchange', () => syncFromLocation({ scrollTop: true }));
  window.addEventListener('popstate', () => syncFromLocation({ scrollTop: false }));

  syncFromLocation({ scrollTop: false });
}

function initStarterChecklist() {
  const buttons = Array.from(document.querySelectorAll('.journey-check[data-starter-step]'));
  const arc = document.getElementById('progress-ring-arc');
  const label = document.getElementById('progress-ring-label');
  const title = document.getElementById('progress-title');
  if (buttons.length === 0) return;

  const canStore = isStorageAvailable();
  if (canStore) {
    const saved = readStarterSteps();
    for (const btn of buttons) {
      const step = btn.getAttribute('data-starter-step');
      if (step && saved.includes(step)) {
        btn.setAttribute('aria-checked', 'true');
      }
    }
  }

  const updateProgress = () => {
    let completed = 0;
    for (const btn of buttons) {
      const checked = btn.getAttribute('aria-checked') === 'true';
      const row = btn.parentElement;
      const titleSpan = row ? row.querySelector('.journey-title') : null;
      if (checked) {
        completed += 1;
        if (titleSpan) {
          titleSpan.classList.add('text-on-surface-muted');
          titleSpan.classList.remove('text-on-surface');
        }
      } else if (titleSpan) {
        titleSpan.classList.remove('text-on-surface-muted');
        titleSpan.classList.add('text-on-surface');
      }
    }

    const total = buttons.length;
    if (arc) {
      const offset = RING_CIRCUMFERENCE * (1 - completed / total);
      arc.setAttribute('stroke-dashoffset', offset.toFixed(2));
    }
    if (label) {
      label.textContent = `${completed}/${total}`;
    }
    if (title) {
      const remaining = total - completed;
      if (completed === 0) {
        title.textContent = 'Mulai dari langkah pertama';
      } else if (remaining === 0) {
        title.textContent = 'Mantap, semua langkah selesai!';
      } else {
        title.textContent = `Lanjut, tinggal ${remaining} langkah lagi`;
      }
    }
  };

  updateProgress();

  for (const btn of buttons) {
    btn.addEventListener('click', () => {
      const nextChecked = btn.getAttribute('aria-checked') !== 'true';
      btn.setAttribute('aria-checked', nextChecked ? 'true' : 'false');
      updateProgress();
      if (!canStore) return;
      const done = [];
      for (const item of buttons) {
        if (item.getAttribute('aria-checked') === 'true') {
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

  if (copyBtn) copyBtn.hidden = false;

  let activeKey = 'opini';
  const chips = Array.from(tabsWrap.querySelectorAll('.template-chip[data-template-key]'));
  const activeChipClasses = ['bg-primary', 'text-on-primary'];
  const inactiveChipClasses = [
    'bg-surface',
    'border',
    'border-outline',
    'text-on-surface',
    'hover:bg-lavender-surface',
  ];

  const buildTemplateMarkdown = (key) => {
    const sections = TEMPLATES[key] || TEMPLATES.opini;
    return sections.map(([heading, hint]) => `${heading}\n\n${hint}`).join('\n\n');
  };

  const renderPreview = (key, focusSelected = false) => {
    activeKey = key in TEMPLATES ? key : 'opini';
    const sections = TEMPLATES[activeKey];

    for (const chip of chips) {
      const chipKey = chip.getAttribute('data-template-key');
      const isSelected = chipKey === activeKey;
      chip.setAttribute('aria-selected', isSelected ? 'true' : 'false');
      chip.setAttribute('tabindex', isSelected ? '0' : '-1');
      if (isSelected) {
        chip.classList.remove(...inactiveChipClasses);
        chip.classList.add(...activeChipClasses);
        if (focusSelected) chip.focus();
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

  chips.forEach((chip, idx) => {
    chip.setAttribute('tabindex', chip.getAttribute('aria-selected') === 'true' ? '0' : '-1');
    chip.addEventListener('click', () => {
      const key = chip.getAttribute('data-template-key') || 'opini';
      renderPreview(key);
    });
    chip.addEventListener('keydown', (event) => {
      if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
      event.preventDefault();
      const nextIdx =
        event.key === 'ArrowRight'
          ? (idx + 1) % chips.length
          : (idx - 1 + chips.length) % chips.length;
      const nextChip = chips[nextIdx];
      if (!nextChip) return;
      const key = nextChip.getAttribute('data-template-key') || 'opini';
      renderPreview(key, true);
    });
  });

  if (copyBtn) {
    let labelTimer = null;
    const labelSpan = copyBtn.querySelector('span');
    copyBtn.addEventListener('click', async () => {
      const markdown = buildTemplateMarkdown(activeKey);
      const copied = await copyText(markdown);
      if (copied) {
        if (fallbackArea) fallbackArea.hidden = true;
        showSnackbar('Kerangka disalin');
        if (labelSpan) {
          labelSpan.textContent = 'Kerangka tersalin';
          if (labelTimer !== null) window.clearTimeout(labelTimer);
          labelTimer = window.setTimeout(() => {
            labelSpan.textContent = 'Salin kerangka';
            labelTimer = null;
          }, 1800);
        }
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

function initAccordions() {
  const triggers = document.querySelectorAll('.acc-trigger[aria-controls]');
  for (const btn of triggers) {
    btn.addEventListener('click', () => {
      const panelId = btn.getAttribute('aria-controls');
      const panel = panelId ? document.getElementById(panelId) : null;
      const chevron = btn.querySelector('.acc-chevron');
      const isOpen = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', isOpen ? 'false' : 'true');
      if (panel) panel.hidden = isOpen;
      if (chevron) chevron.classList.toggle('rotate-180', !isOpen);
    });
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

function initCopyButtons() {
  const copyButtons = document.querySelectorAll(
    '.copy-md-btn[data-requires-js="copy"], .copy-idea-btn[data-requires-js="copy"]'
  );
  for (const btn of copyButtons) {
    btn.hidden = false;
  }

  document.addEventListener('click', async (event) => {
    const mdBtn = event.target instanceof Element ? event.target.closest('.copy-md-btn') : null;
    if (mdBtn) {
      const code = mdBtn.getAttribute('data-copy-code') || '';
      if (!code) return;
      const ok = await copyText(code);
      showSnackbar(ok ? 'Sintaks disalin' : 'Gagal menyalin sintaks');
      return;
    }

    const ideaBtn = event.target instanceof Element ? event.target.closest('.copy-idea-btn') : null;
    if (ideaBtn) {
      const title = ideaBtn.getAttribute('data-idea-copy') || '';
      if (!title) return;
      const ok = await copyText(title);
      showSnackbar(ok ? 'Ide disalin' : 'Gagal menyalin ide');
    }
  });
}

function initIdeas() {
  const ideas = readJsonScript('idea-list', []);
  if (!Array.isArray(ideas) || ideas.length === 0) return;

  for (const el of document.querySelectorAll('[data-requires-js="ideas"]')) {
    el.hidden = false;
  }

  const catEl = document.getElementById('featured-cat');
  const titleEl = document.getElementById('featured-title');
  const descEl = document.getElementById('featured-desc');
  const copyFeaturedBtn = document.getElementById('copy-featured-btn');

  let currentIdx = ideas.findIndex(
    (item) => item && titleEl && item.title === titleEl.textContent.trim()
  );
  if (currentIdx < 0) currentIdx = 0;

  const renderFeatured = (idx) => {
    const item = ideas[idx];
    if (!item) return;
    currentIdx = idx;

    if (catEl) {
      const tones = CATEGORY_TONES[item.slug] || ['bg-indigo-tint', 'text-on-indigo-tint'];
      catEl.className = `inline-flex items-center px-gutter-md py-gutter-xs rounded-full font-label text-label-md ${tones[0]} ${tones[1]}`;
      catEl.textContent = item.kategori || item.slug || '';
    }
    if (titleEl) titleEl.textContent = item.title || '';
    if (descEl) descEl.textContent = item.desc || '';
  };

  const pickNextRandomIdx = () => {
    if (ideas.length <= 1) return 0;
    const offset = 1 + Math.floor(Math.random() * (ideas.length - 1));
    return (currentIdx + offset) % ideas.length;
  };

  for (const btn of document.querySelectorAll('.shuffle-idea-btn')) {
    btn.addEventListener('click', () => {
      renderFeatured(pickNextRandomIdx());
    });
  }

  if (copyFeaturedBtn) {
    let labelTimer = null;
    const labelSpan = copyFeaturedBtn.querySelector('span');
    copyFeaturedBtn.addEventListener('click', async () => {
      const title = titleEl ? titleEl.textContent.trim() : '';
      if (!title) return;
      const ok = await copyText(title);
      showSnackbar(ok ? 'Ide disalin' : 'Gagal menyalin ide');
      if (ok && labelSpan) {
        labelSpan.textContent = 'Ide tersalin';
        if (labelTimer !== null) window.clearTimeout(labelTimer);
        labelTimer = window.setTimeout(() => {
          labelSpan.textContent = 'Salin ide';
          labelTimer = null;
        }, 1800);
      }
    });
  }
}

function initGuide() {
  applyAuthorEditorLinks();
  initTabs();
  initStarterChecklist();
  initTemplates();
  initAccordions();
  initGuideChecklist();
  initCopyButtons();
  initIdeas();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initGuide);
} else {
  initGuide();
}
