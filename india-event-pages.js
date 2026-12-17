(() => {
  document.querySelectorAll('[data-event-enquiry]').forEach(form => {
    form.addEventListener('submit', event => {
      event.preventDefault();
      const data = new FormData(form);
      const msg = [
        'Hi Koonafa Global, I would like an India event proposal.',
        'Service: ' + form.dataset.service,
        'City: ' + form.dataset.city,
        'Date or time window: ' + data.get('dates'),
        'Guest count: ' + data.get('guests'),
        'Requirements: ' + data.get('brief'),
        'Page: ' + location.href
      ].join('\n');
      location.href = 'https://wa.me/919172712982?text=' + encodeURIComponent(msg);
    });
  });
  const filter = document.querySelector('[data-event-filter]');
  if (!filter) return;
  const search = filter.querySelector('input'), type = filter.querySelector('select');
  const cards = Array.from(document.querySelectorAll('[data-event-card]'));
  const status = document.querySelector('[data-event-count]');
  function update() {
    const term = search.value.toLowerCase().trim();
    let n = 0;
    cards.forEach(card => {
      const visible = (!term || card.dataset.search.toLowerCase().includes(term)) &&
        (!type.value || card.dataset.group.split('|').includes(type.value));
      card.hidden = !visible;
      // Carry the chosen event service into the next destination collection.
      if (location.pathname.replace(/\/$/, '') === '/india/events') {
        const link = card.querySelector('a');
        if (link) {
          const dest = new URL(link.href);
          if (type.value) {
            dest.searchParams.set('service', type.value);
            dest.hash = 'event-services';
          } else {
            dest.searchParams.delete('service');
            dest.hash = '';
          }
          link.href = dest.pathname + dest.search + dest.hash;
        }
      }
      if (visible) n++;
    });
    status.textContent = n + ' matching ' + (n === 1 ? 'option' : 'options');
  }
  const requested = new URLSearchParams(location.search).get('service');
  if (requested && Array.from(type.options).some(option => option.value === requested)) {
    type.value = requested;
  }
  search.addEventListener('input', update);
  type.addEventListener('change', update);
  update();
})();
