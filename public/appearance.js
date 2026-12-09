// Runs before the app loads (an external file, because the security policy blocks inline
// scripts): applies the saved colour scheme and text size so dark-mode users see no white
// flash. Keep in step with src/Components/services/appearance.js.
(function () {
  var root = document.documentElement;
  try {
    var mode = localStorage.getItem('mui-mode') || 'system';
    var dark = mode === 'dark' || (mode === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
    root.setAttribute('data-color-scheme', dark ? 'dark' : 'light');
    var size = (JSON.parse(localStorage.getItem('ak-preferences') || '{}') || {}).textSize;
    var sizes = { large: '112.5%', larger: '125%' };
    if (sizes[size]) root.style.fontSize = sizes[size];
  } catch (e) { /* storage blocked: defaults */ }
})();
