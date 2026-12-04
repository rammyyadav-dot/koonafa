const form = document.querySelector('#cost-calculator')
const currency = new Intl.NumberFormat('en-AE', {
  style: 'currency', currency: 'AED', maximumFractionDigits: 0,
})

form.addEventListener('submit', (event) => {
  event.preventDefault()
  const data = new FormData(form)
  const amount = (name) => Number(data.get(name))
  const branch = amount('branch-monthly') * 12 + amount('branch-setup')
  const agency = amount('agency-monthly') * 12 + amount('agency-setup') +
    amount('revenue') * amount('commission') / 100
  const difference = branch - agency
  const result = difference === 0 ? 'Both scenarios cost the same.' :
    `${difference > 0 ? 'Representation' : 'Internal branch'} costs ${currency.format(Math.abs(difference))} less in this scenario.`
  form.querySelector('output').textContent =
    `Internal branch: ${currency.format(branch)}. Representation: ${currency.format(agency)}. ${result}`
})
