(() => {
  const search = document.querySelector('#filter');
  if (search) {
    const sections = document.querySelectorAll('.content section');
    search.addEventListener('input', () => {
      const terms = search.value.toLowerCase().trim().split(/\s+/);
      let count = 0;
      for (const section of sections) {
        const group = section.querySelector('h2').textContent;
        let matches = 0;
        for (const link of section.querySelectorAll('.cards a')) {
          const text = (group + ' ' + link.textContent + ' ' + link.pathname.replaceAll('-', ' ')).toLowerCase();
          link.hidden = !terms.every(term => text.includes(term));
          if (!link.hidden) matches++;
        }
        section.hidden = !matches;
        count += matches;
      }
      document.querySelector('#total').textContent = count ? count + (count === 1 ? ' topic' : ' topics') : 'No matches. Try a shorter search.';
    });
    return;
  }
  const topic = document.querySelector('h1').textContent;
  const fields = Array.from(document.querySelectorAll('.worksheet input'));
  const [chat, email] = document.querySelectorAll('#brief a');
  function updateBrief() {
    const lines = fields.filter(field => field.value.trim()).map(field =>
      field.closest('label').textContent.trim() + ' — ' + field.value.trim());
    const body = encodeURIComponent(['Hello Koonafa,', 'I would like to discuss ' + topic + '.', ...lines, location.origin + location.pathname].join('\n'));
    chat.href = 'https://wa.me/919172712982?text=' + body;
    email.href = 'mailto:Hello@koonafa.com?subject=' + encodeURIComponent(topic) + '&body=' + body;
  }
  fields.forEach(field => field.addEventListener('input', updateBrief));
  updateBrief();
})();
