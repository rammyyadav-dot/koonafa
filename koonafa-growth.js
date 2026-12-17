(() => {
  document.querySelectorAll('[data-growth-enquiry]').forEach(form => {
    form.addEventListener('submit', event => {
      event.preventDefault();
      const data = new FormData(form);
      const message = ['Hi Koonafa Global, I would like to discuss ' + form.dataset.topic + '.',
        'Business: ' + data.get('business'), 'Email: ' + data.get('email'),
        'Market: ' + data.get('market'), 'Objective: ' + data.get('objective'),
        'Page: ' + location.href].join('\n');
      location.href = 'https://wa.me/919172712982?text=' + encodeURIComponent(message);
    });
  });
  const calculator = document.getElementById('growth-budget');
  if (calculator) calculator.addEventListener('submit', event => {
    event.preventDefault();
    const data = new FormData(calculator);
    const monthly = Number(data.get('revenue')) * Number(data.get('ratio')) / 1200;
    document.getElementById('growth-budget-result').textContent =
      monthly.toLocaleString(undefined, {minimumFractionDigits:2,maximumFractionDigits:2}) + ' per month (same currency)';
  });
})();
