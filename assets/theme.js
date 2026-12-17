document.addEventListener('DOMContentLoaded', () => {
  const toggle = document.querySelector('[data-menu-toggle]');
  const nav = document.querySelector('[data-site-nav]');

  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const expanded = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!expanded));
      nav.classList.toggle('is-open', !expanded);
    });
  }

  document.querySelectorAll('[data-variant-select]').forEach((select) => {
    select.addEventListener('change', () => {
      const option = select.selectedOptions[0];
      const price = document.querySelector('[data-product-price]');
      const submit = document.querySelector('[data-product-submit]');
      if (price && option?.dataset.price) price.textContent = option.dataset.price;
      if (submit && option) {
        submit.disabled = option.dataset.available !== 'true';
        submit.textContent = submit.disabled ? 'Sold out' : 'Add to bag';
      }
    });
  });

  document.querySelectorAll('[data-sort-select]').forEach((select) => {
    select.addEventListener('change', () => {
      const form = select.form;
      if (form) form.requestSubmit();
    });
  });

  document.querySelectorAll('[data-mobile-facets-toggle]').forEach((button) => {
    button.addEventListener('click', () => {
      const expanded = button.getAttribute('aria-expanded') === 'true';
      const panel = document.getElementById(button.getAttribute('aria-controls'));
      button.setAttribute('aria-expanded', String(!expanded));
      panel?.closest('.catalog-layout')?.classList.toggle('is-facets-open', !expanded);
      if (!expanded) panel?.querySelector('input:not(:disabled)')?.focus();
    });
  });
});
