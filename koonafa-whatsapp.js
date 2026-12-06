(() => {
  const storageKey = 'koonafa.whatsapp.seen.v1';
  const phone = '919172712982';
  const topics = [
    ['Hotel representation', 'I’m looking for hotel or resort sales representation. Please share the markets you cover and how an appointment works.'],
    ['DMC & travel trade', 'I’d like to discuss DMC representation or travel trade distribution. Please tell me how we can work together.'],
    ['MICE & group travel', 'I’m planning a group, incentive or business event. Please help me scope venues, accommodation and ground arrangements.'],
    ['Destination marketing', 'I’d like to discuss destination marketing. Please share how you approach trade engagement, campaigns and roadshows.'],
  ];
  const general = 'I’d like to discuss a B2B travel or hospitality enquiry with the Koonafa Global team.';

  if (document.getElementById('kg-wa-host')) return;

  const bubble = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 11.4a8.4 8.4 0 0 1-12 7.6L4 20l1-4.4a8.4 8.4 0 1 1 15.5-4.2Z"/><path d="M8.4 8.2c.1 3.6 2 5.7 5.6 6.8l1.2-1.6-1.7-1-1 1c-1.4-.6-2.4-1.6-2.9-3l.7-.9-.9-1.7-1 .4Z"/></svg>';
  const close = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg>';
  const host = document.createElement('div');
  host.id = 'kg-wa-host';
  host.hidden = true;
  const shadow = host.attachShadow({mode: 'open'});
  const stylesheet = document.createElement('link');
  stylesheet.rel = 'stylesheet';
  stylesheet.href = '/koonafa-whatsapp.css';
  stylesheet.addEventListener('load', () => { host.hidden = false; }, {once: true});
  const root = document.createElement('div');
  root.id = 'kg-wa-widget';
  root.innerHTML = `
    <section class="kg-wa-card" id="kg-wa-card" role="dialog" aria-labelledby="kg-wa-title" hidden>
      <div class="kg-wa-brand">
        <span class="kg-wa-monogram" aria-hidden="true">K</span>
        <div><h2 id="kg-wa-title">Koonafa Global</h2><p>Hospitality &amp; travel trade enquiries</p></div>
        <button type="button" class="kg-wa-close" aria-label="Close WhatsApp enquiries">${close}</button>
      </div>
      <div class="kg-wa-body">
        <p class="kg-wa-greeting">How can we help with your travel or hospitality plans?</p>
        <p class="kg-wa-label">Choose a starting point</p>
        <ul class="kg-wa-topics">${topics.map(([label], index) => `
          <li><a data-wa-topic="${index}" target="_blank" rel="noopener noreferrer">${label}<span aria-hidden="true">↗</span></a></li>`).join('')}</ul>
        <a class="kg-wa-primary" data-wa-topic="general" target="_blank" rel="noopener noreferrer">${bubble}Chat on WhatsApp</a>
        <p class="kg-wa-note">Editable WhatsApp draft</p>
      </div>
    </section>
    <button type="button" class="kg-wa-toggle" aria-label="Open WhatsApp enquiries" aria-controls="kg-wa-card" aria-expanded="false">
      <span class="kg-wa-launch-icon">${bubble}</span><span class="kg-wa-dismiss-icon">${close}</span>
    </button>
  `;
  shadow.append(stylesheet, root);
  document.body.append(host);

  const panel = root.querySelector('.kg-wa-card');
  const launcher = root.querySelector('.kg-wa-toggle');
  const dismiss = root.querySelector('.kg-wa-close');
  let shownHere = false;
  let timer;

  function wasShown() {
    try {
      return shownHere || sessionStorage.getItem(storageKey) === '1';
    } catch {
      return shownHere;
    }
  }

  function markShown() {
    shownHere = true;
    try {
      sessionStorage.setItem(storageKey, '1');
    } catch {
      // Navigation persistence depends on browser storage access.
    }
  }

  function syncLink(link) {
    const selection = link.dataset.waTopic;
    const greeting = selection === 'general' ? general : topics[Number(selection)][1];
    const message = `Hi Koonafa Global, ${greeting}\n\nPage title: ${document.title}\nPage URL: ${window.location.href}`;
    link.href = `https://wa.me/${phone}?text=${encodeURIComponent(message)}`;
  }

  for (const link of root.querySelectorAll('[data-wa-topic]')) {
    syncLink(link);
    link.addEventListener('click', () => syncLink(link));
    link.addEventListener('pointerdown', () => syncLink(link));
    link.addEventListener('focus', () => syncLink(link));
  }

  function openWidget(manual) {
    window.clearTimeout(timer);
    markShown();
    for (const link of root.querySelectorAll('[data-wa-topic]')) syncLink(link);
    panel.hidden = false;
    launcher.setAttribute('aria-expanded', 'true');
    launcher.setAttribute('aria-label', 'Close WhatsApp enquiries');
    if (manual) dismiss.focus({preventScroll: true});
  }

  function closeWidget() {
    const restoreFocus = root.contains(shadow.activeElement);
    panel.hidden = true;
    launcher.setAttribute('aria-expanded', 'false');
    launcher.setAttribute('aria-label', 'Open WhatsApp enquiries');
    if (restoreFocus) launcher.focus({preventScroll: true});
  }

  launcher.addEventListener('click', () => panel.hidden ? openWidget(true) : closeWidget());
  dismiss.addEventListener('click', closeWidget);
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !event.defaultPrevented && !panel.hidden) {
      if (root.contains(shadow.activeElement)) event.preventDefault();
      closeWidget();
    }
  });

  if (!wasShown()) {
    timer = window.setTimeout(() => {
      if (!wasShown()) openWidget(false);
    }, 8000);
  }
})();
