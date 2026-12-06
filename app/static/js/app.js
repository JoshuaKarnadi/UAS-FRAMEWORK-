document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.alert-close').forEach((btn) => {
    btn.addEventListener('click', () => {
      const alert = btn.closest('.alert');
      if (alert) alert.remove();
    });
  });

  document.querySelectorAll('form[data-confirm]').forEach((form) => {
    form.addEventListener('submit', (e) => {
      const msg = form.getAttribute('data-confirm') || 'Yakin ingin melanjutkan?';
      if (!window.confirm(msg)) {
        e.preventDefault();
      }
    });
  });

  document.querySelectorAll('[data-fill-email]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const emailInput = document.getElementById('email');
      const passInput = document.getElementById('password');
      if (emailInput) emailInput.value = btn.getAttribute('data-fill-email') || '';
      if (passInput) passInput.value = btn.getAttribute('data-fill-pass') || '';
    });
  });

  const customerSelect = document.getElementById('select-customer-rfm');
  const rfmPreview = document.getElementById('rfm-preview');
  if (customerSelect && rfmPreview) {
    const updatePreview = () => {
      const opt = customerSelect.options[customerSelect.selectedIndex];
      if (!opt || !opt.value) {
        rfmPreview.innerHTML = '<span style="color:var(--text-muted);font-size:13px;">Pilih pelanggan untuk menghitung nilai Recency, Frequency, dan Monetary dari riwayat transaksi.</span>';
        return;
      }
      const r = opt.getAttribute('data-r');
      const f = opt.getAttribute('data-f');
      const m = opt.getAttribute('data-m');
      rfmPreview.innerHTML = `
        <div style="display:flex;gap:20px;flex-wrap:wrap;font-size:13.5px;">
          <span><strong>Recency:</strong> ${r} hari</span>
          <span><strong>Frequency:</strong> ${f} transaksi</span>
          <span><strong>Monetary:</strong> &pound;${Number(m).toFixed(2)}</span>
        </div>
      `;
    };
    customerSelect.addEventListener('change', updatePreview);
    updatePreview();
  }
});
