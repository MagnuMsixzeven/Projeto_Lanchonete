const LANCHONETE_STORAGE_KEY = 'lanchonete_pro_demo_data_v1';
const LANCHONETE_SESSION_KEY = 'lanchonete_pro_demo_session_v1';

function createDefaultDemoData() {
  return {
    users: [
      { username: 'funcionario', password: '1234', role: 'funcionario', name: 'Atendente Demo' },
      { username: 'cozinha', password: '1234', role: 'cozinha', name: 'Cozinha Demo' },
      { username: 'caixa', password: '1234', role: 'caixa', name: 'Caixa Demo' },
      { username: 'gerencia', password: '1234', role: 'gerencia', name: 'Gerencia Demo' }
    ],
    menu: [
      { id: 1, name: 'X-Bacon', price: 28, available: true },
      { id: 2, name: 'Batata Grande', price: 18, available: true },
      { id: 3, name: 'Hot Dog Especial', price: 20, available: true },
      { id: 4, name: 'Refrigerante 2L', price: 14, available: true }
    ],
    tables: [
      { id: 1, status: 'livre', items: [], total: 0 },
      { id: 2, status: 'ocupada', items: [{ name: '2 X-Bacon', price: 56 }, { name: '1 Refri 2L', price: 14 }], total: 70 },
      { id: 3, status: 'pagando', items: [{ name: 'Combo familia', price: 87 }], total: 87 },
      { id: 4, status: 'ocupada', items: [{ name: '3 Hot Dogs', price: 60 }], total: 60 },
      { id: 5, status: 'livre', items: [], total: 0 },
      { id: 6, status: 'ocupada', items: [{ name: '2 Batatas', price: 36 }], total: 36 },
      { id: 7, status: 'livre', items: [], total: 0 },
      { id: 8, status: 'livre', items: [], total: 0 }
    ],
    deliveryOrders: [
      { id: 301, client: 'Ana Paula', phone: '(69) 99911-2233', bairro: 'Centro', items: '2 X-Bacon + 1 Refri 2L', subtotal: 70, fee: 6, total: 76, status: 'Preparando' },
      { id: 302, client: 'Lucas', phone: '(69) 99944-8899', bairro: 'Flodoaldo', items: '1 Hot Dog Especial + 1 Batata', subtotal: 38, fee: 8, total: 46, status: 'Saiu para entrega' }
    ],
    kitchenOrders: [
      { id: 'K001', source: 'Mesa 02', items: '2x X-Bacon, 1x Refri 2L', status: 'Preparando', time: '14:28', priority: 'normal' },
      { id: 'K002', source: 'Delivery #301', items: '2x X-Bacon, 1x Refri 2L', status: 'Aguardando', time: '14:31', priority: 'normal' },
      { id: 'K003', source: 'Mesa 04', items: '3x Hot Dogs', status: 'Pronto', time: '14:20', priority: 'normal' }
    ],
    deliveryZones: [
      { name: 'Centro', fee: 6 },
      { name: 'Flodoaldo', fee: 8 },
      { name: 'Cohab', fee: 10 },
      { name: 'Nova Porto Velho', fee: 12 }
    ],
    logs: [
      { text: 'Mesa 3 aguardando pagamento no caixa.', time: 'Agora' },
      { text: 'Novo pedido delivery enviado para a cozinha.', time: '2 min atras' },
      { text: 'Mesa 5 liberada para novos clientes.', time: '5 min atras' }
    ]
  };
}

function getDemoData() {
  const saved = localStorage.getItem(LANCHONETE_STORAGE_KEY);
  if (saved) {
    try { return JSON.parse(saved); } catch (e) {}
  }
  const initial = createDefaultDemoData();
  saveDemoData(initial);
  return initial;
}

function saveDemoData(data) {
  localStorage.setItem(LANCHONETE_STORAGE_KEY, JSON.stringify(data));
}

function getSession() {
  const saved = localStorage.getItem(LANCHONETE_SESSION_KEY);
  if (!saved) return null;
  try { return JSON.parse(saved); } catch (e) { return null; }
}

function setSession(session) {
  localStorage.setItem(LANCHONETE_SESSION_KEY, JSON.stringify(session));
}

function logoutDemo() {
  localStorage.removeItem(LANCHONETE_SESSION_KEY);
  window.location.href = 'login.html';
}

function maskPhone(value) {
  const d = String(value || '').replace(/\D/g, '').slice(0, 11);
  if (d.length <= 2) return d;
  if (d.length <= 6) return `(${d.slice(0, 2)}) ${d.slice(2)}`;
  if (d.length <= 10) return `(${d.slice(0, 2)}) ${d.slice(2, 6)}-${d.slice(6)}`;
  return `(${d.slice(0, 2)}) ${d.slice(2, 7)}-${d.slice(7)}`;
}

function currencyBRL(value) {
  return Number(value || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}

function addLog(text) {
  const data = getDemoData();
  data.logs.unshift({ text, time: new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }) });
  data.logs = data.logs.slice(0, 12);
  saveDemoData(data);
}

function feeByNeighborhood(bairro) {
  const data = getDemoData();
  const zones = data.deliveryZones || [];
  const zone = zones.find((z) => z.name === bairro);
  if (zone) return zone.fee;
  const fallback = { 'Centro': 6, 'Flodoaldo': 8, 'Cohab': 10, 'Nova Porto Velho': 12 };
  return fallback[bairro] || 8;
}

let selectedTableId = null;
let activeSession = null;

function initLoginPage() {
  if (getSession()) {
    window.location.href = 'sistema.html';
    return;
  }
  getDemoData();

  const form = document.getElementById('loginForm');
  const userInput = document.getElementById('loginUser');
  const passInput = document.getElementById('loginPass');
  const errorBox = document.getElementById('loginError');

  document.querySelectorAll('.demo-user').forEach((btn) => {
    btn.addEventListener('click', () => {
      userInput.value = btn.dataset.user;
      passInput.value = btn.dataset.pass;
    });
  });

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const data = getDemoData();
    const user = data.users.find((item) => item.username === userInput.value.trim().toLowerCase() && item.password === passInput.value.trim());
    if (!user) {
      errorBox.textContent = 'Usuário ou senha inválidos. Use um dos perfis de teste.';
      errorBox.classList.add('show');
      return;
    }
    setSession({ username: user.username, role: user.role, name: user.name });
    window.location.href = 'sistema.html';
  });
}

function initSystemPage() {
  const session = getSession();
  if (!session) {
    window.location.href = 'login.html';
    return;
  }
  activeSession = session;

  document.getElementById('sessionRoleLabel').textContent = session.role.toUpperCase();
  document.getElementById('sessionUserLabel').textContent = session.name;
  document.getElementById('logoutBtn').addEventListener('click', logoutDemo);

  document.querySelectorAll('.sys-nav-btn').forEach((btn) => {
    const roleNeeded = btn.dataset.role;
    if (roleNeeded === 'caixa' && !['caixa', 'gerencia'].includes(session.role)) btn.style.display = 'none';
    if (roleNeeded === 'gerencia' && session.role !== 'gerencia') btn.style.display = 'none';
    if (session.role === 'cozinha') {
      const sec = btn.dataset.section;
      if (!['overview', 'cozinha'].includes(sec)) btn.style.display = 'none';
    }

    btn.addEventListener('click', () => {
      if (btn.style.display === 'none') return;
      showSection(btn.dataset.section);
    });
  });

  document.querySelectorAll('.quick-btn').forEach((btn) => {
    if (btn.dataset.jump === 'caixa' && !['caixa', 'gerencia'].includes(session.role)) {
      btn.style.display = 'none';
    }
    if (session.role === 'cozinha' && !['overview', 'cozinha'].includes(btn.dataset.jump)) {
      btn.style.display = 'none';
    }
    btn.addEventListener('click', () => showSection(btn.dataset.jump));
  });

  document.getElementById('mesaForm').addEventListener('submit', handleMesaSubmit);
  document.getElementById('deliveryForm').addEventListener('submit', handleDeliverySubmit);

  const addEmployeeForm = document.getElementById('addEmployeeForm');
  if (addEmployeeForm) addEmployeeForm.addEventListener('submit', handleAddEmployee);

  const deliveryZoneForm = document.getElementById('deliveryZoneForm');
  if (deliveryZoneForm) deliveryZoneForm.addEventListener('submit', handleDeliveryZoneSubmit);

  const deliveryAdminPanel = document.getElementById('deliveryAdminPanel');
  if (deliveryAdminPanel && session.role === 'gerencia') {
    deliveryAdminPanel.style.display = '';
  }

  const deliveryTel = document.getElementById('deliveryTelefone');
  if (deliveryTel) {
    deliveryTel.addEventListener('input', () => {
      deliveryTel.value = maskPhone(deliveryTel.value);
    });
  }

  document.querySelectorAll('.status-btn').forEach((btn) => {
    btn.addEventListener('click', () => updateTableStatus(btn.dataset.status));
  });

  document.body.addEventListener('click', (event) => {
    const orderAction = event.target.closest('[data-order-action]');
    if (orderAction) {
      updateDeliveryStatus(Number(orderAction.dataset.id), orderAction.dataset.orderAction);
    }

    const cashierAction = event.target.closest('[data-cash-action]');
    if (cashierAction) {
      handleCashierAction(cashierAction.dataset.type, Number(cashierAction.dataset.id));
    }

    const kitchenAction = event.target.closest('[data-kitchen-action]');
    if (kitchenAction) {
      handleKitchenAction(kitchenAction.dataset.id, kitchenAction.dataset.kitchenAction);
    }
  });

  renderSystem();
}

function showSection(section) {
  const session = activeSession || getSession();
  if (section === 'cozinha' && session?.role === 'cozinha') { /* always allowed */ }
  else if (section === 'mesas' && session?.role === 'cozinha') section = 'cozinha';
  else if (section === 'delivery' && session?.role === 'cozinha') section = 'cozinha';
  if (section === 'caixa' && !['caixa', 'gerencia'].includes(session?.role)) section = 'overview';
  if (section === 'gerencia' && session?.role !== 'gerencia') section = 'overview';

  const titles = {
    overview: ['Visão geral', 'Acompanhe salão, delivery, caixa e gestão em um único ambiente.'],
    mesas: ['Mesas e comandas', 'Veja quais mesas estão livres, ocupadas ou aguardando pagamento.'],
    cozinha: ['Cozinha', 'Acompanhe a fila de preparo dos pedidos vindos das mesas e delivery.'],
    delivery: ['Pedidos delivery', 'Cadastre e acompanhe os pedidos feitos por telefone ou WhatsApp.'],
    caixa: ['Caixa', 'Feche contas, libere mesas e finalize pedidos.'],
    gerencia: ['Funcionarios', 'Gerencie a equipe, perfis de acesso e cardapio do sistema.']
  };

  document.querySelectorAll('.sys-nav-btn').forEach((btn) => btn.classList.toggle('active', btn.dataset.section === section));
  document.querySelectorAll('.sys-section').forEach((sec) => sec.classList.toggle('is-visible', sec.id === `section-${section}`));

  document.getElementById('sectionTitle').textContent = titles[section][0];
  document.getElementById('sectionSubtitle').textContent = titles[section][1];
}

function renderSystem() {
  const data = getDemoData();
  renderOverview(data);
  renderTables(data);
  renderDelivery(data);
  renderKitchen(data);
  renderDeliveryAdmin(data);
  renderCashier(data);
  renderManagement(data);
}

function renderOverview(data) {
  const livres = data.tables.filter((m) => m.status === 'livre').length;
  const ocupadas = data.tables.filter((m) => m.status !== 'livre').length;
  const deliveries = data.deliveryOrders.filter((o) => o.status !== 'Entregue').length;
  const cozinhaPendentes = (data.kitchenOrders || []).filter((o) => o.status !== 'Entregue').length;
  const faturamento = data.tables.reduce((sum, mesa) => sum + Number(mesa.total || 0), 0) + data.deliveryOrders.reduce((sum, o) => sum + Number(o.total || 0), 0);

  document.getElementById('overviewCards').innerHTML = `
    <div class="overview-card"><strong>${livres}</strong><span>Mesas livres agora</span></div>
    <div class="overview-card"><strong>${ocupadas}</strong><span>Mesas em atendimento</span></div>
    <div class="overview-card"><strong>${cozinhaPendentes}</strong><span>Pedidos na cozinha</span></div>
    <div class="overview-card"><strong>${deliveries}</strong><span>Deliveries ativos</span></div>
    <div class="overview-card"><strong>${currencyBRL(faturamento)}</strong><span>Movimento total demo</span></div>
  `;

  document.getElementById('activityFeed').innerHTML = data.logs.map((log) => `
    <div class="list-item">
      <strong>${log.text}</strong>
      <small>${log.time}</small>
    </div>
  `).join('');
}

function renderTables(data) {
  const grid = document.getElementById('tableGrid');
  grid.innerHTML = data.tables.map((mesa) => `
    <button type="button" class="table-card ${selectedTableId === mesa.id ? 'active' : ''}" data-table-id="${mesa.id}">
      <strong>Mesa ${String(mesa.id).padStart(2, '0')}</strong>
      <span class="status ${mesa.status}">${mesa.status}</span>
      <small>Total: ${currencyBRL(mesa.total)}</small>
    </button>
  `).join('');

  grid.querySelectorAll('[data-table-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      selectedTableId = Number(btn.dataset.tableId);
      renderTables(getDemoData());
    });
  });

  const mesaField = document.getElementById('mesaSelecionada');
  const detail = document.getElementById('tableDetail');
  const selected = data.tables.find((mesa) => mesa.id === selectedTableId) || data.tables[0];
  if (!selectedTableId) selectedTableId = selected.id;

  mesaField.value = `Mesa ${String(selected.id).padStart(2, '0')}`;
  detail.innerHTML = `
    <strong>Status atual:</strong> ${selected.status.toUpperCase()}<br>
    <strong>Total:</strong> ${currencyBRL(selected.total)}
    <ul class="comanda-items">
      ${selected.items.length ? selected.items.map((item) => `<li><span>${item.name}</span><strong>${currencyBRL(item.price)}</strong></li>`).join('') : '<li><span>Nenhum item lançado ainda.</span><strong>—</strong></li>'}
    </ul>
  `;
}

function handleMesaSubmit(event) {
  event.preventDefault();
  const data = getDemoData();
  const mesa = data.tables.find((item) => item.id === selectedTableId);
  if (!mesa) return;

  const nome = document.getElementById('mesaItemNome').value.trim();
  const preco = Number(document.getElementById('mesaItemPreco').value || 0);
  const qtd = Number(document.getElementById('mesaItemQtd').value || 1);
  if (!nome || preco <= 0) return;

  mesa.items.push({ name: `${qtd}x ${nome}`, price: preco * qtd });
  mesa.total = mesa.items.reduce((sum, item) => sum + Number(item.price || 0), 0);
  if (mesa.status === 'livre') mesa.status = 'ocupada';

  data.kitchenOrders = data.kitchenOrders || [];
  data.kitchenOrders.unshift({
    id: 'K' + Date.now(),
    source: 'Mesa ' + String(mesa.id).padStart(2, '0'),
    items: qtd + 'x ' + nome,
    status: 'Aguardando',
    time: new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }),
    priority: 'normal'
  });

  saveDemoData(data);
  addLog(`Item lançado na Mesa ${mesa.id}: ${qtd}x ${nome}.`);
  event.target.reset();
  document.getElementById('mesaItemQtd').value = 1;
  renderSystem();
  showSection('mesas');
}

function updateTableStatus(status) {
  const data = getDemoData();
  const mesa = data.tables.find((item) => item.id === selectedTableId);
  if (!mesa) return;

  mesa.status = status;
  if (status === 'livre') {
    mesa.items = [];
    mesa.total = 0;
  }
  saveDemoData(data);
  addLog(`Mesa ${mesa.id} alterada para ${status}.`);
  renderSystem();
  showSection('mesas');
}

function handleDeliverySubmit(event) {
  event.preventDefault();
  const data = getDemoData();
  const client = document.getElementById('deliveryCliente').value.trim();
  const phone = document.getElementById('deliveryTelefone').value.trim();
  const bairro = document.getElementById('deliveryBairro').value;
  const subtotal = Number(document.getElementById('deliverySubtotal').value || 0);
  const items = document.getElementById('deliveryItens').value.trim();
  if (!client || !phone || subtotal <= 0 || !items) return;

  const fee = feeByNeighborhood(bairro);
  const total = subtotal + fee;
  const newOrder = {
    id: Date.now(),
    client,
    phone,
    bairro,
    items,
    subtotal,
    fee,
    total,
    status: 'Preparando'
  };
  data.deliveryOrders.unshift(newOrder);

  data.kitchenOrders = data.kitchenOrders || [];
  data.kitchenOrders.unshift({
    id: 'K' + Date.now(),
    source: 'Delivery #' + newOrder.id,
    items,
    status: 'Aguardando',
    time: new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }),
    priority: 'normal'
  });

  saveDemoData(data);
  addLog(`Novo delivery de ${client} lançado para ${bairro}.`);
  event.target.reset();
  renderSystem();
  showSection('delivery');
}

function renderDelivery(data) {
  const list = document.getElementById('deliveryList');
  list.innerHTML = data.deliveryOrders.map((order) => {
    const badgeClass = order.status === 'Entregue' ? 'entregue' : order.status === 'Saiu para entrega' ? 'saiu' : 'preparando';
    return `
      <div class="order-card">
        <div class="order-card-top">
          <div>
            <strong>#${order.id} · ${order.client}</strong>
            <small>${order.phone}</small>
          </div>
          <span class="badge ${badgeClass}">${order.status}</span>
        </div>
        <div class="meta-row">
          <span><i class="fa-solid fa-location-dot"></i> ${order.bairro}</span>
          <span><i class="fa-solid fa-receipt"></i> ${currencyBRL(order.total)}</span>
        </div>
        <div>${order.items}</div>
        <div class="card-actions">
          <button type="button" data-order-action="Preparando" data-id="${order.id}">Preparando</button>
          <button type="button" data-order-action="Saiu para entrega" data-id="${order.id}">Saiu para entrega</button>
          <button type="button" data-order-action="Entregue" data-id="${order.id}">Entregue</button>
        </div>
      </div>
    `;
  }).join('');
}

function updateDeliveryStatus(id, status) {
  const data = getDemoData();
  const order = data.deliveryOrders.find((item) => item.id === id);
  if (!order) return;
  order.status = status;
  saveDemoData(data);
  addLog(`Pedido #${id} atualizado para ${status}.`);
  renderSystem();
}

function renderCashier(data) {
  const list = document.getElementById('cashierList');
  const mesasPagar = data.tables.filter((mesa) => mesa.status === 'pagando' || mesa.status === 'ocupada');
  const deliveries = data.deliveryOrders.filter((order) => order.status !== 'Entregue');

  let html = '';
  mesasPagar.forEach((mesa) => {
    html += `
      <div class="order-card">
        <div class="order-card-top">
          <strong>Mesa ${String(mesa.id).padStart(2, '0')}</strong>
          <span class="badge aberto">${mesa.status}</span>
        </div>
        <div>Total atual: <strong>${currencyBRL(mesa.total)}</strong></div>
        <div class="card-actions">
          <button type="button" data-cash-action="close-table" data-type="table" data-id="${mesa.id}">Fechar conta e liberar mesa</button>
        </div>
      </div>
    `;
  });

  deliveries.forEach((order) => {
    html += `
      <div class="order-card">
        <div class="order-card-top">
          <strong>Pedido #${order.id} · ${order.client}</strong>
          <span class="badge ${order.status === 'Saiu para entrega' ? 'saiu' : 'preparando'}">${order.status}</span>
        </div>
        <div>Total: <strong>${currencyBRL(order.total)}</strong></div>
        <div class="card-actions">
          <button type="button" data-cash-action="close-delivery" data-type="delivery" data-id="${order.id}">Finalizar pagamento</button>
        </div>
      </div>
    `;
  });

  list.innerHTML = html || '<div class="detail-box">Nenhuma conta pendente no momento.</div>';
}

function handleCashierAction(type, id) {
  const data = getDemoData();
  let logText = '';

  if (type === 'table') {
    const mesa = data.tables.find((item) => item.id === id);
    if (!mesa) return;
    mesa.status = 'livre';
    mesa.items = [];
    mesa.total = 0;
    logText = `Mesa ${mesa.id} fechada no caixa e liberada.`;
  }
  if (type === 'delivery') {
    const order = data.deliveryOrders.find((item) => item.id === id);
    if (!order) return;
    order.status = 'Entregue';
    logText = `Pedido #${order.id} finalizado no caixa.`;
  }
  saveDemoData(data);
  if (logText) addLog(logText);
  renderSystem();
  showSection('caixa');
}

function renderManagement(data) {
  const faturamentoMesas = data.tables.reduce((sum, mesa) => sum + Number(mesa.total || 0), 0);
  const faturamentoDelivery = data.deliveryOrders.reduce((sum, order) => sum + Number(order.total || 0), 0);
  document.getElementById('managementCards').innerHTML = `
    <div class="overview-card"><strong>${data.users.length}</strong><span>Funcionarios ativos</span></div>
    <div class="overview-card"><strong>${currencyBRL(faturamentoMesas)}</strong><span>Total nas mesas</span></div>
    <div class="overview-card"><strong>${currencyBRL(faturamentoDelivery)}</strong><span>Total do delivery</span></div>
    <div class="overview-card"><strong>${data.menu.filter((item) => item.available).length}</strong><span>Itens ativos no cardapio</span></div>
  `;

  const roleLabels = { funcionario: 'Atendente', cozinha: 'Cozinha', caixa: 'Caixa', gerencia: 'Gerencia' };
  document.getElementById('userList').innerHTML = data.users.map((user) => `
    <div class="user-card">
      <div>
        <strong>${user.name}</strong>
        <small>${user.username} · login: ${user.username} / ${user.password}</small>
      </div>
      <span class="badge aberto">${roleLabels[user.role] || user.role}</span>
    </div>
  `).join('');

  document.getElementById('menuList').innerHTML = data.menu.map((item) => `
    <div class="menu-item">
      <div>
        <strong>${item.name}</strong>
        <small>${currencyBRL(item.price)}</small>
      </div>
      <span class="badge ${item.available ? 'entregue' : 'preparando'}">${item.available ? 'Disponivel' : 'Indisponivel'}</span>
    </div>
  `).join('');
}

document.addEventListener('DOMContentLoaded', () => {
  const page = document.body.dataset.page;
  if (page === 'login') initLoginPage();
  if (page === 'system') initSystemPage();
});

/* ── COZINHA ─────────────────────────────────────────────── */

function renderKitchen(data) {
  const board = document.getElementById('kitchenBoard');
  const doneList = document.getElementById('kitchenDoneList');
  if (!board) return;

  const statuses = ['Aguardando', 'Preparando', 'Pronto'];
  const activeOrders = (data.kitchenOrders || []).filter((o) => o.status !== 'Entregue');

  const colCfg = {
    Aguardando: { css: 'aguardando', icon: 'fa-hourglass-half' },
    Preparando:  { css: 'preparando',  icon: 'fa-fire'          },
    Pronto:      { css: 'pronto',      icon: 'fa-check-circle'  }
  };

  board.innerHTML = statuses.map((status) => {
    const cfg = colCfg[status];
    const tickets = activeOrders.filter((o) => o.status === status);
    return `
      <div class="kitchen-col">
        <div class="kitchen-col-head ${cfg.css}">
          <i class="fa-solid ${cfg.icon}"></i> ${status}
          <span class="kitchen-count">${tickets.length}</span>
        </div>
        ${tickets.length === 0
          ? '<div class="detail-box" style="min-height:80px;display:flex;align-items:center;justify-content:center;font-size:.84rem;color:var(--txt3)">Nenhum pedido</div>'
          : tickets.map((t) => `
            <div class="kitchen-ticket ${cfg.css}${t.priority === 'urgente' ? ' urgente' : ''}">
              <div class="ticket-source">${t.source}${t.priority === 'urgente' ? ' <span class="ticket-urgent-badge">URGENTE</span>' : ''}</div>
              <div class="ticket-items">${t.items}</div>
              <div class="ticket-meta">
                <span><i class="fa-regular fa-clock"></i> ${t.time}</span>
              </div>
              <div class="card-actions">
                ${status === 'Aguardando' ? `<button type="button" data-kitchen-action="advance" data-id="${t.id}"><i class="fa-solid fa-fire"></i> Iniciar preparo</button>` : ''}
                ${status === 'Preparando' ? `<button type="button" data-kitchen-action="advance" data-id="${t.id}"><i class="fa-solid fa-check"></i> Marcar pronto</button>` : ''}
                ${status === 'Pronto' ? `<button type="button" data-kitchen-action="deliver" data-id="${t.id}"><i class="fa-solid fa-paper-plane"></i> Entregue</button>` : ''}
                <button type="button" data-kitchen-action="urgente" data-id="${t.id}" style="${t.priority === 'urgente' ? 'color:#ef4444;border-color:rgba(239,68,68,.3)' : ''}"><i class="fa-solid fa-bolt"></i> ${t.priority === 'urgente' ? 'Remover urgencia' : 'Urgente'}</button>
              </div>
            </div>
          `).join('')}
      </div>
    `;
  }).join('');

  if (doneList) {
    const done = (data.kitchenOrders || []).filter((o) => o.status === 'Entregue').slice(0, 6);
    doneList.innerHTML = done.length
      ? done.map((o) => `
        <div class="list-item">
          <strong>${o.source} — ${o.items}</strong>
          <small>Entregue as ${o.time}</small>
        </div>
      `).join('')
      : '<div class="detail-box" style="min-height:60px;display:flex;align-items:center;justify-content:center;color:var(--txt3)">Nenhum pedido entregue ainda.</div>';
  }
}

function handleKitchenAction(id, action) {
  const data = getDemoData();
  const order = (data.kitchenOrders || []).find((o) => o.id === id);
  if (!order) return;

  if (action === 'advance') {
    order.status = order.status === 'Aguardando' ? 'Preparando' : 'Pronto';
    addLog(`Cozinha: ${order.source} marcado como ${order.status}.`);
  } else if (action === 'deliver') {
    order.status = 'Entregue';
    addLog(`Cozinha: ${order.source} entregue.`);
  } else if (action === 'urgente') {
    order.priority = order.priority === 'urgente' ? 'normal' : 'urgente';
  }

  saveDemoData(data);
  renderSystem();
  showSection('cozinha');
}

/* ── FUNCIONARIOS ────────────────────────────────────────── */

function handleAddEmployee(event) {
  event.preventDefault();
  const data = getDemoData();
  const name = document.getElementById('empName').value.trim();
  const username = document.getElementById('empUser').value.trim().toLowerCase();
  const password = document.getElementById('empPass').value.trim();
  const role = document.getElementById('empRole').value;

  if (!name || !username || !password) return;

  if (data.users.find((u) => u.username === username)) {
    alert('Usuario ja existe. Escolha outro nome de login.');
    return;
  }

  data.users.push({ username, password, role, name });
  saveDemoData(data);
  addLog(`Funcionario ${name} (${role}) adicionado ao sistema.`);
  event.target.reset();
  renderSystem();
}

/* ── DELIVERY ADMIN ──────────────────────────────────────── */

function renderDeliveryAdmin(data) {
  const zoneList = document.getElementById('deliveryZoneList');
  const bairroSelect = document.getElementById('deliveryBairro');
  if (!zoneList) return;

  const zones = data.deliveryZones || [
    { name: 'Centro', fee: 6 },
    { name: 'Flodoaldo', fee: 8 },
    { name: 'Cohab', fee: 10 },
    { name: 'Nova Porto Velho', fee: 12 }
  ];

  zoneList.innerHTML = zones.map((z) => `
    <div class="tip-item">
      <strong>${z.name}</strong>
      <span>Taxa R$ ${Number(z.fee).toFixed(2).replace('.', ',')}</span>
    </div>
  `).join('');

  if (bairroSelect) {
    bairroSelect.innerHTML = zones.map((z) => `<option value="${z.name}">${z.name}</option>`).join('');
  }
}

function handleDeliveryZoneSubmit(event) {
  event.preventDefault();
  const data = getDemoData();
  const name = document.getElementById('zoneName').value.trim();
  const fee = Number(document.getElementById('zoneFee').value || 0);
  if (!name || fee <= 0) return;

  data.deliveryZones = data.deliveryZones || [];
  const existing = data.deliveryZones.find((z) => z.name.toLowerCase() === name.toLowerCase());
  if (existing) {
    existing.fee = fee;
  } else {
    data.deliveryZones.push({ name, fee });
  }

  saveDemoData(data);
  addLog(`Zona de delivery atualizada: ${name} — R$ ${fee.toFixed(2)}.`);
  event.target.reset();
  renderSystem();
  showSection('delivery');
}
