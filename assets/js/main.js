// Apply the saved preference before the stylesheet paints.
(() => {
  const root = document.documentElement;
  const modes = ['system', 'light', 'dark'];
  const labels = root.lang === 'zh-CN' ? ['跟随系统', '浅色', '深色'] : ['System', 'Light', 'Dark'];
  let index = 0;
  try {
    index = Math.max(0, modes.indexOf(localStorage.getItem('v2dl-theme') ?? 'system'));
  } catch {
    // Storage may be disabled. Keep the preference for this page only.
  }
  root.dataset.theme = modes[index];

  document.addEventListener('DOMContentLoaded', () => {
    const button = document.querySelector('nav button');
    if (!(button instanceof HTMLButtonElement)) return;
    const name = button.getAttribute('aria-label');
    const update = () => {
      root.dataset.theme = modes[index];
      button.title = name + ' · ' + labels[index];
      button.setAttribute('aria-label', button.title);
    };
    update();
    button.hidden = false;
    button.addEventListener('click', () => {
      index = (index + 1) % modes.length;
      update();
      try {
        localStorage.setItem('v2dl-theme', modes[index]);
      } catch {
        // The visual change still works without storage.
      }
    });
  });
})();
