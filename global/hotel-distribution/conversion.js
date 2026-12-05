const calculator = document.querySelector('#commission-calculator');
const audit = document.querySelector('#audit-form');

if (calculator) {
  const result = calculator.querySelector('output');
  const format = (amount) => new Intl.NumberFormat('en-IN', {
    style: 'currency', currency: calculator.elements.currency.value,
    maximumFractionDigits: 2
  }).format(amount);

  calculator.addEventListener('submit', (event) => {
    event.preventDefault();
    const revenue = calculator.elements.revenue.valueAsNumber;
    const commission = calculator.elements.commission.valueAsNumber;
    const fee = calculator.elements.fee.valueAsNumber;
    const share = calculator.elements.share.valueAsNumber;
    result.textContent =
      `Estimated OTA commission: ${format(revenue * commission / 100)} per month. ` +
      `Fixed retainer: ${format(fee)}. Revenue-share fee: ${format(revenue * share / 100)}. ` +
      (share ? `The two advisory fees are equal at ${format(fee * 100 / share)} in monthly revenue.` :
        'At a 0% share, the revenue-share fee is zero at every revenue level.');
  });
  calculator.addEventListener('input', () => { result.textContent = ''; });
  calculator.hidden = false;
}

if (audit) {
  const fallback = document.querySelector('#audit-fallback');
  audit.addEventListener('submit', (event) => {
    event.preventDefault();
    const values = new FormData(audit);
    const brief = [
      'Hello Koonafa Global, I would like an initial hotel OTA audit.',
      `Property: ${values.get('property').trim()}`,
      `Market: ${values.get('market').trim()}`,
      `Priority: ${values.get('priority')}`,
    ].join('\n');
    window.location.assign(`https://wa.me/919172712982?text=${encodeURIComponent(brief)}`);
  });
  audit.hidden = false;
  fallback.hidden = true;
}
