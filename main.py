import requests  # Importante: adicione isso no topo do seu arquivo main.py
import sqlite3
import os
import sys
import io
from datetime import datetime

# === CONFIGURAÇÃO DE TERMINAL (UTF-8 para Ícones) ===
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# === CONSTANTES DE INTERFACE (Cores e Estilo) ===
VERDE = '\033[92m'
AZUL = '\033[94m'
AMARELO = '\033[93m'
VERMELHO = '\033[91m'
CIANO = '\033[96m'
NEGRITO = '\033[1m'
RESET = '\033[0m'

DB_NOME = "igreja_local.db"

# === FUNÇÕES DE UTILITÁRIOS (Interface) ===
def conectar_db():
    return sqlite3.connect(DB_NOME)

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def exibir_cabecalho(titulo):
    print(AZUL + "╔" + "═" * 65 + "╗" + RESET)
    print(f"{AZUL}║{RESET} {NEGRITO}{titulo.upper():^63} {RESET}{AZUL}║{RESET}")
    print(AZUL + "╚" + "═" * 65 + "╝" + RESET)

def calcular_idade(data_nascimento):
    try:
        nasc = datetime.strptime(data_nascimento, "%d/%m/%Y")
        hoje = datetime.now()
        return hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
    except:
        return 0

# === INICIALIZAÇÃO DO BANCO DE DADOS ===
def inicializar_banco():
    """Garante que todas as tabelas necessárias existam no início do sistema"""
    conn = conectar_db()
    cursor = conn.cursor()
    
    # 1. Criação das Tabelas Base
    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS Logradouros (
            id_logradouro INTEGER PRIMARY KEY AUTOINCREMENT, 
            cep TEXT UNIQUE, rua TEXT, bairro TEXT, cidade TEXT DEFAULT 'Não Informada'
        );

        CREATE TABLE IF NOT EXISTS Enderecos (
            id_endereco INTEGER PRIMARY KEY AUTOINCREMENT, id_logradouro INTEGER, 
            numero TEXT, complemento TEXT, 
            FOREIGN KEY (id_logradouro) REFERENCES Logradouros(id_logradouro)
        );

        CREATE TABLE IF NOT EXISTS Cargos (
            id_cargo INTEGER PRIMARY KEY AUTOINCREMENT, 
            nome_cargo TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS Membros (
            id_membro INTEGER PRIMARY KEY AUTOINCREMENT, 
            nome_completo TEXT NOT NULL, 
            rg TEXT UNIQUE NOT NULL,
            genero TEXT, 
            data_nascimento TEXT, 
            id_endereco INTEGER,
            status TEXT DEFAULT 'Ativo',
            FOREIGN KEY (id_endereco) REFERENCES Enderecos(id_endereco)
        );

        -- TABELA DE LIGAÇÃO (Muitos para Muitos)
        CREATE TABLE IF NOT EXISTS Membro_Departamentos (
            id_membro INTEGER, 
            id_cargo INTEGER,
            PRIMARY KEY (id_membro, id_cargo),
            FOREIGN KEY (id_membro) REFERENCES Membros(id_membro),
            FOREIGN KEY (id_cargo) REFERENCES Cargos(id_cargo)
        );

        CREATE TABLE IF NOT EXISTS Financeiro (
            id_movimentacao INTEGER PRIMARY KEY AUTOINCREMENT, 
            data_evento TEXT, turno TEXT, tipo_evento TEXT, 
            valor_dizimo REAL DEFAULT 0, valor_oferta REAL DEFAULT 0, 
            observacoes TEXT
        );

        CREATE TABLE IF NOT EXISTS Beneficiarios (
            id_beneficiario INTEGER PRIMARY KEY AUTOINCREMENT, 
            id_membro INTEGER UNIQUE, 
            data_cadastro TEXT, 
            observacao TEXT,
            FOREIGN KEY (id_membro) REFERENCES Membros(id_membro)
        );

        CREATE TABLE IF NOT EXISTS EntregasCestas (
            id_entrega INTEGER PRIMARY KEY AUTOINCREMENT, 
            id_beneficiario INTEGER, 
            data_entrega TEXT,
            FOREIGN KEY (id_beneficiario) REFERENCES Beneficiarios(id_beneficiario)
        );
    ''')
    
    # 2. Migrações e Ajustes de Segurança
    try: cursor.execute("ALTER TABLE Logradouros ADD COLUMN cidade TEXT DEFAULT 'Não Informada'")
    except: pass
    try: cursor.execute("ALTER TABLE Membros ADD COLUMN status TEXT DEFAULT 'Ativo'")
    except: pass

    # 3. Inserção de Cargos Padrão (se a tabela estiver vazia)
    cursor.execute("SELECT COUNT(*) FROM Cargos")
    if cursor.fetchone()[0] == 0:
        cargos_padrao = [('Membro',), ('Pastor',), ('Diácono',), ('Levita',), ('Presbítero',), ('Maestro',), ('Músico',)]
        cursor.executemany("INSERT INTO Cargos (nome_cargo) VALUES (?)", cargos_padrao)
    
    conn.commit()
    conn.close()

# =========================================================================
#                    ESPAÇOS PARA OS MÓDULOS (FUNÇÕES)
# =========================================================================

# --- AUXILIAR: BUSCA CEP ---
def consultar_cep(cep):
    cep = cep.replace("-", "").replace(".", "").strip()
    if len(cep) != 8:
        return None
    try:
        response = requests.get(f"https://viacep.com.br/ws/{cep}/json/", timeout=5)
        if response.status_code == 200:
            dados = response.json()
            if "erro" not in dados:
                return dados
    except:
        return None
    return None

# --- [MÓDULO 1: CADASTRO / BUSCA MEMBRO] ---
def cadastrar_membro():
    limpar_tela()
    exibir_cabecalho("👤 Novo Cadastro de Membro")
    
    nome = input("📝 Nome Completo: ").strip()
    rg = input("🆔 RG (somente números): ").strip()
    
    # Validação de Duplicidade de RG
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id_membro FROM Membros WHERE rg = ?", (rg,))
    if cursor.fetchone():
        print(f"\n{VERMELHO}❌ Erro: Já existe um membro cadastrado com este RG!{RESET}")
        conn.close()
        input("\nPressione Enter...")
        return

    genero = input("🚻 Gênero (M/F): ").strip().upper()
    nasc = input("📅 Data Nascimento (DD/MM/AAAA): ").strip()
    
    # --- Endereço com ViaCEP ---
    print(f"\n{AMARELO}📍 --- Endereço ---{RESET}")
    cep_input = input("📮 CEP: ")
    dados_cep = consultar_cep(cep_input)
    
    if dados_cep:
        rua = dados_cep['logradouro']
        bairro = dados_cep['bairro']
        cidade = dados_cep['localidade']
        print(f"✅ Endereço Localizado: {rua}, {bairro} - {cidade}")
    else:
        print(f"{AMARELO}⚠️ CEP não encontrado ou offline. Digite manualmente:{RESET}")
        rua = input("🏠 Rua: ")
        bairro = input("🏘️ Bairro: ")
        cidade = input("🏙️ Cidade: ")
        
    num = input("🔢 Número: ")
    comp = input("🏢 Complemento: ")
    
    try:
        # Salva Logradouro e Endereço
        cursor.execute("INSERT OR IGNORE INTO Logradouros (cep, rua, bairro, cidade) VALUES (?, ?, ?, ?)", 
                       (cep_input, rua, bairro, cidade))
        cursor.execute("SELECT id_logradouro FROM Logradouros WHERE cep = ?", (cep_input,))
        id_log = cursor.fetchone()[0]
        
        cursor.execute("INSERT INTO Enderecos (id_logradouro, numero, complemento) VALUES (?, ?, ?)", 
                       (id_log, num, comp))
        id_end = cursor.lastrowid
        
        # Salva Membro (Status 'Ativo' é automático por padrão no banco)
        cursor.execute("""INSERT INTO Membros (nome_completo, rg, genero, data_nascimento, id_endereco, status) 
                          VALUES (?, ?, ?, ?, ?, 'Ativo')""", (nome, rg, genero, nasc, id_end))
        id_membro = cursor.lastrowid
        
        # --- Multi-Departamentos ---
        while True:
            cursor.execute("SELECT id_cargo, nome_cargo FROM Cargos")
            cargos = cursor.fetchall()
            print(f"\n{AMARELO}🏢 Selecione o Departamento:{RESET}")
            for c in cargos: print(f" {c[0]} - {c[1]}")
            
            id_cargo = input("\n🆔 ID do Departamento: ")
            
            # Tabela Membro_Departamentos (precisa ser criada na inicialização)
            cursor.execute("INSERT INTO Membro_Departamentos (id_membro, id_cargo) VALUES (?, ?)", (id_membro, id_cargo))
            
            mais = input("\n➕ Deseja inserir outro departamento? (S/N): ").strip().upper()
            if mais != 'S':
                break
        
        conn.commit()
        print(f"\n{VERDE}✅ Membro e departamentos cadastrados com sucesso!{RESET}")
    except Exception as e:
        print(f"\n{VERMELHO}❌ Erro ao salvar: {e}{RESET}")
    
    conn.close()
    input("\nPressione Enter...")

def buscar_membro_rg():
    limpar_tela()
    exibir_cabecalho("🔍 Detalhes do Membro")
    rg = input("🔎 Digite o RG: ").strip()
    
    conn = conectar_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT m.id_membro, m.nome_completo, m.status, l.rua, l.cidade, m.data_nascimento
        FROM Membros m
        LEFT JOIN Enderecos e ON m.id_endereco = e.id_endereco
        LEFT JOIN Logradouros l ON e.id_logradouro = l.id_logradouro 
        WHERE m.rg = ?
    ''', (rg,))
    res = cursor.fetchone()
    
    if res:
        while True:
            limpar_tela()
            exibir_cabecalho("👤 Ficha do Membro")
            id_membro = res[0]
            nome_membro = res[1]
            status_atual = res[2]
            
            # Busca departamentos atuais
            cursor.execute('''SELECT c.id_cargo, c.nome_cargo FROM Cargos c 
                              JOIN Membro_Departamentos md ON c.id_cargo = md.id_cargo 
                              WHERE md.id_membro = ?''', (id_membro,))
            deps_atuais = cursor.fetchall()
            list_deps_ids = [d[0] for d in deps_atuais]
            list_deps_nomes = [d[1] for d in deps_atuais]
            
            status_cor = VERDE if status_atual == 'Ativo' else VERMELHO
            print(f"👤 Nome: {NEGRITO}{nome_membro}{RESET}")
            print(f"📌 Status: {status_cor}{status_atual.upper()}{RESET}")
            print(f"🏢 Departamentos: {VERDE}{', '.join(list_deps_nomes) if list_deps_nomes else 'Nenhum'}{RESET}")
            print("-" * 65)
            
            print(f" {AZUL}[1]{RESET} Ativar/Inativar Status")
            print(f" {AZUL}[2]{RESET} ➕ Incluir em Departamento")
            print(f" {AZUL}[3]{RESET} ➖ Remover de Departamento")
            print(f" {VERMELHO}[0]{RESET} Voltar")
            
            sub_op = input("\n👉 Escolha: ")
            
            if sub_op == "1":
                novo_status = "Inativo" if status_atual == "Ativo" else "Ativo"
                cursor.execute("UPDATE Membros SET status = ? WHERE id_membro = ?", (novo_status, id_membro))
                conn.commit()
                status_atual = novo_status # Atualiza para o loop
                print(f"✅ Status alterado para {novo_status}!")
                input("...")

            elif sub_op == "2":
                print(f"\n{AMARELO}Departamentos Disponíveis:{RESET}")
                cursor.execute("SELECT id_cargo, nome_cargo FROM Cargos")
                todos_cargos = cursor.fetchall()
                for c in todos_cargos:
                    if c[0] not in list_deps_ids:
                        print(f" [{c[0]}] {c[1]}")
                
                id_add = input("\n🆔 ID para incluir: ")
                if id_add.isdigit() and int(id_add) not in list_deps_ids:
                    cursor.execute("INSERT INTO Membro_Departamentos (id_membro, id_cargo) VALUES (?, ?)", (id_membro, id_add))
                    conn.commit()
                    print(f"{VERDE}✅ Incluído com sucesso!{RESET}")
                else:
                    print(f"{VERMELHO}❌ ID inválido ou já faz parte!{RESET}")
                input("...")

            elif sub_op == "3":
                if not deps_atuais:
                    print(f"{VERMELHO}Este membro não possui departamentos para remover.{RESET}")
                else:
                    print(f"\n{AMARELO}Departamentos que ele faz parte:{RESET}")
                    for d in deps_atuais:
                        print(f" [{d[0]}] {d[1]}")
                    
                    id_rem = input("\n🆔 ID para remover: ")
                    if id_rem.isdigit() and int(id_rem) in list_deps_ids:
                        cursor.execute("DELETE FROM Membro_Departamentos WHERE id_membro = ? AND id_cargo = ?", (id_membro, id_rem))
                        
                        # Regra de Segurança: Se ficou sem nada, volta a ser apenas 'Membro' (ID 1)
                        cursor.execute("SELECT COUNT(*) FROM Membro_Departamentos WHERE id_membro = ?", (id_membro,))
                        if cursor.fetchone()[0] == 0:
                            cursor.execute("INSERT INTO Membro_Departamentos (id_membro, id_cargo) VALUES (?, 1)", (id_membro,))
                            print(f"{AMARELO}ℹ️ Como ficou sem cargos, foi redefinido como 'Membro'.{RESET}")
                        
                        conn.commit()
                        print(f"{VERDE}✅ Removido com sucesso!{RESET}")
                    else:
                        print(f"{VERMELHO}❌ ID inválido!{RESET}")
                input("...")

            elif sub_op == "0":
                break
    else:
        print(f"\n{VERMELHO}❌ Membro não encontrado.{RESET}")
        input("\nEnter para continuar...")
    
    conn.close()

def modulo_membros():
    while True:
        limpar_tela()
        exibir_cabecalho("👥 Gestão de Membros")
        print(f" {AZUL}[1]{RESET} ➕ Novo Cadastro")
        print(f" {AZUL}[2]{RESET} 🔍 Buscar Membro (RG)")
        print(f" {VERMELHO}[0]{RESET} ↩️ Voltar")
        op = input("\n👉 ")
        if op == "1": cadastrar_membro()
        elif op == "2": buscar_membro_rg()
        elif op == "0": break

# --- [MÓDULO 2: GESTÃO DE DEPARTAMENTOS] ---
def gerir_departamentos():
    while True:
        limpar_tela()
        exibir_cabecalho("🏢 Gestão de Departamentos")
        
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Cargos")
        cargos = cursor.fetchall()
        
        print(f"{NEGRITO}{'ID':<4} | {'NOME DO DEPARTAMENTO'}{RESET}")
        print("-" * 35)
        for c in cargos:
            print(f"{c[0]:<4} | {c[1]}")
        
        print(f"\n{AZUL}[1]{RESET} ➕ Novo Departamento")
        print(f"{AZUL}[2]{RESET} ✏️  Editar Nome")
        print(f"{AZUL}[3]{RESET} ❌ Excluir Departamento")
        print(f"{VERMELHO}[0]{RESET} ↩️  Voltar")
        
        op = input("\n👉 Opção: ")
        
        if op == "1":
            nome = input("📝 Nome do novo departamento: ").strip()
            if nome:
                cursor.execute("INSERT INTO Cargos (nome_cargo) VALUES (?)", (nome,))
                conn.commit()
                print(f"{VERDE}✅ Cadastrado!{RESET}")
        
        elif op == "2":
            idx = input("🆔 ID do departamento para editar: ")
            novo_nome = input("📝 Novo nome: ").strip()
            if idx and novo_nome:
                cursor.execute("UPDATE Cargos SET nome_cargo = ? WHERE id_cargo = ?", (novo_nome, idx))
                conn.commit()
                print(f"{VERDE}✅ Atualizado!{RESET}")

        elif op == "3":
            idx = input("🆔 ID para excluir: ")
            # Verifica se há membros vinculados antes de excluir
            cursor.execute("SELECT COUNT(*) FROM Membro_Departamentos WHERE id_cargo = ?", (idx,))
            if cursor.fetchone()[0] > 0:
                print(f"{VERMELHO}❌ Não é possível excluir: existem membros neste departamento!{RESET}")
            else:
                cursor.execute("DELETE FROM Cargos WHERE id_cargo = ?", (idx,))
                conn.commit()
                print(f"{VERDE}✅ Excluído!{RESET}")
        
        elif op == "0":
            conn.close()
            break
        
        conn.close()
        input("\nPressione Enter...")

def modulo_departamentos():
    gerir_departamentos()

# --- [MÓDULO 3: FINANCEIRO] ---

def lancar_financeiro():
    limpar_tela()
    exibir_cabecalho("💰 Lançar Movimentação Financeira")
    
    # 1. Seleção da Data
    data = input("📅 Data do Evento (DD/MM/AAAA) [Enter p/ hoje]: ").strip()
    if not data:
        data = datetime.now().strftime("%d/%m/%Y")
    
    # 2. Seleção do Tipo de Evento
    print(f"\n{AMARELO}📂 Tipo de Evento:{RESET}")
    print(" [1] Culto Padrão | [2] EBD | [3] Culto de Missões | [4] Outro")
    tipo_op = input("👉 ")
    tipos = {"1": "Culto Padrão", "2": "EBD", "3": "Culto de Missões", "4": "Outro"}
    evento = tipos.get(tipo_op, "Outro")
    
    # 3. Seleção do Turno
    print(f"\n{AMARELO}🕒 Turno:{RESET}")
    print(" [1] Manhã | [2] Tarde | [3] Noite | [4] Vigília")
    turno_op = input("👉 ")
    turnos = {"1": "Manhã", "2": "Tarde", "3": "Noite", "4": "Vigília"}
    turno = turnos.get(turno_op, "Único")
    
    # 4. Valores (Tratamento de vírgula para ponto)
    print(f"\n{AMARELO}💵 Valores (use apenas números e vírgula):{RESET}")
    try:
        val_dizimo = input("🔹 Total Dízimos R$: ").replace(',', '.')
        val_oferta = input("🔹 Total Ofertas R$: ").replace(',', '.')
        
        dizimo = float(val_dizimo) if val_dizimo else 0.0
        oferta = float(val_oferta) if val_oferta else 0.0
        
        obs = input("✍️  Observações: ").strip()
        
        # Salva no Banco
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Financeiro (data_evento, turno, tipo_evento, valor_dizimo, valor_oferta, observacoes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (data, turno, evento, dizimo, oferta, obs))
        
        conn.commit()
        conn.close()
        print(f"\n{VERDE}✅ Lançamento realizado com sucesso!{RESET}")
        
    except ValueError:
        print(f"\n{VERMELHO}❌ Erro: Digite os valores corretamente (ex: 150,50){RESET}")

    input("\nPressione Enter...")

def relatorio_financeiro():
    limpar_tela()
    exibir_cabecalho("📊 Relatório Financeiro Mensal")
    
    mes = input("📅 Mês (MM): ").strip()
    ano = input("📅 Ano (AAAA): ").strip()
    
    conn = conectar_db()
    cursor = conn.cursor()
    # Busca registros que contenham o mês e ano na string de data
    cursor.execute("""
        SELECT data_evento, tipo_evento, turno, valor_dizimo, valor_oferta 
        FROM Financeiro 
        WHERE data_evento LIKE ? 
        ORDER BY data_evento ASC
    """, (f"%/{mes}/{ano}",))
    
    registros = cursor.fetchall()
    
    if registros:
        total_dizimo = 0
        total_oferta = 0
        
        print(f"\n{NEGRITO}{'DATA':<12} | {'EVENTO':<18} | {'DÍZIMO':<12} | {'OFERTA':<12}{RESET}")
        print("-" * 65)
        
        for r in registros:
            print(f"{r[0]:<12} | {r[1][:18]:<18} | R${r[3]:>10.2f} | R${r[4]:>10.2f}")
            total_dizimo += r[3]
            total_oferta += r[4]
            
        print("-" * 65)
        print(f"{VERDE}TOTAL DÍZIMOS: R${total_dizimo:.2f}{RESET}")
        print(f"{AMARELO}TOTAL OFERTAS: R${total_oferta:.2f}{RESET}")
        print(f"{CIANO}GERAL ACUMULADO: R${(total_dizimo + total_oferta):.2f}{RESET}")
    else:
        print(f"\n{VERMELHO}━ Nenhuma movimentação encontrada para {mes}/{ano}.{RESET}")
        
    conn.close()
    input("\nPressione Enter...")

def modulo_financeiro():
    while True:
        limpar_tela()
        exibir_cabecalho("💰 Gestão Financeira")
        print(f" {AZUL}[1]{RESET} 💵 Lançar Culto / Evento")
        print(f" {AZUL}[2]{RESET} 📊 Relatório Mensal")
        print(f" {VERMELHO}[0]{RESET} ↩️  Voltar")
        
        op = input("\n👉 Opção: ")
        
        if op == "1":
            lancar_financeiro()
        elif op == "2":
            relatorio_financeiro()
        elif op == "0":
            break

# --- [MÓDULO 4: SOLIDARIEDADE (CESTAS BÁSICAS) - ATUALIZADO] ---

def incluir_beneficiario():
    limpar_tela()
    exibir_cabecalho("🤝 Incluir Novo Beneficiário")
    
    rg = input("🔎 Digite o RG do Membro: ").strip()
    conn = conectar_db(); cursor = conn.cursor()
    
    cursor.execute("SELECT id_membro, nome_completo, status FROM Membros WHERE rg = ?", (rg,))
    membro = cursor.fetchone()
    
    if not membro:
        print(f"\n{VERMELHO}❌ Erro: Membro não localizado.{RESET}")
    elif membro[2] != 'Ativo':
        print(f"\n{VERMELHO}❌ Erro: O membro está INATIVO.{RESET}")
    else:
        id_membro = membro[0]
        cursor.execute("SELECT id_beneficiario FROM Beneficiarios WHERE id_membro = ?", (id_membro,))
        if cursor.fetchone():
            print(f"\n{AMARELO}⚠️ Este membro já é um beneficiário.{RESET}")
        else:
            obs = input(f"✍️  Observação para {membro[1]}: ").strip()
            data_hoje = datetime.now().strftime("%d/%m/%Y")
            cursor.execute("INSERT INTO Beneficiarios (id_membro, data_cadastro, observacao) VALUES (?, ?, ?)", 
                           (id_membro, data_hoje, obs))
            conn.commit()
            print(f"\n{VERDE}✅ Beneficiário incluído!{RESET}")
            
    conn.close(); input("\nEnter...")

def registrar_entrega_cesta():
    limpar_tela()
    exibir_cabecalho("📦 Registrar Entrega de Cesta")
    
    conn = conectar_db(); cursor = conn.cursor()
    cursor.execute("""SELECT b.id_beneficiario, m.nome_completo FROM Beneficiarios b 
                      JOIN Membros m ON b.id_membro = m.id_membro WHERE m.status = 'Ativo'""")
    lista = cursor.fetchall()
    
    if not lista:
        print(f"\n{AMARELO}━ Nenhum beneficiário ativo.{RESET}"); conn.close(); input(); return

    for b in lista: print(f" ID: {b[0]:<4} | {b[1]}")
    
    id_b = input("\n🆔 ID do Beneficiário: ")
    
    # 1. Definição da Data (Agora ou Manual)
    print(f"\n{CIANO}📅 Data da Entrega (Deixe VAZIO para AGORA)")
    print(f"   Ou digite no formato: DD/MM/AAAA HH:MM{RESET}")
    data_input = input("👉 ").strip()
    
    if not data_input:
        data_dt = datetime.now()
        data_str = data_dt.strftime("%d/%m/%Y %H:%M")
    else:
        try:
            data_dt = datetime.strptime(data_input, "%d/%m/%Y %H:%M")
            data_str = data_input
        except:
            print(f"{VERMELHO}❌ Formato inválido! Use DD/MM/AAAA HH:MM{RESET}"); conn.close(); input(); return

    # 2. Verificação de Duplicidade no mesmo Mês
    mes_ano = data_dt.strftime("/%m/%Y")
    cursor.execute("SELECT data_entrega FROM EntregasCestas WHERE id_beneficiario = ? AND data_entrega LIKE ?", 
                   (id_b, f"%{mes_ano}%"))
    
    if cursor.fetchone():
        print(f"\n{VERMELHO}⚠️ BLOQUEADO: Este beneficiário já recebeu uma cesta em {mes_ano.replace('/', '')}!{RESET}")
    else:
        cursor.execute("INSERT INTO EntregasCestas (id_beneficiario, data_entrega) VALUES (?, ?)", (id_b, data_str))
        conn.commit()
        print(f"\n{VERDE}✅ Entrega registrada com sucesso!{RESET}")
            
    conn.close(); input("\nEnter...")

def gerenciar_beneficiarios():
    limpar_tela()
    exibir_cabecalho("⚙️ Gerenciar Beneficiários")
    conn = conectar_db(); cursor = conn.cursor()
    
    cursor.execute("SELECT b.id_beneficiario, m.nome_completo, b.observacao FROM Beneficiarios b JOIN Membros m ON b.id_membro = m.id_membro")
    lista = cursor.fetchall()
    
    for b in lista: print(f" ID: {b[0]:<4} | {b[1]:<20} | {b[2]}")
    
    print(f"\n{VERMELHO}[1] Desativar Benefício | [0] Voltar{RESET}")
    if input("👉 ") == "1":
        idx = input("🆔 ID para remover: ")
        cursor.execute("DELETE FROM Beneficiarios WHERE id_beneficiario = ?", (idx,))
        conn.commit(); print(f"{VERDE}✅ Removido!{RESET}")
    conn.close(); input("\nEnter...")

def listar_entregas_periodo():
    limpar_tela()
    exibir_cabecalho("📋 Listar Entregas por Período")
    mes = input("📅 Mês (MM): ")
    ano = input("📅 Ano (AAAA): ")
    
    conn = conectar_db(); cursor = conn.cursor()
    cursor.execute("""SELECT m.nome_completo, e.data_entrega FROM EntregasCestas e 
                      JOIN Beneficiarios b ON e.id_beneficiario = b.id_beneficiario
                      JOIN Membros m ON b.id_membro = m.id_membro
                      WHERE e.data_entrega LIKE ?""", (f"%/{mes}/{ano}%",))
    res = cursor.fetchall()
    
    if not res:
        print(f"\n{AMARELO}Nenhuma entrega registrada em {mes}/{ano}.{RESET}")
    else:
        for r in res: print(f" 📦 {r[1]} - {r[0]}")
        print(f"\n{CIANO}Total de cestas no mês: {len(res)}{RESET}")
    conn.close(); input("\nEnter...")

def modulo_solidariedade():
    while True:
        limpar_tela(); exibir_cabecalho("🤝 Módulo de Solidariedade")
        print(f" {AZUL}[1]{RESET} ➕ Incluir Beneficiário\n {AZUL}[2]{RESET} 📦 Registrar Entrega\n {AZUL}[3]{RESET} ⚙️  Gerenciar Beneficiários\n {AZUL}[4]{RESET} 📋 Listar Entregas (Mês/Ano)\n {VERMELHO}[0]{RESET} ↩️  Voltar")
        op = input("\n👉 ")
        if op == "1": incluir_beneficiario()
        elif op == "2": registrar_entrega_cesta()
        elif op == "3": gerenciar_beneficiarios()
        elif op == "4": listar_entregas_periodo()
        elif op == "0": break


# --- [MÓDULO 5: RELATÓRIOS E ESTATÍSTICAS] ---

def exibir_lista_membros(status_filtro):
    """Função genérica para listar membros por status"""
    titulo = "Lista de Membros Ativos" if status_filtro == 'Ativo' else "Lista de Membros Inativos"
    limpar_tela()
    exibir_cabecalho(titulo)
    
    conn = conectar_db(); cursor = conn.cursor()
    cursor.execute("""
        SELECT nome_completo, genero, data_nascimento, status 
        FROM Membros 
        WHERE status = ? 
        ORDER BY nome_completo ASC
    """, (status_filtro,))
    membros = cursor.fetchall()
    
    if not membros:
        print(f"\n{AMARELO}━ Nenhum membro encontrado com status '{status_filtro}'.{RESET}")
    else:
        print(f"{NEGRITO}{'NOME':<30} | {'GÊN':<3} | {'IDADE':<5} | {'STATUS'}{RESET}")
        print("-" * 65)
        
        for m in membros:
            idade = calcular_idade(m[2])
            cor_status = VERDE if m[3] == 'Ativo' else VERMELHO
            print(f"{m[0][:30]:<30} | {m[1]:<3} | {idade:<5} | {cor_status}{m[3]}{RESET}")
        
        print("-" * 65)
        print(f"Total de registros: {len(membros)}")
    
    conn.close(); input("\nPressione Enter para voltar...")

def menu_listagem_membros():
    """Submenu para escolher qual lista visualizar"""
    while True:
        limpar_tela()
        exibir_cabecalho("📋 Relatórios de Membresia")
        print(f" {AZUL}[1]{RESET} ✅ Ver Apenas Membros ATIVOS")
        print(f" {AZUL}[2]{RESET} ❌ Ver Apenas Membros INATIVOS")
        print(f" {VERMELHO}[0]{RESET} ↩️ Voltar")
        
        op = input("\n👉 Escolha: ")
        if op == "1": exibir_lista_membros('Ativo')
        elif op == "2": exibir_lista_membros('Inativo')
        elif op == "0": break

def membros_por_departamento():
    limpar_tela()
    exibir_cabecalho("🏢 Membros por Departamento")
    conn = conectar_db(); cursor = conn.cursor()
    
    # Lista departamentos e contagem
    cursor.execute("""
        SELECT c.id_cargo, c.nome_cargo, COUNT(md.id_membro) 
        FROM Cargos c 
        LEFT JOIN Membro_Departamentos md ON c.id_cargo = md.id_cargo 
        GROUP BY c.id_cargo
    """)
    deps = cursor.fetchall()
    
    for d in deps:
        print(f" [{d[0]}] {d[1]:<20} | 👥 {d[2]} membros")
    
    print(f"\n{AZUL}👉 Digite o ID para ver a lista ou [0] para voltar:{RESET}")
    op = input("ID: ")
    
    if op != "0":
        cursor.execute("""
            SELECT m.nome_completo, m.genero, m.data_nascimento 
            FROM Membros m
            JOIN Membro_Departamentos md ON m.id_membro = md.id_membro
            WHERE md.id_cargo = ? ORDER BY m.nome_completo ASC
        """, (op,))
        lista = cursor.fetchall()
        
        if lista:
            limpar_tela()
            exibir_cabecalho(f"Lista de Departamento")
            for l in lista:
                print(f" • {l[0]:<30} | {l[1]} | {calcular_idade(l[2])} anos")
        else:
            print(f"{VERMELHO}Nenhum membro vinculado ou ID inválido.{RESET}")
        input("\nEnter...")
    conn.close()

def aniversariantes_do_mes():
    limpar_tela()
    mes_atual = datetime.now().month
    exibir_cabecalho(f"🎂 Aniversariantes do Mês {mes_atual}")
    conn = conectar_db(); cursor = conn.cursor()
    
    cursor.execute("SELECT nome_completo, data_nascimento, genero FROM Membros WHERE status = 'Ativo'")
    membros = cursor.fetchall()
    
    achei = False
    for m in membros:
        try:
            data_nasc = datetime.strptime(m[1], "%d/%m/%Y")
            if data_nasc.month == mes_atual:
                print(f" 🗓️ Dia {data_nasc.day:02d} - {m[0]:<30} ({m[2]})")
                achei = True
        except: continue
    
    if not achei: print("Nenhum aniversariante neste mês.")
    conn.close(); input("\nEnter...")

def estatistica_demografica():
    limpar_tela()
    exibir_cabecalho("📈 Estatística Demográfica")
    conn = conectar_db(); cursor = conn.cursor()
    
    cursor.execute("SELECT genero, data_nascimento FROM Membros WHERE status = 'Ativo'")
    membros = cursor.fetchall()
    
    total = len(membros)
    if total == 0:
        print("Nenhum membro ativo para gerar estatísticas."); conn.close(); input(); return
    
    m, f = 0, 0
    faixas = {"0-11": 0, "12-17": 0, "18-29": 0, "30-59": 0, "60+": 0}
    
    for gen, nasc in membros:
        if gen.upper() == 'M': m += 1
        elif gen.upper() == 'F': f += 1
        
        idade = calcular_idade(nasc)
        if idade <= 11: faixas["0-11"] += 1
        elif idade <= 17: faixas["12-17"] += 1
        elif idade <= 29: faixas["18-29"] += 1
        elif idade <= 59: faixas["30-59"] += 1
        else: faixas["60+"] += 1
    
    print(f"{NEGRITO}TOTAL GERAL: {total} membros ativos{RESET}\n")
    print(f" {AZUL}♂️ Masculino:{RESET} {m} ({(m/total)*100:.1f}%)")
    print(f" {VERMELHO}♀️ Feminino: {RESET} {f} ({(f/total)*100:.1f}%)")
    print("-" * 40)
    
    # Gráfico de barras simples no terminal
    for faixa, qtd in faixas.items():
        percent = (qtd/total) * 100
        barra = "█" * int(percent / 5)
        print(f" {faixa:<6}: {qtd:>3} {CIANO}{barra}{RESET} {percent:.1f}%")
        
    conn.close(); input("\nEnter...")

def modulo_estatisticas():
    while True:
        limpar_tela()
        exibir_cabecalho("📊 Relatórios e Estatísticas")
        print(f" {AZUL}[1]{RESET} 📋 Listar Membros (Ativos / Inativos)")
        print(f" {AZUL}[2]{RESET} 🏢 Membros por Departamento")
        print(f" {AZUL}[3]{RESET} 🎂 Aniversariantes do Mês")
        print(f" {AZUL}[4]{RESET} 📈 Estatística Demográfica")
        print(f" {VERMELHO}[0]{RESET} ↩️ Voltar")
        
        op = input("\n👉 Opção: ")
        if op == "1": menu_listagem_membros() # <--- Chama o novo submenu
        elif op == "2": membros_por_departamento()
        elif op == "3": aniversariantes_do_mes()
        elif op == "4": estatistica_demografica()
        elif op == "0": break




# =========================================================================
#                            MENU PRINCIPAL
# =========================================================================

def main():
    inicializar_banco()
    while True:
        limpar_tela()
        exibir_cabecalho("SECRETARIA IGREJA LOCAL")
        
        print(f" {AZUL}[1]{RESET} 👥 Cadastro / Busca de Membros")
        print(f" {AZUL}[2]{RESET} 🏢 Gerenciar Departamentos")
        print(f" {AZUL}[3]{RESET} 💰 Financeiro")
        print(f" {AZUL}[4]{RESET} 🤝 Solidariedade")
        print(f" {AZUL}[5]{RESET} 📊 Relatórios e Estatísticas")
        print(f"\n {VERMELHO}[0]{RESET} 🚪 Sair do Sistema")
        
        op = input("\n👉 Escolha uma opção: ")
        
        if op == "1":
            modulo_membros()  # Chama o submenu de membros que criamos
        elif op == "2":
            modulo_departamentos()
        elif op == "3":
            modulo_financeiro()
        elif op == "4":
            modulo_solidariedade()
        elif op == "5":
            modulo_estatisticas()
        elif op == "0":
            print(f"\n{VERDE}Encerrando... Deus abençoe!{RESET}")
            break
        else:
            print(f"\n{VERMELHO}Opção inválida!{RESET}")
            input("Pressione Enter...")

if __name__ == "__main__":
    main()