(() => {
  const form = document.querySelector('[data-irp-form]');
  if (!form) return;
  const status = form.querySelector('[data-irp-status]');
  form.addEventListener('submit', event => {
    event.preventDefault();
    const required = Array.from(form.querySelectorAll('[required]'));
    const missing = required.filter(field => !field.value.trim());
    required.forEach(field => field.setAttribute('aria-invalid', String(!field.value.trim())));
    if (missing.length) {
      status.textContent = 'Please complete the highlighted fields.';
      missing[0].focus();
      return;
    }
    const data = new FormData(form);
    const list = name => data.getAll(name).join(', ') || 'Not specified';
    const message = [
      'Hi Koonafa Global, I would like to discuss ' + (form.dataset.package || 'the representation package') + ' (' + (form.dataset.price || 'pricing to be confirmed') + ').',
      'Name: ' + data.get('name'),
      'Role: ' + (data.get('role') || 'Not specified'),
      'Company: ' + data.get('company'),
      'Website: ' + (data.get('website') || 'Not specified'),
      'Email: ' + data.get('email'),
      'WhatsApp: ' + (data.get('phone') || 'Not specified'),
      'Business type: ' + data.get('type'),
      'Destination: ' + data.get('destination'),
      'Priority cities: ' + list('cities'),
      'Audience: ' + list('audience'),
      'Goal: ' + (data.get('goal') || 'Not specified'),
      'Page: ' + location.href
    ].join('\n');
    status.textContent = 'Opening your WhatsApp draft. Review it before sending.';
    location.href = 'https://wa.me/919172712982?text=' + encodeURIComponent(message);
  });
})();
