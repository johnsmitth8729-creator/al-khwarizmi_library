// Auto-dismiss flash messages after 5s
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity .4s ease, transform .4s ease';
      el.style.opacity = '0';
      el.style.transform = 'translateY(-6px)';
      setTimeout(() => el.remove(), 450);
    }, 5000);
  });

  // Live-search debounce on library page
  const filterForm = document.querySelector('.filters');
  if (filterForm) {
    const input = filterForm.querySelector('input[name="q"]');
    if (input) {
      let t;
      input.addEventListener('input', () => {
        clearTimeout(t);
        t = setTimeout(() => filterForm.submit(), 600);
      });
    }
  }
});
