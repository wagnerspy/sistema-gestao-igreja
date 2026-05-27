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

## 🔧 Instruções de Instalação e Execução

Para garantir o funcionamento correto do sistema, siga o passo a passo detalhado abaixo:

### 1. Instalação do Motor do Sistema (Python)
O sistema necessita do interpretador Python instalado na máquina para executar a lógica de negócios.
1. Realize o download e instalação da versão recomendada do ambiente Python.
2. Durante o processo de instalação, **certifique-se de marcar a opção "Add Python to PATH"** na primeira tela.
3. Nas telas seguintes, avance mantendo as opções padrão ativas (caso o assistente solicite confirmações `y/n`, selecione sempre `y` para baixar e preparar a última versão).

### 2. Preparação do Ambiente Local
1. Faça o download deste repositório no formato `.zip` ou realize o clone para a sua máquina.
2. Extraia e mova a pasta `Sistema_Igreja` para um diretório seguro de sua preferência (como a pasta *Documentos*).

### 3. Instalação de Dependências e Inicialização via Terminal
O módulo de busca automatizada de endereços necessita de uma biblioteca externa para consumir a API do ViaCEP.
1. Abra a pasta do projeto no Windows Explorer.
2. Segure a tecla **`Shift`** no teclado e clique com o **botão direito do mouse** em qualquer área em branco dentro da pasta.
3. Selecione a opção **"Abrir no Terminal"**, **"Abrir janela de Comando aqui"** ou **"Abrir janela do PowerShell aqui"** (a nomenclatura exata varia se for Windows 10 ou Windows 11, mas ambas as ferramentas funcionam perfeitamente).
4. Na janela de terminal que se abrir, digite ou cole o comando abaixo para instalar o gerenciador de requisições da API:
   ```bash
   pip install requests

5. Para inicializar o sistema pela primeira vez e gerar de forma totalmente automatizada a estrutura de tabelas relacionais do banco de dados, execute o seguinte comando:
   ```bash
   python main.py

(Nota: Nas execuções diárias subsequentes, o usuário local poderá apenas dar um duplo clique diretamente no arquivo executável ABRIR_SISTEMA.bat para iniciar o software, dispensando a necessidade de reabrir o terminal manualmente).


## 📊 Gerenciamento de Dados e Homologação

### Testando o Sistema com Massa de Dados Fictícios

Caso queira avaliar a performance das consultas, filtros demográficos e relatórios financeiros com o banco de dados preenchido por amostragem, execute o script de testes no terminal aberto:

```bash
python alimentar_testes.py

```

### Como Resetar o Banco para Produção (Igreja Real)

Se após os testes de validação você desejar limpar todos os registros simulados e iniciar o uso oficial da instituição inteiramente do zero:

1. Feche o sistema.
2. Navegue até a pasta do projeto e **delete** o arquivo gerado automaticamente chamado `igreja_local.db`.
3. Execute o arquivo `main.py` (ou o `.bat`) novamente. O sistema identificará a ausência do banco e construirá um arquivo totalmente limpo, novo e vazio de forma automática.

### 🔍 Auditoria e Visualização Gráfica do Banco de Dados

Como o SQLite armazena as informações localmente em um arquivo único compactado, você pode auditar as tabelas relacionais visualmente:

1. Baixe e instale a ferramenta de gerenciamento open-source **DB Browser for SQLite** (versão estável para o seu sistema operacional).
2. Inicialize o DB Browser e clique na opção **"Abrir Banco de Dados"** (*Open Database*).
3. Navegue até a pasta do sistema e selecione o arquivo **`igreja_local.db`**.
4. Através da aba *"Navegar Dados"* (*Browse Data*), é possível inspecionar visualmente a persistência correta de cada membro cadastrado, fluxo de caixa ou registro de cesta básica armazenado pelo Python.


## 📝 Autor

* **Wagner da Silva Pimentel**
* Estudante de Análise e Desenvolvimento de Sistemas (ADS)

---
