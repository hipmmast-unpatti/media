function initReadingProgress() {
  const track = document.getElementById('reading-progress-track');
  const bar = document.getElementById('reading-progress-bar');
  const article = document.getElementById('article-body');
  if (!track || !bar || !article) return;

  track.hidden = false;
  let ticking = false;

  const update = () => {
    ticking = false;
    const articleBottom = article.offsetTop + article.offsetHeight;
    const scrollable = articleBottom - window.innerHeight;
    let percent = 0;

    if (scrollable <= 0) {
      percent = 100;
    } else {
      percent = Math.round((window.scrollY / scrollable) * 100);
      if (percent < 0) percent = 0;
      if (percent > 100) percent = 100;
    }

    bar.style.width = `${percent}%`;
    track.setAttribute('aria-valuenow', String(percent));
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

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initReadingProgress);
} else {
  initReadingProgress();
}
