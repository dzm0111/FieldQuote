const form = document.querySelector('#quote-form');
if (form) {
  const rates = JSON.parse(form.dataset.rates);
  const hours = document.querySelector('#hours');
  const materials = document.querySelector('#materials');
  const service = document.querySelector('#service');
  const preview = document.querySelector('#preview-total');
  const validation = document.querySelector('#validation');
  function valid() {
    return hours.value !== '' && materials.value !== '' && hours.checkValidity() && materials.checkValidity() && Number.isFinite(Number(hours.value)) && Number.isFinite(Number(materials.value));
  }
  function refresh() {
    preview.textContent = valid() ? new Intl.NumberFormat('en-US', {style:'currency',currency:'USD'}).format(rates[service.value]*Number(hours.value)+1.15*Number(materials.value)+25) : '—';
    validation.textContent = valid() ? '' : 'Enter valid hours and material costs.';
  }
  form.addEventListener('input', refresh);
  form.addEventListener('submit', event => {
    if (!valid() || !form.elements.customer.value.trim()) {
      event.preventDefault();
      validation.textContent = 'Enter a customer name and valid costs before saving.';
    }
  });
  refresh();
}
