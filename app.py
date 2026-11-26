import os, sqlite3, hashlib, json
from datetime import datetime, timedelta, date
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, jsonify, g)
from algorithms import busca_linear, busca_binaria_por_codigo, ordenacao_por_selecao, selecao_top, criar_fila_entregas

app = Flask(__name__)
app.secret_key = os.environ.get('RS_SECRET', 'sabor-artesanal-dev-secret-2025')

DB_PATH = os.path.join(os.path.dirname(__file__), 'restaurante.db')

# ── DB helpers ─────────────────────────────────────────────────────────────────
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(e=None):
    db = g.pop('db', None)
    if db: db.close()

def query(sql, args=(), one=False, commit=False):
    db = get_db()
    cur = db.execute(sql, args)
    if commit:
        db.commit()
        return cur.lastrowid
    return cur.fetchone() if one else cur.fetchall()

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def fmt_brl(v):
    try:
        return f"{float(v):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    except:
        return '0,00'

def _cfg():
    try:
        return {r['chave']: r['valor'] for r in query("SELECT chave,valor FROM configuracoes")}
    except:
        return {}

# ── Auth decorators ────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def deco(*a, **kw):
        if 'uid' not in session:
            flash('Faca login para continuar.', 'warning')
            return redirect(url_for('login'))
        return f(*a, **kw)
    return deco

def admin_required(f):
    @wraps(f)
    def deco(*a, **kw):
        if session.get('role') not in ('admin', 'gerente'):
            flash('Acesso restrito a administradores.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*a, **kw)
    return deco

def operacional_required(f):
    """Bloqueia role 'cozinha' de acessar modulos operacionais (mesas, pedidos, clientes)."""
    @wraps(f)
    def deco(*a, **kw):
        if session.get('role') == 'cozinha':
            flash('Seu acesso e restrito ao modulo de cozinha.', 'warning')
            return redirect(url_for('cozinha'))
        return f(*a, **kw)
    return deco

# ── Context processor ─────────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    if 'uid' not in session:
        return {'cfg': {}, 'pedidos_abertos_count': 0, 'cozinha_pendentes': 0,
                'delivery_pendentes': 0, 'fmt_brl': fmt_brl}
    try:
        cfg = _cfg()
        pedidos_abertos = query(
            "SELECT COUNT(*) c FROM pedidos WHERE status NOT IN ('Fechado','Cancelado')",
            one=True)['c']
        cozinha_pend = query(
            "SELECT COUNT(*) c FROM pedido_itens WHERE status_cozinha IN ('Aguardando','Preparando')",
            one=True)['c']
        delivery_pend = query(
            "SELECT COUNT(*) c FROM pedidos WHERE tipo='delivery' AND status NOT IN ('Fechado','Cancelado','Entregue')",
            one=True)['c']
        return {
            'cfg': cfg,
            'pedidos_abertos_count': int(pedidos_abertos or 0),
            'cozinha_pendentes': int(cozinha_pend or 0),
            'delivery_pendentes': int(delivery_pend or 0),
            'fmt_brl': fmt_brl
        }
    except:
        return {'cfg': {}, 'pedidos_abertos_count': 0, 'cozinha_pendentes': 0,
                'delivery_pendentes': 0, 'fmt_brl': fmt_brl}

# ── DB Init ────────────────────────────────────────────────────────────────────
def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            usuario TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            role TEXT DEFAULT 'funcionario',
            ativo INTEGER DEFAULT 1,
            criado_em TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS funcionarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            cargo TEXT,
            usuario_id INTEGER REFERENCES usuarios(id),
            ativo INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            email TEXT,
            bairro TEXT,
            obs TEXT,
            total_gasto REAL DEFAULT 0,
            criado_em TEXT DEFAULT (date('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            ordem INTEGER DEFAULT 0,
            ativo INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS cardapio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria_id INTEGER REFERENCES categorias(id),
            nome TEXT NOT NULL,
            descricao TEXT,
            preco REAL DEFAULT 0,
            disponivel INTEGER DEFAULT 1,
            destaque INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS mesas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero INTEGER UNIQUE NOT NULL,
            capacidade INTEGER DEFAULT 4,
            status TEXT DEFAULT 'livre',
            area TEXT DEFAULT 'Salao'
        );
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL DEFAULT 'mesa',
            mesa_id INTEGER REFERENCES mesas(id),
            cliente_id INTEGER REFERENCES clientes(id),
            funcionario_id INTEGER REFERENCES funcionarios(id),
            status TEXT DEFAULT 'Aberto',
            total REAL DEFAULT 0,
            obs TEXT,
            endereco_entrega TEXT,
            taxa_entrega REAL DEFAULT 0,
            criado_em TEXT DEFAULT (datetime('now','localtime')),
            fechado_em TEXT
        );
        CREATE TABLE IF NOT EXISTS pedido_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER REFERENCES pedidos(id) ON DELETE CASCADE,
            cardapio_id INTEGER REFERENCES cardapio(id),
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            qtd INTEGER DEFAULT 1,
            obs TEXT,
            status_cozinha TEXT DEFAULT 'Aguardando'
        );
        CREATE TABLE IF NOT EXISTS caixa_movimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            descricao TEXT,
            valor REAL NOT NULL,
            pedido_id INTEGER,
            usuario_id INTEGER,
            criado_em TEXT DEFAULT (datetime('now','localtime'))
        );
        CREATE TABLE IF NOT EXISTS configuracoes (
            chave TEXT PRIMARY KEY,
            valor TEXT
        );
        CREATE TABLE IF NOT EXISTS contratos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT,
            conteudo TEXT,
            valor_setup REAL DEFAULT 800,
            valor_mensal REAL DEFAULT 80,
            vencimento_mensal TEXT,
            status TEXT DEFAULT 'Ativo',
            criado_em TEXT DEFAULT (date('now','localtime'))
        );
    """)

    seed_users = [
        ('Administrador', 'admin',     b'admin123',     'admin'),
        ('Gerente',       'gerente',    b'gerente123',   'gerente'),
        ('Cozinheiro',    'cozinha',    b'cozinha123',   'cozinha'),
        ('Atendente 1',   'atendente1', b'atendente123', 'funcionario'),
        ('Atendente 2',   'atendente2', b'atendente123', 'funcionario'),
    ]
    for nome, usuario, senha_b, role in seed_users:
        existe = db.execute("SELECT id FROM usuarios WHERE usuario=?", (usuario,)).fetchone()
        if not existe:
            db.execute(
                "INSERT INTO usuarios(nome,usuario,senha,role) VALUES(?,?,?,?)",
                (nome, usuario, hashlib.sha256(senha_b).hexdigest(), role)
            )
            if role in ('cozinha', 'funcionario'):
                db.execute(
                    "INSERT INTO funcionarios(nome,cargo,usuario_id) VALUES(?,?,(SELECT id FROM usuarios WHERE usuario=?))",
                    (nome, 'Cozinheiro' if role == 'cozinha' else 'Atendente', usuario)
                )

    defaults = {
        'nome_restaurante': 'Sabor Chique da Silva',
        'slogan': 'Sabor artesanal, feito na hora',
        'telefone': '',
        'email': '',
        'endereco': '',
        'instagram': '',
        'contrato_vencimento': (date.today() + timedelta(days=30)).isoformat()
    }
    for k, v in defaults.items():
        db.execute("INSERT OR IGNORE INTO configuracoes(chave,valor) VALUES(?,?)", (k, v))

    mesas_count = db.execute("SELECT COUNT(*) FROM mesas").fetchone()[0]
    if not mesas_count:
        for i in range(1, 13):
            area = 'Salao' if i <= 8 else 'Varanda'
            db.execute("INSERT INTO mesas(numero,capacidade,area) VALUES(?,?,?)", (i, 4, area))

    cats_count = db.execute("SELECT COUNT(*) FROM categorias").fetchone()[0]
    if not cats_count:
        for ordem, nome in enumerate(['Entradas', 'Pratos Principais', 'Grelhados', 'Massas', 'Sobremesas', 'Bebidas', 'Lanches Artesanais']):
            db.execute("INSERT INTO categorias(nome,ordem) VALUES(?,?)", (nome, ordem))

    items_count = db.execute("SELECT COUNT(*) FROM cardapio").fetchone()[0]
    if not items_count:
        items = [
            (1, 'Bruschetta Rustica',    'Pao artesanal, tomate cereja, manjericao fresco, azeite EVO', 28.00, 1, 1),
            (1, 'Bolinho de Bacalhau',   'Receita tradicional portuguesa, 6 unidades', 34.00, 1, 0),
            (1, 'Carpaccio de Filé',     'Filé mignon fatiado fino, rucula, parmesao, alcaparras', 48.00, 1, 0),
            (2, 'Risoto de Funghi',      'Arroz arborio, funghi secchi, parmesao 36 meses', 68.00, 1, 1),
            (2, 'Frango ao Limão Siciliano', 'Peito de frango grelhado, molho de limao, ervas finas', 58.00, 1, 0),
            (2, 'Picanha ao Ponto',      'Picanha nacional, farofa artesanal, vinagrete', 88.00, 1, 1),
            (3, 'File Mignon Grelhado',  'File mignon 300g, molho de ervas, aspargos grelhados', 95.00, 1, 1),
            (3, 'Salmao Grelhado',       'Postas de salmao, quinoa, legumes salteados', 78.00, 1, 0),
            (4, 'Massa ao Pesto',        'Massa fresca artesanal, pesto genovese, pinoli tostado', 52.00, 1, 0),
            (4, 'Pappardelle ao Ragu',   'Massa larga, ragu de cordeiro 6h, parmesao', 72.00, 1, 1),
            (5, 'Brownie com Sorvete',   'Brownie de chocolate 70%, sorvete de baunilha bourbon', 28.00, 1, 0),
            (5, 'Panna Cotta',           'Creme italiano, coulis de frutas vermelhas', 24.00, 1, 0),
            (6, 'Suco Natural 500ml',    'Laranja, abacaxi com hortela ou maracuja', 14.00, 1, 0),
            (6, 'Agua com Gas',          'Garrafa 500ml importada', 12.00, 1, 0),
            (6, 'Cerveja Artesanal',     'IPA regional gelada, lata 350ml', 18.00, 1, 0),
            (6, 'Vinho da Casa',         'Taca de vinho tinto ou branco selecionado', 22.00, 1, 1),
            (7, 'X-Artesanal',          'Hamburguer blend 180g, queijo coalho, bacon crispy, brioche', 48.00, 1, 1),
            (7, 'Veggie Burger',         'Hamburguer de grao-de-bico, homus, tomate seco, rucola', 42.00, 1, 0),
        ]
        for cat_id, nome, desc, preco, disp, dest in items:
            db.execute(
                "INSERT INTO cardapio(categoria_id,nome,descricao,preco,disponivel,destaque) VALUES(?,?,?,?,?,?)",
                (cat_id, nome, desc, preco, disp, dest)
            )

    # ── Migrations ────────────────────────────────────────────────────────────
    delivery_cols = [
        ('pedidos',  'entrega_nome TEXT'),
        ('pedidos',  'entrega_telefone TEXT'),
        ('pedidos',  'entrega_bairro TEXT'),
        ('pedidos',  'entrega_complemento TEXT'),
        ('pedidos',  'prioridade INTEGER DEFAULT 2'),
        ('cardapio', 'foto_url TEXT'),
    ]
    for tbl, col_def in delivery_cols:
        col_name = col_def.split()[0]
        existing = [r[1] for r in db.execute(f"PRAGMA table_info({tbl})").fetchall()]
        if col_name not in existing:
            db.execute(f"ALTER TABLE {tbl} ADD COLUMN {col_def}")

    db.commit()
    db.close()

# ── AUTH ───────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    cfg = _cfg()
    destaques = []
    categorias_pub = []
    try:
        destaques = query("""
            SELECT c.*, cat.nome cat_nome FROM cardapio c
            LEFT JOIN categorias cat ON cat.id=c.categoria_id
            WHERE c.disponivel=1 AND c.destaque=1 ORDER BY c.id LIMIT 9
        """)
        categorias_pub = query("""
            SELECT cat.*, COUNT(c.id) total FROM categorias cat
            LEFT JOIN cardapio c ON c.categoria_id=cat.id AND c.disponivel=1
            WHERE cat.ativo=1 GROUP BY cat.id HAVING total>0 ORDER BY cat.ordem
        """)
    except Exception:
        pass
    return render_template('landing.html', cfg=cfg, destaques=destaques,
                           categorias=categorias_pub, fmt_brl=fmt_brl)

@app.route('/cardapio-publico')
def cardapio_publico():
    cfg = _cfg()
    categorias_pub = query("SELECT * FROM categorias WHERE ativo=1 ORDER BY ordem, nome")
    itens = query("""
        SELECT c.*, cat.nome cat_nome FROM cardapio c
        LEFT JOIN categorias cat ON cat.id=c.categoria_id
        WHERE c.disponivel=1 ORDER BY c.categoria_id, c.nome
    """)
    return render_template('cardapio_publico.html', cfg=cfg, categorias=categorias_pub,
                           itens=itens, fmt_brl=fmt_brl)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'uid' in session:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        usuario = request.form.get('usuario', '').strip().lower()
        senha = hash_pw(request.form.get('senha', ''))
        user = query(
            "SELECT * FROM usuarios WHERE usuario=? AND senha=? AND ativo=1",
            (usuario, senha), one=True
        )
        if not user:
            flash('Usuario ou senha invalidos.', 'danger')
            return redirect(url_for('login'))
        session.clear()
        session['uid']  = user['id']
        session['nome'] = user['nome']
        session['role'] = user['role']
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ── DASHBOARD ─────────────────────────────────────────────────────────────────
@app.route('/admin/dashboard')
@login_required
def dashboard():
    # Cozinha vai direto ao painel de cozinha
    if session.get('role') == 'cozinha':
        return redirect(url_for('cozinha'))
    hoje = date.today().isoformat()
    mes  = date.today().strftime('%Y-%m')
    cfg  = _cfg()

    pedidos_hoje    = query("SELECT COUNT(*) c FROM pedidos WHERE criado_em LIKE ?", (hoje+'%',), one=True)['c']
    receita_hoje    = query("SELECT COALESCE(SUM(total),0) v FROM pedidos WHERE criado_em LIKE ? AND status='Fechado'", (hoje+'%',), one=True)['v']
    receita_mes     = query("SELECT COALESCE(SUM(total),0) v FROM pedidos WHERE criado_em LIKE ? AND status='Fechado'", (mes+'%',),  one=True)['v']
    pedidos_mes     = query("SELECT COUNT(*) c FROM pedidos WHERE criado_em LIKE ?", (mes+'%',), one=True)['c']
    total_clientes  = query("SELECT COUNT(*) c FROM clientes", one=True)['c']
    mesas_ocupadas  = query("SELECT COUNT(*) c FROM mesas WHERE status='ocupada'", one=True)['c']
    mesas_total     = query("SELECT COUNT(*) c FROM mesas", one=True)['c']
    itens_cozinha   = query("SELECT COUNT(*) c FROM pedido_itens WHERE status_cozinha IN ('Aguardando','Preparando')", one=True)['c']

    pedidos_recentes = query("""
        SELECT p.id, p.tipo, p.status, p.total, p.criado_em,
               COALESCE(c.nome,'—') cliente, COALESCE(CAST(m.numero AS TEXT),'—') mesa_num
        FROM pedidos p
        LEFT JOIN clientes c ON c.id=p.cliente_id
        LEFT JOIN mesas m ON m.id=p.mesa_id
        ORDER BY p.criado_em DESC LIMIT 8
    """)

    vencimento = cfg.get('contrato_vencimento', '')
    return render_template('dashboard.html',
        pedidos_hoje=pedidos_hoje,
        receita_hoje=fmt_brl(receita_hoje),
        receita_mes=fmt_brl(receita_mes),
        pedidos_mes=pedidos_mes,
        total_clientes=total_clientes,
        mesas_ocupadas=mesas_ocupadas,
        mesas_total=mesas_total,
        itens_cozinha=itens_cozinha,
        pedidos_recentes=pedidos_recentes,
        vencimento=vencimento,
        agora=datetime.now().strftime('%d/%m/%Y %H:%M')
    )

# ── MESAS ─────────────────────────────────────────────────────────────────────
@app.route('/admin/mesas')
@login_required
@operacional_required
def mesas():
    mesas_list = query("SELECT * FROM mesas ORDER BY numero")
    pedidos_abertos = query("""
        SELECT p.*, m.numero mesa_num, COALESCE(c.nome,'—') cliente_nome,
               COALESCE((SELECT SUM(preco*qtd) FROM pedido_itens WHERE pedido_id=p.id),0) total_calc
        FROM pedidos p
        LEFT JOIN mesas m ON m.id=p.mesa_id
        LEFT JOIN clientes c ON c.id=p.cliente_id
        WHERE p.status NOT IN ('Fechado','Cancelado') AND p.tipo='mesa'
        ORDER BY p.criado_em DESC
    """)
    return render_template('mesas.html', mesas=mesas_list, pedidos_abertos=pedidos_abertos, fmt_brl=fmt_brl)

@app.route('/admin/mesas/abrir', methods=['POST'])
@login_required
def abrir_mesa():
    mesa_id      = request.form.get('mesa_id', type=int)
    cliente_nome = request.form.get('cliente_nome', '').strip()
    if not mesa_id:
        flash('Mesa invalida.', 'danger')
        return redirect(url_for('mesas'))

    cli_id = None
    if cliente_nome:
        cli = query("SELECT id FROM clientes WHERE nome=?", (cliente_nome,), one=True)
        cli_id = cli['id'] if cli else query("INSERT INTO clientes(nome) VALUES(?)", (cliente_nome,), commit=True)

    pid = query(
        "INSERT INTO pedidos(tipo,mesa_id,cliente_id,status,funcionario_id) VALUES('mesa',?,?,'Aberto',?)",
        (mesa_id, cli_id, session.get('uid')), commit=True
    )
    query("UPDATE mesas SET status='ocupada' WHERE id=?", (mesa_id,), commit=True)
    flash(f'Mesa aberta. Pedido #{pid} criado.', 'success')
    return redirect(url_for('ver_pedido', pid=pid))

@app.route('/admin/mesas/<int:mid>/liberar', methods=['POST'])
@login_required
def liberar_mesa(mid):
    query("UPDATE mesas SET status='livre' WHERE id=?", (mid,), commit=True)
    query("UPDATE pedidos SET status='Cancelado' WHERE mesa_id=? AND status NOT IN ('Fechado','Cancelado')",
          (mid,), commit=True)
    flash('Mesa liberada.', 'success')
    return redirect(url_for('mesas'))

# ── PEDIDOS ────────────────────────────────────────────────────────────────────
@app.route('/admin/pedidos')
@login_required
@operacional_required
def pedidos():
    tipo   = request.args.get('tipo', '')
    status = request.args.get('status', '')
    busca  = request.args.get('busca', '').strip()
    prioridade = request.args.get('prioridade', '')
    filtros, params = [], []
    if tipo:   filtros.append("p.tipo=?");   params.append(tipo)
    if status: filtros.append("p.status=?"); params.append(status)
    where = ("WHERE " + " AND ".join(filtros)) if filtros else ""
    pedidos_list = list(query(f"""
        SELECT p.*, COALESCE(c.nome,'—') cliente_nome,
               COALESCE(CAST(m.numero AS TEXT),'—') mesa_num
        FROM pedidos p
        LEFT JOIN clientes c ON c.id=p.cliente_id
        LEFT JOIN mesas m ON m.id=p.mesa_id
        {where}
        LIMIT 100
    """, params))
    pedidos_list = busca_linear(pedidos_list, busca)
    if prioridade:
        nivel = {"1": 1, "2": 2, "3": 3, "4": 4}.get(prioridade)
        if nivel:
            pedidos_list = [p for p in pedidos_list if int(p["prioridade"] or 2) == nivel]
    pedidos_list = ordenacao_por_selecao(pedidos_list, campo="prioridade", reverso=True)
    return render_template('pedidos.html', pedidos=pedidos_list,
                           tipo=tipo, status_filter=status, busca=busca,
                           prioridade=prioridade, fila=criar_fila_entregas(pedidos_list),
                           destaques=selecao_top(pedidos_list, 5), fmt_brl=fmt_brl)

@app.route('/admin/pedidos/novo', methods=['POST'])
@login_required
def novo_pedido():
    tipo         = request.form.get('tipo', 'delivery')
    mesa_id      = request.form.get('mesa_id', type=int)
    cliente_nome = request.form.get('cliente_nome', '').strip()
    telefone     = request.form.get('telefone', '').strip()
    endereco     = request.form.get('endereco', '').strip()
    taxa         = request.form.get('taxa_entrega', 0.0, type=float)
    obs          = request.form.get('obs', '').strip()
    prioridade   = request.form.get('prioridade', 2, type=int)

    cli_id = None
    if cliente_nome:
        cli = query("SELECT id FROM clientes WHERE telefone=?", (telefone,), one=True) if telefone else None
        if cli:
            cli_id = cli['id']
        else:
            cli_id = query("INSERT INTO clientes(nome,telefone) VALUES(?,?)", (cliente_nome, telefone), commit=True)

    pid = query(
        "INSERT INTO pedidos(tipo,mesa_id,cliente_id,status,obs,endereco_entrega,taxa_entrega,funcionario_id,prioridade) VALUES(?,?,?,'Aberto',?,?,?,?,?)",
        (tipo, mesa_id, cli_id, obs, endereco, taxa, session.get('uid'), prioridade), commit=True
    )
    if mesa_id:
        query("UPDATE mesas SET status='ocupada' WHERE id=?", (mesa_id,), commit=True)
    flash(f'Pedido #{pid} criado.', 'success')
    return redirect(url_for('ver_pedido', pid=pid))

@app.route('/admin/pedidos/<int:pid>')
@login_required
def ver_pedido(pid):
    pedido = query("""
        SELECT p.*, COALESCE(c.nome,'—') cliente_nome, c.telefone cliente_tel,
               COALESCE(CAST(m.numero AS TEXT),'—') mesa_num
        FROM pedidos p
        LEFT JOIN clientes c ON c.id=p.cliente_id
        LEFT JOIN mesas m ON m.id=p.mesa_id
        WHERE p.id=?
    """, (pid,), one=True)
    if not pedido:
        flash('Pedido nao encontrado.', 'danger')
        return redirect(url_for('pedidos'))
    itens    = query("SELECT * FROM pedido_itens WHERE pedido_id=? ORDER BY id", (pid,))
    cardapio_list = query("""
        SELECT c.*, cat.nome cat_nome FROM cardapio c
        LEFT JOIN categorias cat ON cat.id=c.categoria_id
        WHERE c.disponivel=1 ORDER BY c.categoria_id, c.nome
    """)
    categorias = query("SELECT * FROM categorias WHERE ativo=1 ORDER BY ordem")
    return render_template('ver_pedido.html', pedido=pedido, itens=itens,
                           cardapio=cardapio_list, categorias=categorias, fmt_brl=fmt_brl)

@app.route('/admin/pedidos/<int:pid>/item', methods=['POST'])
@login_required
def add_item(pid):
    cardapio_id = request.form.get('cardapio_id', type=int)
    qtd         = request.form.get('qtd', 1, type=int)
    obs         = request.form.get('obs_item', '').strip()

    item = query("SELECT * FROM cardapio WHERE id=?", (cardapio_id,), one=True)
    if not item:
        flash('Item nao encontrado.', 'danger')
        return redirect(url_for('ver_pedido', pid=pid))

    query(
        "INSERT INTO pedido_itens(pedido_id,cardapio_id,nome,preco,qtd,obs) VALUES(?,?,?,?,?,?)",
        (pid, cardapio_id, item['nome'], item['preco'], qtd, obs), commit=True
    )
    query(
        "UPDATE pedidos SET total=(SELECT COALESCE(SUM(preco*qtd),0) FROM pedido_itens WHERE pedido_id=?)+taxa_entrega WHERE id=?",
        (pid, pid), commit=True
    )
    return redirect(url_for('ver_pedido', pid=pid))

@app.route('/admin/pedidos/<int:pid>/item/<int:iid>/delete', methods=['POST'])
@login_required
def del_item(pid, iid):
    query("DELETE FROM pedido_itens WHERE id=? AND pedido_id=?", (iid, pid), commit=True)
    query(
        "UPDATE pedidos SET total=(SELECT COALESCE(SUM(preco*qtd),0) FROM pedido_itens WHERE pedido_id=?)+taxa_entrega WHERE id=?",
        (pid, pid), commit=True
    )
    return redirect(url_for('ver_pedido', pid=pid))

@app.route('/admin/pedidos/<int:pid>/status', methods=['POST'])
@login_required
def pedido_status(pid):
    novo_status = request.form.get('status', '')
    pedido = query("SELECT * FROM pedidos WHERE id=?", (pid,), one=True)
    if not pedido:
        flash('Pedido nao encontrado.', 'danger')
        return redirect(url_for('pedidos'))

    query("UPDATE pedidos SET status=? WHERE id=?", (novo_status, pid), commit=True)

    if novo_status == 'Fechado':
        query("UPDATE pedidos SET fechado_em=datetime('now','localtime') WHERE id=?", (pid,), commit=True)
        if pedido['mesa_id']:
            outros = query(
                "SELECT COUNT(*) c FROM pedidos WHERE mesa_id=? AND status NOT IN ('Fechado','Cancelado') AND id!=?",
                (pedido['mesa_id'], pid), one=True
            )['c']
            if not outros:
                query("UPDATE mesas SET status='livre' WHERE id=?", (pedido['mesa_id'],), commit=True)
        total = pedido['total'] or 0
        if total > 0:
            query(
                "INSERT INTO caixa_movimentos(tipo,descricao,valor,pedido_id,usuario_id) VALUES('entrada',?,?,?,?)",
                (f'Pedido #{pid} fechado', total, pid, session.get('uid')), commit=True
            )
        # Atualiza total_gasto do cliente
        if pedido['cliente_id']:
            query("UPDATE clientes SET total_gasto=total_gasto+? WHERE id=?",
                  (total, pedido['cliente_id']), commit=True)

    flash(f'Status atualizado para {novo_status}.', 'success')
    return redirect(url_for('ver_pedido', pid=pid))

# ── COZINHA ────────────────────────────────────────────────────────────────────
@app.route('/admin/cozinha')
@login_required
def cozinha():
    def _itens(status):
        return query("""
            SELECT pi.*, p.id pedido_id, p.tipo,
                   COALESCE(CAST(m.numero AS TEXT),'D') origem,
                   p.criado_em pedido_criado
            FROM pedido_itens pi
            JOIN pedidos p ON p.id=pi.pedido_id
            LEFT JOIN mesas m ON m.id=p.mesa_id
            WHERE pi.status_cozinha=? AND p.status NOT IN ('Fechado','Cancelado')
            ORDER BY pi.id ASC
        """, (status,))

    return render_template('cozinha.html',
        aguardando=_itens('Aguardando'),
        preparando=_itens('Preparando'),
        prontos=_itens('Pronto')
    )

@app.route('/admin/cozinha/item/<int:iid>/status', methods=['POST'])
@login_required
def cozinha_item_status(iid):
    status = request.form.get('status', '')
    query("UPDATE pedido_itens SET status_cozinha=? WHERE id=?", (status, iid), commit=True)
    return redirect(url_for('cozinha'))

@app.route('/api/cozinha/status', methods=['POST'])
@login_required
def api_cozinha_status():
    data   = request.get_json(force=True, silent=True) or {}
    iid    = data.get('id')
    status = data.get('status', '')
    validos = ('Aguardando', 'Preparando', 'Pronto', 'Entregue')
    if not iid or status not in validos:
        return jsonify({'ok': False, 'msg': 'Dados invalidos'})
    query("UPDATE pedido_itens SET status_cozinha=? WHERE id=?", (status, iid), commit=True)
    return jsonify({'ok': True})

# ── CARDAPIO ───────────────────────────────────────────────────────────────────
@app.route('/admin/cardapio')
@login_required
def cardapio():
    categorias = query("SELECT * FROM categorias ORDER BY ordem, nome")
    itens = query("""
        SELECT c.*, cat.nome cat_nome FROM cardapio c
        LEFT JOIN categorias cat ON cat.id=c.categoria_id
        ORDER BY c.categoria_id, c.nome
    """)
    return render_template('cardapio.html', categorias=categorias, itens=itens, fmt_brl=fmt_brl)

@app.route('/admin/cardapio/item/novo', methods=['POST'])
@login_required
@admin_required
def novo_item():
    nome     = request.form.get('nome', '').strip()
    descricao = request.form.get('descricao', '').strip()
    preco    = request.form.get('preco', 0.0, type=float)
    cat_id   = request.form.get('categoria_id', type=int)
    destaque = 1 if request.form.get('destaque') else 0
    if not nome:
        flash('Nome obrigatorio.', 'danger')
        return redirect(url_for('cardapio'))
    query(
        "INSERT INTO cardapio(categoria_id,nome,descricao,preco,destaque) VALUES(?,?,?,?,?)",
        (cat_id, nome, descricao, preco, destaque), commit=True
    )
    flash(f'"{nome}" adicionado ao cardapio.', 'success')
    return redirect(url_for('cardapio'))

@app.route('/admin/cardapio/item/<int:iid>/editar', methods=['POST'])
@login_required
@admin_required
def editar_item(iid):
    nome     = request.form.get('nome', '').strip()
    descricao = request.form.get('descricao', '').strip()
    preco    = request.form.get('preco', 0.0, type=float)
    cat_id   = request.form.get('categoria_id', type=int)
    destaque = 1 if request.form.get('destaque') else 0
    query(
        "UPDATE cardapio SET nome=?,descricao=?,preco=?,categoria_id=?,destaque=? WHERE id=?",
        (nome, descricao, preco, cat_id, destaque, iid), commit=True
    )
    flash('Item atualizado.', 'success')
    return redirect(url_for('cardapio'))

@app.route('/admin/cardapio/item/<int:iid>/toggle', methods=['POST'])
@login_required
def toggle_item(iid):
    query("UPDATE cardapio SET disponivel = CASE WHEN disponivel=1 THEN 0 ELSE 1 END WHERE id=?", (iid,), commit=True)
    return redirect(url_for('cardapio'))

@app.route('/admin/cardapio/item/<int:iid>/delete', methods=['POST'])
@login_required
@admin_required
def delete_item(iid):
    query("DELETE FROM cardapio WHERE id=?", (iid,), commit=True)
    flash('Item removido.', 'success')
    return redirect(url_for('cardapio'))

@app.route('/admin/cardapio/categoria/nova', methods=['POST'])
@login_required
@admin_required
def nova_categoria():
    nome = request.form.get('nome', '').strip()
    if nome:
        query("INSERT INTO categorias(nome) VALUES(?)", (nome,), commit=True)
        flash(f'Categoria "{nome}" criada.', 'success')
    return redirect(url_for('cardapio'))

# ── CLIENTES ───────────────────────────────────────────────────────────────────
@app.route('/admin/clientes')
@login_required
@operacional_required
def clientes():
    q = request.args.get('q', '').strip()
    if q:
        clientes_list = query(
            "SELECT * FROM clientes WHERE nome LIKE ? OR telefone LIKE ? ORDER BY nome",
            ('%'+q+'%', '%'+q+'%')
        )
    else:
        clientes_list = query("SELECT * FROM clientes ORDER BY nome")
    return render_template('clientes.html', clientes=clientes_list, q=q, fmt_brl=fmt_brl)

@app.route('/admin/clientes/novo', methods=['POST'])
@login_required
def novo_cliente():
    nome     = request.form.get('nome', '').strip()
    telefone = request.form.get('telefone', '').strip()
    email    = request.form.get('email', '').strip()
    bairro   = request.form.get('bairro', '').strip()
    if not nome:
        flash('Nome obrigatorio.', 'danger')
        return redirect(url_for('clientes'))
    query("INSERT INTO clientes(nome,telefone,email,bairro) VALUES(?,?,?,?)",
          (nome, telefone, email, bairro), commit=True)
    flash(f'Cliente "{nome}" cadastrado.', 'success')
    return redirect(url_for('clientes'))

@app.route('/admin/clientes/<int:cid>')
@login_required
@operacional_required
def ver_cliente(cid):
    cliente = query("SELECT * FROM clientes WHERE id=?", (cid,), one=True)
    if not cliente:
        flash('Cliente nao encontrado.', 'danger')
        return redirect(url_for('clientes'))
    historico = query("""
        SELECT p.id, p.tipo, p.status, p.total, p.criado_em
        FROM pedidos p WHERE p.cliente_id=?
        ORDER BY p.criado_em DESC LIMIT 20
    """, (cid,))
    return render_template('ver_cliente.html', cliente=cliente, historico=historico, fmt_brl=fmt_brl)

# ── FUNCIONARIOS ───────────────────────────────────────────────────────────────
@app.route('/admin/funcionarios')
@login_required
@admin_required
def funcionarios():
    funcs = query("""
        SELECT f.*, u.usuario, u.role, u.ativo user_ativo
        FROM funcionarios f
        LEFT JOIN usuarios u ON u.id=f.usuario_id
        ORDER BY f.nome
    """)
    return render_template('funcionarios.html', funcionarios=funcs)

@app.route('/admin/funcionarios/novo', methods=['POST'])
@login_required
@admin_required
def novo_funcionario():
    nome     = request.form.get('nome', '').strip()
    cargo    = request.form.get('cargo', '').strip()
    telefone = request.form.get('telefone', '').strip()
    usuario  = request.form.get('usuario', '').strip().lower()
    senha    = request.form.get('senha', '').strip()
    role     = request.form.get('role', 'funcionario')

    if not nome or not usuario or not senha:
        flash('Nome, usuario e senha sao obrigatorios.', 'danger')
        return redirect(url_for('funcionarios'))

    existe = query("SELECT id FROM usuarios WHERE usuario=?", (usuario,), one=True)
    if existe:
        flash('Nome de usuario ja existe.', 'danger')
        return redirect(url_for('funcionarios'))

    uid = query("INSERT INTO usuarios(nome,usuario,senha,role) VALUES(?,?,?,?)",
                (nome, usuario, hash_pw(senha), role), commit=True)
    query("INSERT INTO funcionarios(nome,telefone,cargo,usuario_id) VALUES(?,?,?,?)",
          (nome, telefone, cargo, uid), commit=True)
    flash(f'"{nome}" cadastrado com sucesso.', 'success')
    return redirect(url_for('funcionarios'))

@app.route('/admin/funcionarios/<int:fid>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_funcionario(fid):
    f = query("SELECT usuario_id FROM funcionarios WHERE id=?", (fid,), one=True)
    if f:
        query("UPDATE funcionarios SET ativo = CASE WHEN ativo=1 THEN 0 ELSE 1 END WHERE id=?", (fid,), commit=True)
        if f['usuario_id']:
            query("UPDATE usuarios SET ativo = CASE WHEN ativo=1 THEN 0 ELSE 1 END WHERE id=?", (f['usuario_id'],), commit=True)
    return redirect(url_for('funcionarios'))

# ── FINANCEIRO ─────────────────────────────────────────────────────────────────
@app.route('/admin/financeiro')
@login_required
@admin_required
def financeiro():
    mes = request.args.get('mes', date.today().strftime('%Y-%m'))

    receita         = query("SELECT COALESCE(SUM(total),0) v FROM pedidos WHERE status='Fechado' AND criado_em LIKE ?", (mes+'%',), one=True)['v']
    pedidos_fechados = query("SELECT COUNT(*) c FROM pedidos WHERE status='Fechado' AND criado_em LIKE ?", (mes+'%',), one=True)['c']
    ticket_medio    = float(receita) / max(int(pedidos_fechados or 0), 1)

    por_dia = query("""
        SELECT DATE(criado_em) dia, SUM(total) total, COUNT(*) qtd
        FROM pedidos WHERE status='Fechado' AND criado_em LIKE ?
        GROUP BY DATE(criado_em) ORDER BY dia DESC
    """, (mes+'%',))

    por_tipo = query("""
        SELECT tipo, COUNT(*) qtd, COALESCE(SUM(total),0) total
        FROM pedidos WHERE status='Fechado' AND criado_em LIKE ?
        GROUP BY tipo
    """, (mes+'%',))

    movimentos = query("""
        SELECT cm.*, u.nome func_nome FROM caixa_movimentos cm
        LEFT JOIN usuarios u ON u.id=cm.usuario_id
        WHERE cm.criado_em LIKE ?
        ORDER BY cm.criado_em DESC LIMIT 50
    """, (mes+'%',))

    return render_template('financeiro.html',
        mes=mes,
        receita=fmt_brl(receita),
        pedidos_fechados=pedidos_fechados,
        ticket_medio=fmt_brl(ticket_medio),
        por_dia=por_dia,
        por_tipo=por_tipo,
        movimentos=movimentos,
        fmt_brl=fmt_brl
    )

@app.route('/admin/financeiro/lancamento', methods=['POST'])
@login_required
@admin_required
def lancamento():
    tipo      = request.form.get('tipo', 'entrada')
    descricao = request.form.get('descricao', '').strip()
    valor     = request.form.get('valor', 0.0, type=float)
    if not descricao or valor <= 0:
        flash('Descricao e valor sao obrigatorios.', 'danger')
        return redirect(url_for('financeiro'))
    query("INSERT INTO caixa_movimentos(tipo,descricao,valor,usuario_id) VALUES(?,?,?,?)",
          (tipo, descricao, valor, session.get('uid')), commit=True)
    flash('Lancamento registrado.', 'success')
    return redirect(url_for('financeiro'))

# ── RELATORIOS ─────────────────────────────────────────────────────────────────
@app.route('/admin/relatorios')
@login_required
@admin_required
def relatorios():
    mes = request.args.get('mes', date.today().strftime('%Y-%m'))

    top_itens = query("""
        SELECT pi.nome, SUM(pi.qtd) total_qtd, SUM(pi.preco*pi.qtd) total_valor
        FROM pedido_itens pi
        JOIN pedidos p ON p.id=pi.pedido_id
        WHERE p.status='Fechado' AND p.criado_em LIKE ?
        GROUP BY pi.nome ORDER BY total_qtd DESC LIMIT 10
    """, (mes+'%',))

    por_tipo = query("""
        SELECT tipo, COUNT(*) qtd, COALESCE(SUM(total),0) total
        FROM pedidos WHERE status='Fechado' AND criado_em LIKE ?
        GROUP BY tipo
    """, (mes+'%',))

    por_mesa = query("""
        SELECT m.numero, COUNT(p.id) pedidos, COALESCE(SUM(p.total),0) total
        FROM mesas m
        LEFT JOIN pedidos p ON p.mesa_id=m.id AND p.status='Fechado' AND p.criado_em LIKE ?
        GROUP BY m.numero ORDER BY total DESC
    """, (mes+'%',))

    top_clientes = query("""
        SELECT c.nome, COUNT(p.id) visitas, COALESCE(SUM(p.total),0) total
        FROM clientes c
        JOIN pedidos p ON p.cliente_id=c.id
        WHERE p.status='Fechado' AND p.criado_em LIKE ?
        GROUP BY c.id ORDER BY total DESC LIMIT 10
    """, (mes+'%',))

    return render_template('relatorios.html',
        mes=mes, top_itens=top_itens, por_tipo=por_tipo,
        por_mesa=por_mesa, top_clientes=top_clientes, fmt_brl=fmt_brl
    )

# ── CONFIGURACOES ─────────────────────────────────────────────────────────────
@app.route('/admin/configuracoes', methods=['GET', 'POST'])
@login_required
@admin_required
def configuracoes():
    if request.method == 'POST':
        for chave in ['nome_restaurante', 'slogan', 'telefone', 'email', 'endereco', 'instagram']:
            valor = request.form.get(chave, '').strip()
            query("INSERT OR REPLACE INTO configuracoes(chave,valor) VALUES(?,?)", (chave, valor), commit=True)
        flash('Configuracoes salvas com sucesso.', 'success')
        return redirect(url_for('configuracoes'))
    cfg = _cfg()
    usuarios = query("SELECT * FROM usuarios ORDER BY nome")
    return render_template('configuracoes.html', cfg=cfg, usuarios=usuarios)

@app.route('/admin/configuracoes/usuario/<int:uid>/senha', methods=['POST'])
@login_required
@admin_required
def trocar_senha(uid):
    nova = request.form.get('nova_senha', '').strip()
    if len(nova) < 4:
        flash('Senha deve ter ao menos 4 caracteres.', 'danger')
    else:
        query("UPDATE usuarios SET senha=? WHERE id=?", (hash_pw(nova), uid), commit=True)
        flash('Senha alterada.', 'success')
    return redirect(url_for('configuracoes'))

# ── CONTRATOS ─────────────────────────────────────────────────────────────────
@app.route('/admin/contratos')
@login_required
@admin_required
def contratos():
    contratos_list = query("SELECT * FROM contratos ORDER BY criado_em DESC")
    cfg = _cfg()
    return render_template('contratos.html', contratos=contratos_list, cfg=cfg, fmt_brl=fmt_brl)

@app.route('/admin/contratos/novo', methods=['POST'])
@login_required
@admin_required
def novo_contrato():
    titulo       = request.form.get('titulo', 'Contrato de Prestacao de Servicos')
    valor_setup  = request.form.get('valor_setup', 800.0, type=float)
    valor_mensal = request.form.get('valor_mensal', 80.0, type=float)
    vencimento   = request.form.get('vencimento', (date.today() + timedelta(days=30)).isoformat())
    query(
        "INSERT INTO contratos(titulo,valor_setup,valor_mensal,vencimento_mensal) VALUES(?,?,?,?)",
        (titulo, valor_setup, valor_mensal, vencimento), commit=True
    )
    query("INSERT OR REPLACE INTO configuracoes(chave,valor) VALUES('contrato_vencimento',?)", (vencimento,), commit=True)
    flash('Contrato criado.', 'success')
    return redirect(url_for('contratos'))

# ── API ────────────────────────────────────────────────────────────────────────
@app.route('/api/cardapio')
def api_cardapio():
    itens = query("""
        SELECT c.id, c.nome, c.descricao, c.preco, c.disponivel, c.destaque, cat.nome categoria
        FROM cardapio c LEFT JOIN categorias cat ON cat.id=c.categoria_id
        WHERE c.disponivel=1 ORDER BY c.categoria_id, c.nome
    """)
    return jsonify([dict(i) for i in itens])

@app.route('/api/mesas')
@login_required
def api_mesas():
    mesas_list = query("""
        SELECT m.*, p.id pedido_id, p.total pedido_total
        FROM mesas m
        LEFT JOIN pedidos p ON p.mesa_id=m.id AND p.status NOT IN ('Fechado','Cancelado')
        ORDER BY m.numero
    """)
    return jsonify([dict(m) for m in mesas_list])

# ── DELIVERY (PÚBLICO) ────────────────────────────────────────────────────────
@app.route('/delivery')
def delivery():
    cfg = _cfg()
    categorias_pub = query(
        "SELECT * FROM categorias ORDER BY ordem, nome"
    )
    itens = query("""
        SELECT c.*, cat.nome cat_nome
        FROM cardapio c
        LEFT JOIN categorias cat ON cat.id=c.categoria_id
        WHERE c.disponivel=1
        ORDER BY c.categoria_id, c.nome
    """)
    return render_template('delivery.html', cfg=cfg,
                           categorias=categorias_pub, itens=itens, fmt_brl=fmt_brl)

@app.route('/api/delivery/pedido', methods=['POST'])
def api_delivery_pedido():
    data = request.get_json(silent=True) or {}

    nome       = str(data.get('nome', '')).strip()[:120]
    telefone   = str(data.get('telefone', '')).strip()[:20]
    endereco   = str(data.get('endereco', '')).strip()[:200]
    bairro     = str(data.get('bairro', '')).strip()[:80]
    complemento= str(data.get('complemento', '')).strip()[:120]
    obs        = str(data.get('obs', '')).strip()[:300]
    itens_req  = data.get('itens', [])

    if not nome or not telefone or not itens_req:
        return jsonify({'ok': False, 'erro': 'Nome, telefone e itens sao obrigatorios.'}), 400

    db = get_db()

    cli = db.execute("SELECT id FROM clientes WHERE telefone=?", (telefone,)).fetchone()
    if not cli:
        db.execute("INSERT INTO clientes(nome,telefone,bairro) VALUES(?,?,?)",
                   (nome, telefone, bairro))
        cli_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
    else:
        cli_id = cli['id']

    total = 0.0
    valid_itens = []
    for it in itens_req:
        try:
            cid  = int(it.get('id', 0))
            qtd  = max(1, int(it.get('qtd', 1)))
            iobs = str(it.get('obs', '')).strip()[:200]
        except (ValueError, TypeError):
            continue
        row = db.execute(
            "SELECT id, nome, preco FROM cardapio WHERE id=? AND disponivel=1", (cid,)
        ).fetchone()
        if row and qtd > 0:
            total += row['preco'] * qtd
            valid_itens.append({'id': row['id'], 'nome': row['nome'],
                                'preco': row['preco'], 'qtd': qtd, 'obs': iobs})

    if not valid_itens:
        return jsonify({'ok': False, 'erro': 'Nenhum item valido no pedido.'}), 400

    db.execute("""
        INSERT INTO pedidos
            (cliente_id, tipo, status, total, obs,
             entrega_nome, entrega_telefone, endereco_entrega,
             entrega_bairro, entrega_complemento, prioridade)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
    """, (cli_id, 'delivery', 'Aguardando', total, obs,
          nome, telefone, endereco, bairro, complemento, 3))
    pid = db.execute("SELECT last_insert_rowid()").fetchone()[0]

    for it in valid_itens:
        db.execute("""
            INSERT INTO pedido_itens(pedido_id, cardapio_id, nome, preco, qtd, obs)
            VALUES (?,?,?,?,?,?)
        """, (pid, it['id'], it['nome'], it['preco'], it['qtd'], it['obs']))

    db.commit()
    return jsonify({'ok': True, 'pedido_id': pid, 'total': total})

# ── Run ────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    # Em desenvolvimento local, deixa auto-reload ativo por padrao.
    debug_mode = os.environ.get('FLASK_DEBUG', '1') == '1'
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
