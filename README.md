# 👥 Sistema de Gestão Eclesiástica e Social
### Projeto de Extensão Universitária — Curso de Análise e Desenvolvimento de Sistemas (ADS)

Este sistema foi desenvolvido como parte das ações extensionistas dedicadas à modernização administrativa e ao suporte social da **Assembleia de Deus Jesus é Aliança**. O projeto visa a transição dos registros manuais em papel para uma plataforma digital centralizada, otimizando o tempo dos voluntários, garantindo a integridade dos dados e o controle das ações sociais (distribuição de cestas básicas).

O projeto está diretamente alinhado com as Metas dos Objetivos de Desenvolvimento Sustentável (**ODS 1: Erradicação da Pobreza** e **ODS 9: Indústria, Inovação e Infraestrutura**) da Organização das Nações Unidas (ONU).

---

## 🚀 Funcionalidades Principais

* **👥 Gestão de Membros:** Cadastro, consulta e atualização de dados demográficos de membros.
* **🌐 Integração com API ViaCEP:** Automatização do preenchimento de endereços a partir do CEP, minimizando erros manuais.
* **🏢 Organização por Departamentos:** Divisão interna e associação de cargos específicos.
* **💰 Módulo Financeiro:** Registro simplificado de fluxos de caixa (entradas e saídas) para prestação de contas.
* **🤝 Módulo Solidariedade:** Controle rigoroso de inventário e registro de entregas de cestas básicas para apoio social à comunidade.
* **📊 Relatórios Automatizados:** Geração instantânea de listas de aniversariantes do mês e estatísticas gerais da instituição.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** [Python 3.12](https://www.python.org/) (Lógica de negócios e interface via terminal - CLI)
* **Banco de Dados:** [SQLite](https://www.sqlite.org/) (Base de dados relacional local, portátil e gerada automaticamente na primeira execução)
* **Bibliotecas nativas:** `sqlite3`, `os`, `sys`, `io`, `datetime`
* **Bibliotecas externas:** `requests` (para consumo da API externa de busca de CEP)

---

## 📁 Estrutura do Repositório

* `main.py`: O código-fonte principal contendo todos os menus, regras de negócio e interações com o usuário.
* `alimentar_testes.py`: Script automatizado para geração e inserção de dados fictícios para fins de testes de carga e demonstração do sistema.
* `ABRIR_SISTEMA.bat`: Script de lote para Windows responsável por configurar o ambiente do terminal (forçando a codificação UTF-8 para exibição correta dos ícones) e inicializar a aplicação de forma prática.

---

## 🔧 Como Executar o Projeto

### Pré-requisitos
Certifique-se de que tem o Python instalado na sua máquina. Também precisará da biblioteca `requests` para o módulo de CEP. Pode instalá-la abrindo o seu terminal e digitando:

```bash
pip install requests



Execução no Windows
1 - Faça o download ou clone este repositório na sua máquina.
2 - Dê um duplo clique no arquivo ABRIR_SISTEMA.bat.
3 - O script configurará automaticamente as variáveis de ambiente necessárias (como a codificação de caracteres utf-8) e abrirá o menu principal do sistema no terminal. O arquivo de banco de dados igreja_local.db será criado automaticamente nesta etapa.

Execução no Linux / macOS
Abra o terminal na pasta do projeto e execute diretamente com o Python:
python main.py

📊 Testando com Dados Fictícios
Se desejar testar a aplicação com relatórios cheios e verificar a performance das tabelas relacionais, execute o arquivo de testes antes de abrir o sistema:
python alimentar_testes.py

📝 Autor
Wagner da Silva Pimentel
Estudante de Análise e Desenvolvimento de Sistemas (ADS)
