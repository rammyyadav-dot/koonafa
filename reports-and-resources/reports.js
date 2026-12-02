/* Reports & Resources hub: progressive enhancement (all items render without JavaScript). */
(function () {
  var tg = document.getElementById('navToggle'), nav = document.getElementById('primaryNav');
  if (tg && nav) {
    tg.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      tg.setAttribute('aria-expanded', open); tg.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { tg.click(); tg.focus(); } });
  }
  var grid = document.getElementById('grid');
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.card'));
  var topic = document.getElementById('f-topic'), period = document.getElementById('f-period');
  var q = document.getElementById('f-q'), count = document.getElementById('count');
  var more = document.getElementById('more'), clear = document.getElementById('f-clear');
  var STEP = 12, shown = STEP;

  function matches() {
    var t = topic.value, p = period.value, s = q.value.trim().toLowerCase();
    return cards.filter(function (c) {
      return (!t || c.dataset.cluster === t) && (!p || c.dataset.period === p) && (!s || c.dataset.text.indexOf(s) > -1);
    });
  }
  function render() {
    var list = matches();
    cards.forEach(function (c) { c.hidden = true; });
    list.slice(0, shown).forEach(function (c) { c.hidden = false; });
    var n = Math.min(shown, list.length);
    count.textContent = list.length ? "You've viewed " + n + ' of ' + list.length + ' items' : 'No reports match these filters.';
    more.hidden = n >= list.length;
  }
  function reset() { shown = STEP; render(); }
  [topic, period].forEach(function (el) { el.addEventListener('change', reset); });
  q.addEventListener('input', reset);
  more.addEventListener('click', function () { shown += STEP; render(); });
  clear.addEventListener('click', function () { topic.value = ''; period.value = ''; q.value = ''; reset(); });
  var preset = new URLSearchParams(location.search).get('topic');
  if (preset) topic.value = preset;
  render();
})();
