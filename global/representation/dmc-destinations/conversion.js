const form = document.querySelector('[data-dmc-inquiry]');

function track(name, fields = {}) {
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push({event: name, ...fields});
}

if (form) {
  const step1 = form.querySelector('[data-dmc-step="1"]');
  const step2 = form.querySelector('[data-dmc-step="2"]');
  const url = new URL(window.location.href);
  const canonical = document.querySelector('link[rel="canonical"]');
  const fields = form.elements;
  let purpose = 'trade inquiry';
  const metadata = {
    page_url: canonical?.href || url.origin + url.pathname,
    primary_keyword: fields.primary_keyword.value,
    utm_source: (url.searchParams.get('utm_source') || '').slice(0, 120),
    utm_campaign: (url.searchParams.get('utm_campaign') || '').slice(0, 120),
  };
  for (const [key, value] of Object.entries(metadata)) fields[key].value = value;

  function step(number, focus = true) {
    step1.hidden = number !== 1;
    step1.disabled = number !== 1;
    step2.hidden = number !== 2;
    step2.disabled = number !== 2;
    if (focus) (number === 1 ? fields.destination : fields.name).focus();
  }

  form.querySelector('[data-dmc-next]').addEventListener('click', () => {
    if (form.reportValidity()) step(2);
  });
  form.querySelector('[data-dmc-back]').addEventListener('click', () => step(1));
  document.querySelectorAll('[data-dmc-purpose]').forEach((link) => {
    link.addEventListener('click', () => {
      purpose = link.dataset.dmcPurpose;
      if (purpose === 'discovery') fields.intent.value = 'Overseas DMC seeking India representation';
      if (purpose === 'tariff') fields.intent.value = 'Travel agent or MICE planner';
      track('dmc_inquiry_intent', {...metadata, inquiry_type: purpose});
      step(1);
    });
  });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    if (!step1.hidden) {
      if (form.reportValidity()) step(2);
      return;
    }
    step1.disabled = false;
    const data = new FormData(form);
    step1.disabled = true;
    const channel = event.submitter?.value === 'email' ? 'email' : 'whatsapp';
    const message = [
      'Hello Koonafa Global, I would like to discuss a B2B travel brief.',
      `Request: ${purpose}`,
      `I am a: ${data.get('intent')}`,
      `Destination: ${data.get('destination')}`,
      `Group size: ${data.get('group_size')}`,
      ...(data.get('brief')?.trim() ? [`Brief: ${data.get('brief').trim()}`] : []),
      `Name: ${data.get('name')}`,
      `Company: ${data.get('company')}`,
      `Work email: ${data.get('email')}`,
      `WhatsApp: ${data.get('phone')}`,
      ...Object.entries(metadata).filter(([, value]) => value).map(([key, value]) => `${key}: ${value}`),
    ].join('\n');
    track('dmc_inquiry_handoff', {...metadata, channel, inquiry_type: purpose});
    window.location.assign(channel === 'email'
      ? `mailto:Hello@koonafa.com?subject=${encodeURIComponent('B2B trade inquiry')}&body=${encodeURIComponent(message)}`
      : `https://wa.me/919172712982?text=${encodeURIComponent(message)}`);
  });
  step(1, false);
  form.hidden = false;
  document.querySelector('[data-dmc-fallback]').hidden = true;

  const exit = document.querySelector('[data-dmc-exit]');
  if (exit && typeof exit.showModal === 'function' &&
      window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    let shown = false;
    try { shown = sessionStorage.getItem('koonafa-dmc-exit') === '1'; } catch {}
    document.addEventListener('mouseout', (event) => {
      if (shown || event.relatedTarget || event.clientY > 0 || form.contains(document.activeElement)) return;
      shown = true;
      try { sessionStorage.setItem('koonafa-dmc-exit', '1'); } catch {}
      exit.showModal();
    });
    exit.querySelector('[data-dmc-exit-continue]').addEventListener('click', () => {
      exit.close();
      purpose = 'priority rate check';
      step(1);
    });
  }
}

document.querySelectorAll('a[href^="https://wa.me/"]').forEach((link) => {
  link.addEventListener('click', () => track('dmc_whatsapp_click', {
    page_url: document.querySelector('link[rel="canonical"]')?.href || location.origin + location.pathname,
    primary_keyword: form?.elements.primary_keyword.value || '',
  }));
});

document.querySelectorAll('[data-dmc-tabs]').forEach((container) => {
  const tablist = container.querySelector('[role="tablist"]');
  const tabs = [...tablist.querySelectorAll('[role="tab"]')];
  function select(index, focus = false) {
    tabs.forEach((tab, i) => {
      tab.setAttribute('aria-selected', String(i === index));
      tab.tabIndex = i === index ? 0 : -1;
      const panel = document.getElementById(tab.getAttribute('aria-controls'));
      panel.hidden = i !== index;
      panel.setAttribute('role', 'tabpanel');
    });
    if (focus) tabs[index].focus();
  }
  tabs.forEach((tab, i) => tab.addEventListener('click', () => select(i)));
  tablist.addEventListener('keydown', (event) => {
    const i = tabs.indexOf(event.target);
    if (i < 0) return;
    const next = {ArrowLeft: (i - 1 + tabs.length) % tabs.length, ArrowRight: (i + 1) % tabs.length,
                  Home: 0, End: tabs.length - 1}[event.key];
    if (next === undefined) return;
    event.preventDefault();
    select(next, true);
  });
  select(0);
  tablist.hidden = false;
});
