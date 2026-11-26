const topbar = document.getElementById('topbar');
window.addEventListener('scroll', () => {
  if (topbar) topbar.classList.toggle('solid', window.scrollY > 16);
});

const buttons = document.querySelectorAll('.switch-btn');
const modePro = document.getElementById('mode-pro');
const modeDelivery = document.getElementById('mode-delivery');

buttons.forEach((btn) => {
  btn.addEventListener('click', () => {
    buttons.forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');

    const target = btn.dataset.target;
    modePro.classList.toggle('is-visible', target === 'pro');
    modeDelivery.classList.toggle('is-visible', target === 'delivery');
  });
});

function maskPhone(value) {
  const d = String(value || '').replace(/\D/g, '').slice(0, 11);
  if (d.length <= 2) return d;
  if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
  if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
  return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
}

const WA_NUMBER = '5569984195766';

const nomeEl = document.getElementById('clienteNome');
const telEl = document.getElementById('clienteTel');
const emailEl = document.getElementById('clienteEmail');
const bairroEl = document.getElementById('clienteBairro');
const tipoEl = document.getElementById('tipoPedido');
const msgEl = document.getElementById('pedidoMsg');
const preview = document.getElementById('previewOrder');
const wppLink = document.getElementById('wppDemoLink');

if (telEl) {
  telEl.addEventListener('input', () => {
    telEl.value = maskPhone(telEl.value);
    updatePreview();
  });
}

[nomeEl, emailEl, bairroEl, tipoEl, msgEl].forEach((el) => {
  if (el) el.addEventListener('input', updatePreview);
});

function updatePreview() {
  const nome = nomeEl?.value.trim() || 'Cliente não informado';
  const tel = telEl?.value.trim() || '—';
  const bairro = bairroEl?.value || 'Centro';
  const tipo = tipoEl?.value || 'Delivery';
  const msg = msgEl?.value.trim() || 'Quero 2 x-bacon e 1 batata grande.';

  if (preview) {
    preview.innerHTML = `
      <div class="preview-line"><span>Cliente</span><strong>${nome}</strong></div>
      <div class="preview-line"><span>Telefone</span><strong>${tel}</strong></div>
      <div class="preview-line"><span>Bairro</span><strong>${bairro}</strong></div>
      <div class="preview-line"><span>Tipo</span><strong>${tipo}</strong></div>
      <div class="preview-line total"><span>Status</span><strong>Entrando no painel via WhatsApp</strong></div>
    `;
  }

  if (wppLink) {
    const texto = encodeURIComponent(
      `Olá! Meu nome é ${nome}. Tenho interesse em um site profissional para minha lanchonete. Tipo de operação: ${tipo}. Bairro: ${bairro}. Observação: ${msg}`
    );
    wppLink.href = `https://wa.me/${WA_NUMBER}?text=${texto}`;
  }
}

updatePreview();
