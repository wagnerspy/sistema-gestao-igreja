import sqlite3
import random

def alimentar():
    conn = sqlite3.connect("igreja_local.db")
    cursor = conn.cursor()
    
    # Limpa dados anteriores
    cursor.execute("DELETE FROM Membros")
    cursor.execute("DELETE FROM Enderecos")
    
    nomes_m = ["Gabriel", "Lucas", "Mateus", "João", "Pedro", "Marcos", "André", "Felipe", "Ricardo", "Samuel"]
    nomes_f = ["Ana", "Maria", "Julia", "Fernanda", "Beatriz", "Aline", "Patrícia", "Camila", "Letícia", "Sara"]
    sobrenomes = ["Silva", "Santos", "Oliveira", "Souza", "Pereira", "Lima", "Costa", "Ferreira", "Rocha"]

    # (Cargo, Qtd, Genero, Faixa Ano)
    grupos = [
        ("Pastor", 1, "M", (1960, 1980)), ("Co-Pastor", 1, "M", (1970, 1985)),
        ("Diacono", 4, "M", (1975, 1995)), ("Presbitero", 4, "M", (1965, 1990)),
        ("Maestro", 2, "M/F", (1975, 1998)), ("Musico", 14, "M/F", (1990, 2008)),
        ("Crianca", 15, "M/F", (2015, 2022)), ("Adolescente", 22, "M/F", (2010, 2014)),
        ("Jovem", 15, "M/F", (1998, 2009)), ("Irma", 25, "F", (1960, 1995)),
        ("Varao", 18, "M", (1960, 1995)), ("Membro comum", 50, "M/F", (1950, 2008))
    ]

    for nome_cargo, qtd, gen_regra, faixa in grupos:
        cursor.execute("SELECT id_cargo FROM Cargos WHERE nome_cargo = ?", (nome_cargo,))
        res = cursor.fetchone()
        if not res: continue
        id_c = res[0]

        for i in range(qtd):
            genero = random.choice(["M", "F"]) if gen_regra == "M/F" else gen_regra
            nome = f"{random.choice(nomes_m if genero == 'M' else nomes_f)} {random.choice(sobrenomes)} {random.choice(sobrenomes)}"
            rg = f"{random.randint(10000000, 99999999)}"
            dia = random.randint(1, 28)
            mes = random.randint(1, 12)
            nasc = f"{dia:02d}/{mes:02d}/{random.randint(faixa[0], faixa[1])}"
            
            # Insere endereço fictício para permitir o JOIN na busca
            cursor.execute("INSERT INTO Enderecos (id_logradouro, numero) VALUES (1, 'S/N')")
            id_end = cursor.lastrowid
            
            cursor.execute("INSERT INTO Membros (nome_completo, rg, genero, data_nascimento, id_endereco, id_cargo_principal) VALUES (?,?,?,?,?,?)",
                           (nome, rg, genero, nasc, id_end, id_c))

    conn.commit()
    conn.close()
    print("✅ Banco de dados populado com sucesso!")

if __name__ == "__main__":
    alimentar()