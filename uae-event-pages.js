(() => {
  document.querySelectorAll('[data-event-enquiry]').forEach(form => {
    form.addEventListener('submit', event => {
      event.preventDefault();
      const data = new FormData(form);
      const msg = [
        'Hi Koonafa Global, I would like an UAE event proposal.',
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
      if (location.pathname.replace(/\/$/, '') === '/global/UAE/events') {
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

(() => {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('[data-uae-carousel]').forEach(section => {
    const track = section.querySelector('.kg-uae-track');
    const previous = section.querySelector('[data-prev]'), next = section.querySelector('[data-next]'), pause = section.querySelector('[data-pause]');
    let paused = reduced.matches; let hover = false; let focus = false; let timer;
    const atStart = () => track.scrollLeft <= 2;
    const atEnd = () => track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;
    const step = (direction, manual = true) => {
      const card = track.firstElementChild;
      if (manual) { paused = true; sync(); }
      if (direction > 0 && atEnd()) track.scrollTo({left:0,behavior:reduced.matches?'auto':'smooth'});
      else if(direction < 0 && atStart()) track.scrollTo({left:track.scrollWidth,behavior:reduced.matches?'auto':'smooth'});
      else track.scrollBy({left:direction*(card.getBoundingClientRect().width + parseFloat(getComputedStyle(track).gap)),behavior:reduced.matches?'auto':'smooth'});
    };
    const sync = () => {
      clearInterval(timer);
      pause.textContent = paused ? 'Resume autoplay' : 'Pause autoplay';
      track.setAttribute('aria-live',paused || hover || focus ? 'polite' : 'off');
      if(!paused && !hover && !focus && !document.hidden && !reduced.matches) timer=setInterval(()=>step(1,false),5500);
    };
    previous.addEventListener('click',()=>step(-1));
    next.addEventListener('click',()=>step(1));
    pause.addEventListener('click',()=>{paused=!paused;sync();});
    section.addEventListener('mouseenter',()=>{hover=true;sync();});
    section.addEventListener('mouseleave',()=>{hover=false;sync();});
    section.addEventListener('focusin',()=>{focus=true;sync();});
    section.addEventListener('focusout',e=>{if(!section.contains(e.relatedTarget)){focus=false;sync();}});
    reduced.addEventListener('change',()=>{if(reduced.matches)paused=true;sync();});
    document.addEventListener('visibilitychange',sync);
    sync();
  });
})();
