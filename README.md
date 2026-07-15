# Sistema do Hotel — CRUD de Quartos e Usuários

Aplicação web simples para cadastrar **quartos** e **usuários** de um hotel, feita
com **Flask + SQLite**. Frontend em HTML/CSS renderizado no servidor (sem
JavaScript de framework).

## Funcionalidades

Para **quartos** e **usuários**, as quatro operações do CRUD:

- Listar registros cadastrados
- Cadastrar novo registro
- Editar registro existente
- Excluir registro (com confirmação)

Campos:

- **Quarto**: número (único), tipo (solteiro/casal/suíte), preço da diária e
  status (disponível/ocupado/manutenção).
- **Usuário**: nome e e-mail (único).

Além disso, um usuário pode **escolher um quarto disponível**: o quarto fica
associado a ele e passa a `ocupado`.

## Como rodar

Requer Python 3.

### Windows (PowerShell)

```powershell
cd projeto
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

> Se a ativação falhar com um erro de política de execução, rode antes:
> `Set-ExecutionPolicy -Scope Process Unrestricted` (vale só para essa janela do
> PowerShell) e ative de novo.

### Linux / macOS

```bash
cd projeto
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Depois de iniciar, acesse no navegador: **http://127.0.0.1:5000** (a raiz
redireciona para a lista de quartos; use a barra de navegação para alternar entre
Quartos e Usuários). Para parar o servidor, use **Ctrl + C** no terminal.

O banco de dados (`hotel.db`) é criado automaticamente na primeira execução.

## Estrutura

O projeto usa **Blueprints** do Flask: cada entidade tem suas rotas em um arquivo
próprio, e o `app.py` apenas monta o app e "pluga" esses blueprints.

```
projeto/
├── app.py            # Ponto de entrada: cria o app e registra os blueprints
├── quartos.py        # Rotas do CRUD de quartos (blueprint)
├── usuarios.py       # Rotas do CRUD de usuários (blueprint)
├── db.py             # Conexão e inicialização do SQLite
├── schema.sql        # Definição das tabelas "quartos" e "usuarios"
├── requirements.txt  # Dependências (Flask)
├── static/
│   └── style.css     # Estilos
└── templates/
    ├── base.html            # Layout base (barra de navegação)
    ├── quartos_index.html   # Listagem de quartos
    ├── quartos_form.html    # Formulário de quarto (novo/editar)
    ├── usuarios_index.html   # Listagem de usuários
    ├── usuarios_form.html    # Formulário de usuário (novo/editar)
    └── usuarios_escolher_quarto.html  # Escolher um quarto disponível
```

## Material didático

Este projeto é usado para ensinar. Veja:

- [`GUIA.md`](GUIA.md) — conceitos (cliente-servidor, HTTP, CRUD, banco de dados).
- [`WALKTHROUGH.md`](WALKTHROUGH.md) — leitura guiada do código, linha a linha.
