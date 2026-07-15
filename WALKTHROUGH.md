# Leitura Guiada do Código (*Walkthrough*)

> Complemento do [`GUIA.md`](GUIA.md). Enquanto o guia explica os **conceitos**,
> aqui a gente **lê o código de verdade, linha a linha**, entendendo cada palavra.
>
> **Como usar:** deixe o arquivo real aberto ao lado deste texto. Leia um bloco de
> código, depois a explicação. Não tenha pressa — ler código devagar é normal e é
> uma habilidade que se treina.
>
> ⚠️ Este documento reflete o código no momento em que foi escrito. Se você
> **alterar** os arquivos, lembre-se de atualizar as explicações aqui também.

---

## Sumário

1. [`db.py` — a conexão com o banco](#1-dbpy--a-conexão-com-o-banco)
2. [`app.py` — o ponto de entrada e os blueprints](#2-apppy--o-ponto-de-entrada-e-os-blueprints)
3. [`quartos.py` — as rotas e a lógica](#3-quartospy--as-rotas-e-a-lógica)
4. [`templates/base.html` — o molde das páginas](#4-templatesbasehtml--o-molde-das-páginas)
5. [`templates/quartos_index.html` — a lista](#5-templatesquartos_indexhtml--a-lista)
6. [`templates/quartos_form.html` — o formulário](#6-templatesquartos_formhtml--o-formulário)
7. [`usuarios.py` e os templates de usuário](#7-usuariospy-e-os-templates-de-usuário)
8. [Escolher um quarto: ligando as duas tabelas](#8-escolher-um-quarto-ligando-as-duas-tabelas)

---

## 1. `db.py` — a conexão com o banco

Este arquivo isola tudo que fala com o SQLite. Vamos por partes.

```python
"""Camada de acesso ao banco SQLite."""

import os
import sqlite3

from flask import g
```

- A primeira linha entre `"""..."""` é uma **docstring**: um texto que documenta o
  arquivo. Não faz nada ao rodar; serve para quem lê.
- `import os` traz funções do sistema operacional (vamos usá-las para montar
  caminhos de arquivo).
- `import sqlite3` traz o módulo que conversa com o banco SQLite. Ele **já vem com
  o Python** — não precisou instalar.
- `from flask import g` traz o objeto `g` do Flask. Pense no `g` como uma
  "gavetinha temporária" que dura **um pedido (request)**: guardamos coisas nele e
  elas somem quando a resposta é enviada.

```python
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "hotel.db")
SCHEMA = os.path.join(BASE_DIR, "schema.sql")
```

Aqui montamos os **caminhos dos arquivos**, sem "chutar" onde eles estão:

- `__file__` é o caminho deste próprio arquivo (`db.py`).
- `os.path.abspath(...)` transforma num caminho **absoluto** (completo).
- `os.path.dirname(...)` pega só a **pasta** onde o arquivo está.
- `os.path.join(pasta, "hotel.db")` junta pasta + nome do arquivo do jeito certo
  para o sistema operacional (no Linux usa `/`, no Windows usa `\`).

Resultado: `DATABASE` aponta para o banco e `SCHEMA` para o `schema.sql`,
**independente de onde** você rode o programa. Nomes em MAIÚSCULAS, por convenção,
indicam valores **constantes** (que não mudam).

```python
def get_db():
    """Retorna a conexão SQLite associada ao request atual."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db
```

Esta função devolve uma **conexão** com o banco (o "cano" por onde mandamos SQL).

- `if "db" not in g:` → "se ainda **não** abri uma conexão neste pedido...". Isso
  evita abrir várias conexões à toa: abre **uma** e reaproveita.
- `sqlite3.connect(DATABASE)` → abre (ou cria) o arquivo do banco e conecta.
- `g.db.row_factory = sqlite3.Row` → faz cada linha do resultado vir como algo
  parecido com um dicionário. Por isso, nas rotas, conseguimos escrever
  `quarto["numero"]` em vez de decorar a posição da coluna. Muito mais legível.
- `PRAGMA foreign_keys = ON` → liga a checagem de chaves estrangeiras do SQLite
  (uma boa prática; neste projeto pequeno ainda não fazemos muito uso disso).
- `return g.db` → devolve a conexão (nova ou já existente).

```python
def close_db(exception=None):
    """Fecha a conexão ao final do request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()
```

Fecha a conexão quando o pedido termina, para não ficar "vazando" conexões abertas.

- `g.pop("db", None)` → tira o `db` da gavetinha `g` e devolve; se não existir,
  devolve `None` (em vez de dar erro).
- `if db is not None:` → só fecha se realmente havia uma conexão aberta.

```python
def init_db():
    """Cria as tabelas a partir do schema.sql, se ainda não existirem."""
    db = sqlite3.connect(DATABASE)
    try:
        with open(SCHEMA, encoding="utf-8") as f:
            db.executescript(f.read())

        # Migração simples: bancos criados antes da coluna "quarto_id" existir
        # ganham ela aqui (o CREATE TABLE acima não altera tabelas já existentes).
        colunas = [coluna[1] for coluna in db.execute("PRAGMA table_info(usuarios)")]
        if "quarto_id" not in colunas:
            db.execute("ALTER TABLE usuarios ADD COLUMN quarto_id INTEGER")

        db.commit()
    finally:
        db.close()
```

Cria as tabelas na primeira vez que o programa roda.

- `with open(SCHEMA, ...) as f:` → abre o arquivo `schema.sql` para leitura. O
  `with` garante que o arquivo será **fechado** automaticamente no fim, mesmo se
  der erro.
- `f.read()` → lê todo o conteúdo do `schema.sql` (os comandos `CREATE TABLE`).
- `db.executescript(...)` → executa esse SQL no banco.
- `db.commit()` → **confirma/salva** as mudanças. Sem `commit`, elas não são
  gravadas de verdade! Guarde isso: escrever no banco = `execute` **+** `commit`.
- `try / finally` → o `finally` roda **sempre**, dando certo ou errado. Assim a
  conexão é fechada de qualquer jeito.

Como o `schema.sql` usa `CREATE TABLE IF NOT EXISTS`, rodar isso várias vezes é
seguro: se a tabela já existe, nada acontece.

**A parte da migração:** `CREATE TABLE IF NOT EXISTS` cria tabelas novas, mas
**não** altera uma tabela que já existe. Então, se o usuário rodou uma versão
antiga do projeto (quando a tabela `usuarios` não tinha `quarto_id`), o banco dele
ficaria sem essa coluna. O trecho novo resolve isso:

- `PRAGMA table_info(usuarios)` → pergunta ao SQLite quais colunas a tabela tem.
  Cada resultado descreve uma coluna; `coluna[1]` é o **nome** dela.
- `if "quarto_id" not in colunas:` → só age se a coluna ainda **não** existe.
- `ALTER TABLE usuarios ADD COLUMN quarto_id INTEGER` → adiciona a coluna.

Alterar a estrutura de um banco que já tem dados se chama **migração**. Aqui ela é
minúscula, mas em sistemas grandes é um assunto sério (existem ferramentas só para
isso).

```python
def init_app(app):
    """Registra o teardown e garante que o schema exista na inicialização."""
    app.teardown_appcontext(close_db)
    init_db()
```

Liga este módulo ao Flask:

- `app.teardown_appcontext(close_db)` → pede ao Flask: "ao terminar cada pedido,
  chame `close_db`". *Teardown* = "desmontagem/limpeza".
- `init_db()` → garante que as tabelas existam já na inicialização.

---

## 2. `app.py` — o ponto de entrada e os blueprints

Este é o arquivo que você executa (`python app.py`), mas ele é **curto**: as rotas
não moram mais aqui. O papel dele é **montar a aplicação** e "plugar" os módulos de
rotas (os *blueprints*).

```python
from flask import Flask, redirect, url_for

import db
import quartos
import usuarios


def criar_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-secret-troque-em-producao"

    db.init_app(app)

    app.register_blueprint(quartos.bp)
    app.register_blueprint(usuarios.bp)

    @app.route("/")
    def home():
        return redirect(url_for("quartos.index"))

    return app


app = criar_app()
```

- `import quartos` / `import usuarios` → trazem os nossos módulos de rotas.
- `app = Flask(__name__)` → cria a aplicação. `__name__` diz ao Flask onde o
  programa está, para ele achar as pastas `templates/` e `static/`.
- `SECRET_KEY` → uma senha interna que o Flask usa para proteger a sessão (onde as
  mensagens `flash` ficam). Em um sistema de verdade, isso **não** ficaria escrito
  no código — daí o nome "troque-em-producao".
- `db.init_app(app)` → chama a função do `db.py` que prepara o banco.
- `app.register_blueprint(quartos.bp)` → **pluga** as rotas de quartos no app. É a
  linha que conecta o `quartos.py` à aplicação. O mesmo vale para `usuarios.bp`.
- `@app.route("/")` → a **única** rota que vive aqui: a raiz do site apenas
  **redireciona** para a lista de quartos.
- Juntar tudo numa função `criar_app()` é um padrão comum chamado *application
  factory* ("fábrica de aplicação"): deixa claro, passo a passo, como o app é montado.

```python
if __name__ == "__main__":
    app.run(debug=True)
```

- `if __name__ == "__main__":` → verdadeiro **só quando você executa este arquivo
  diretamente** (`python app.py`). É a forma padrão do Python de dizer "faça isto
  apenas quando eu for o programa principal".
- `app.run(debug=True)` → liga o servidor. `debug=True` mostra erros detalhados na
  tela e **reinicia sozinho** quando você salva uma mudança — ótimo para aprender.
  Em produção isso é **desligado** (mostraria informação demais a estranhos).

---

## 3. `quartos.py` — as rotas e a lógica

Aqui moram as rotas do CRUD de quartos. O arquivo começa importando as ferramentas
e **criando o blueprint**:

```python
import sqlite3

from flask import (
    Blueprint, flash, redirect, render_template, request, url_for,
)

import db

TIPOS = ["solteiro", "casal", "suite"]
STATUS = ["disponivel", "ocupado", "manutencao"]

bp = Blueprint("quartos", __name__, url_prefix="/quartos")
```

- `from flask import (...)` traz as ferramentas usadas nas rotas:
  - `Blueprint` → cria o "pacote de rotas";
  - `flash` → guarda uma mensagem curta para mostrar na **próxima** página (ex:
    "Quarto cadastrado com sucesso");
  - `redirect` → manda o navegador para **outra** URL;
  - `render_template` → transforma um template (`.html`) em página pronta;
  - `request` → representa o **pedido atual** (contém os dados do formulário);
  - `url_for` → monta a URL de uma rota pelo **nome** dela.
- `TIPOS` e `STATUS` são **listas** com os valores permitidos. Tê-las num só lugar
  evita erros de digitação espalhados pelo código.
- `bp = Blueprint("quartos", __name__, url_prefix="/quartos")` → cria o blueprint.
  O `"quartos"` é o **nome** dele (usado no `url_for`, ex: `url_for("quartos.index")`).
  O `url_prefix="/quartos"` faz **todas** as rotas deste arquivo começarem com
  `/quartos` automaticamente.

### 3.1. A função de validação

```python
def _validar(form):
    numero = (form.get("numero") or "").strip()
    ...
```

O `_` no início de `_validar` é uma **convenção**: sinaliza "isto é de uso interno,
um ajudante deste arquivo", não uma rota que o navegador acessa.

- `form.get("numero")` → pega o campo `numero` que o usuário enviou. Usamos `.get`
  (e não `form["numero"]`) porque `.get` devolve `None` se o campo faltar, em vez
  de quebrar.
- `... or ""` → se veio `None`, vira string vazia `""`.
- `.strip()` → remove espaços em branco no começo e no fim (se a pessoa digitou
  `" 101 "`, vira `"101"`).

```python
    erros = []

    if not numero:
        erros.append("O número do quarto é obrigatório.")
    if tipo not in TIPOS:
        erros.append("Tipo inválido.")
    if status not in STATUS:
        erros.append("Status inválido.")
```

- Começamos com uma **lista vazia** de erros.
- `if not numero:` → verdadeiro quando `numero` está vazio (`""` é considerado
  "falso" em Python). Ou seja: "se não digitou número, registre um erro".
- `if tipo not in TIPOS:` → confere se o tipo é um dos valores permitidos. Isso
  protege contra dados adulterados, não só contra engano do usuário.

```python
    preco = None
    try:
        preco = float(preco_raw.replace(",", "."))
        if preco < 0:
            erros.append("O preço não pode ser negativo.")
    except ValueError:
        erros.append("Informe um preço numérico válido.")
```

O preço chega como **texto** (ex: `"250,00"`); precisamos virar **número**.

- `.replace(",", ".")` → troca vírgula por ponto (Python usa ponto decimal).
- `float(...)` → converte o texto em número com casas decimais.
- `try / except ValueError` → se a conversão falhar (ex: a pessoa digitou `"abc"`),
  o Python "lança" um erro `ValueError`; nós o **capturamos** e viramos uma
  mensagem amigável, em vez de deixar o programa quebrar.

```python
    dados = {
        "numero": numero,
        "tipo": tipo,
        "preco": preco if preco is not None else preco_raw,
        "status": status,
    }
    return dados, erros
```

- `dados` é um **dicionário** (pares nome→valor).
- `preco if preco is not None else preco_raw` → se o preço converteu, guarda o
  número; se não, guarda o texto original (assim o formulário reexibe o que a
  pessoa digitou, sem perder o valor).
- `return dados, erros` → a função devolve **duas coisas** ao mesmo tempo. Quem
  chama recebe assim: `dados, erros = _validar(...)`.

### 3.2. As rotas

Cada rota tem duas partes: um **decorator** `@bp.route(...)` e uma **função**.
Repare: é `@bp.route`, e **não** `@app.route`, porque as rotas pertencem ao
blueprint `bp` deste arquivo.

```python
@bp.route("/")
def index():
    quartos = db.get_db().execute(
        "SELECT * FROM quartos ORDER BY numero"
    ).fetchall()
    return render_template("quartos_index.html", quartos=quartos)
```

- `@bp.route("/")` é um **decorator**: ele "cola" a rota na função de baixo. Como o
  blueprint tem `url_prefix="/quartos"`, esta rota na verdade responde em
  **`/quartos`**.
- `db.get_db()` → pega a conexão.
- `.execute("SELECT * FROM quartos ORDER BY numero")` → roda o SQL que lê **todos**
  os quartos, ordenados por número. (`*` significa "todas as colunas".)
- `.fetchall()` → traz **todas** as linhas do resultado como uma lista.
- `render_template("quartos_index.html", quartos=quartos)` → monta a página,
  entregando a lista `quartos` para o template usar.

> **Sobre os métodos:** rotas sem `methods=` respondem só a **GET** (mostrar algo).
> Rotas que **recebem dados** declaram `methods=["POST"]`.

```python
@bp.route("/", methods=["POST"])
def criar():
    dados, erros = _validar(request.form)
    if erros:
        for erro in erros:
            flash(erro, "erro")
        return render_template(
            "quartos_form.html", quarto=dados, tipos=TIPOS, status_opcoes=STATUS
        )
```

Esta é a rota **Create** (cadastrar). Repare que a URL é a **mesma** da listagem
(`/quartos`), mudando só o método: **GET** lista, **POST** cria.

- `request.form` → os dados que vieram do formulário.
- `if erros:` → uma lista **não vazia** é "verdadeira". Ou seja: "se houve erros...".
- `for erro in erros:` → percorre cada mensagem e chama `flash(...)` para exibi-la.
- Quando há erro, devolvemos o **próprio formulário** de novo
  (`quartos_form.html`), já preenchido com `dados`, para a pessoa corrigir sem
  redigitar tudo.

```python
    try:
        conexao = db.get_db()
        conexao.execute(
            "INSERT INTO quartos (numero, tipo, preco, status) "
            "VALUES (?, ?, ?, ?)",
            (dados["numero"], dados["tipo"], dados["preco"], dados["status"]),
        )
        conexao.commit()
    except sqlite3.IntegrityError:
        flash("Já existe um quarto com esse número.", "erro")
        return render_template(
            "quartos_form.html", quarto=dados, tipos=TIPOS, status_opcoes=STATUS
        )

    flash("Quarto cadastrado com sucesso.", "sucesso")
    return redirect(url_for("quartos.index"))
```

- O SQL `INSERT INTO ... VALUES (?, ?, ?, ?)` insere uma linha nova.
- **Os `?` são muito importantes!** Em vez de "colar" os valores dentro do texto do
  SQL, passamos eles à parte, na tupla `(dados["numero"], ...)`. Isso se chama
  **query parametrizada** e protege contra um ataque famoso chamado **SQL
  injection**. Regra de ouro: **nunca** monte SQL grudando texto do usuário; sempre
  use `?`.
- `conexao.commit()` → salva de verdade (lembra: `execute` + `commit`).
- `except sqlite3.IntegrityError:` → o banco recusa números repetidos (a coluna é
  `UNIQUE`). Se isso acontecer, mostramos um aviso em vez de quebrar.
- Deu tudo certo? Mostramos "sucesso" e fazemos `redirect(url_for("quartos.index"))`.
  Repare no **nome com ponto**: `"quartos.index"` = "a função `index` do blueprint
  `quartos`". Todo `url_for` para uma rota de blueprint usa esse formato
  `nome_do_blueprint.nome_da_função`.

> **Por que redirecionar em vez de só mostrar a lista?** É o padrão
> **PRG (Post/Redirect/Get)**. Ele evita que, ao apertar F5 (recarregar), o
> formulário seja **reenviado** e o quarto seja cadastrado duas vezes.

```python
@bp.route("/<int:quarto_id>/editar")
def editar(quarto_id):
    quarto = db.get_db().execute(
        "SELECT * FROM quartos WHERE id = ?", (quarto_id,)
    ).fetchone()
    if quarto is None:
        flash("Quarto não encontrado.", "erro")
        return redirect(url_for("quartos.index"))
    return render_template(
        "quartos_form.html", quarto=quarto, tipos=TIPOS, status_opcoes=STATUS
    )
```

- `<int:quarto_id>` na URL é um **parâmetro dinâmico**: o pedaço da URL vira o
  argumento `quarto_id` da função. O `int:` obriga a ser um número inteiro. Como há
  o prefixo `/quartos`, `/quartos/5/editar` chama `editar(quarto_id=5)`.
- `WHERE id = ?` → filtra pelo `id` daquele quarto.
- `.fetchone()` → traz **uma** linha (ou `None` se não achou). Compare com o
  `.fetchall()` da listagem, que traz **todas**.
- Se `quarto is None`, o id não existe → avisamos e voltamos à lista.
- `(quarto_id,)` → repare na **vírgula**. Isso é uma **tupla de um elemento**. Sem
  a vírgula, `(quarto_id)` seria só um número entre parênteses, não uma tupla — e o
  `execute` espera uma sequência de parâmetros.

As rotas `atualizar` (Update) e `excluir` (Delete) seguem exatamente as mesmas
ideias, trocando o comando SQL para `UPDATE ... WHERE id = ?` e
`DELETE FROM quartos WHERE id = ?`. Tente lê-las sozinho(a) — você já tem as peças.

---

## 4. `templates/base.html` — o molde das páginas

Os templates são HTML com "temperos" do Jinja2. Existem **dois tipos** de tempero:

- `{{ ... }}` → **mostra um valor** (imprime na página).
- `{% ... %}` → **executa uma lógica** (if, for, blocos) — não imprime nada por si.

```html
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
```

- `url_for('static', filename='style.css')` → gera o endereço correto do CSS.
  Usamos `url_for` em vez de escrever o caminho na mão para não errar.

```html
<a class="logo" href="{{ url_for('quartos.index') }}">🏨 Sistema do Hotel</a>
<nav class="nav">
    <a href="{{ url_for('quartos.index') }}">Quartos</a>
    <a href="{{ url_for('usuarios.index') }}">Usuários</a>
</nav>
```

- Esta é a **barra de navegação**, comum a todas as páginas.
- `url_for('quartos.index')` e `url_for('usuarios.index')` geram os links usando o
  formato `blueprint.função`. Se um dia a URL mudar, o link se ajusta sozinho.

```html
{% with mensagens = get_flashed_messages(with_categories=true) %}
    {% if mensagens %}
        <div class="flash-area">
            {% for categoria, texto in mensagens %}
                <div class="flash flash-{{ categoria }}">{{ texto }}</div>
            {% endfor %}
        </div>
    {% endif %}
{% endwith %}
```

Aqui aparecem as mensagens que o `flash(...)` guardou nas rotas.

- `get_flashed_messages(with_categories=true)` → pega as mensagens pendentes, cada
  uma com sua **categoria** (`"sucesso"` ou `"erro"`).
- `{% for categoria, texto in mensagens %}` → percorre cada mensagem.
- `flash-{{ categoria }}` → monta o nome da classe CSS: vira `flash-sucesso`
  (verde) ou `flash-erro` (vermelho). É o CSS que dá a cor.

```html
{% block content %}{% endblock %}
```

Este é o **"buraco"** do molde. As outras páginas dizem `{% extends "base.html" %}`
e preenchem este bloco. Por isso a navegação e as mensagens não são repetidas em
cada página (princípio **DRY**, "não se repita").

---

## 5. `templates/quartos_index.html` — a lista

```html
{% extends "base.html" %}
```

- **Herda** o molde `base.html`. Tudo que esta página escrever no `content` vai
  parar dentro daquele "buraco".

```html
{% set rotulos_tipo = {"solteiro": "Solteiro", "casal": "Casal", "suite": "Suíte"} %}
```

- `{% set ... %}` cria uma variável dentro do template. Aqui, um **dicionário** que
  traduz o valor guardado (`"suite"`) para o texto bonito exibido (`"Suíte"`).

```html
<div class="cabecalho-pagina">
    <h2>Quartos cadastrados</h2>
    <a class="botao" href="{{ url_for('quartos.novo') }}">+ Novo quarto</a>
</div>

{% if quartos %}
<table class="tabela">
    ...
```

- O topo da página tem o título e o botão "+ Novo quarto" (que leva à rota `novo`).
- `{% if quartos %}` → "se a lista tem pelo menos um quarto, mostre a tabela".
- Lá embaixo há um `{% else %}` com a mensagem "Nenhum quarto cadastrado" para
  quando a lista está vazia.

```html
{% for quarto in quartos %}
<tr>
    <td>{{ quarto["numero"] }}</td>
    <td>{{ rotulos_tipo.get(quarto["tipo"], quarto["tipo"]) }}</td>
    <td>R$ {{ "%.2f"|format(quarto["preco"]) }}</td>
```

- `{% for quarto in quartos %}` → repete uma linha `<tr>` da tabela **para cada**
  quarto. É assim que a lista cresce sozinha conforme você cadastra.
- `{{ quarto["numero"] }}` → imprime o número (lembra do `row_factory` no `db.py`?
  É ele que permite escrever `quarto["numero"]`).
- `rotulos_tipo.get(quarto["tipo"], quarto["tipo"])` → busca a tradução; se não
  achar, usa o valor original (o segundo argumento é o "padrão").
- `"%.2f"|format(quarto["preco"])` → formata o preço com **2 casas decimais**
  (`250.0` vira `250.00`). O `|` é um **filtro** do Jinja2: pega o valor da esquerda
  e passa pela função da direita.

```html
<span class="badge badge-{{ quarto['status'] }}">
```

- Monta a classe CSS do "selo" de status: `badge-disponivel`, `badge-ocupado` ou
  `badge-manutencao`. Cada uma tem uma cor definida no `style.css`.

```html
<form method="post"
      action="{{ url_for('quartos.excluir', quarto_id=quarto['id']) }}"
      onsubmit="return confirm('Excluir o quarto {{ quarto['numero'] }}?');">
    <button type="submit" class="botao botao-pequeno botao-perigo">Excluir</button>
</form>
```

O botão **Excluir** precisa ser um formulário **POST**, não um link:

- Links (`<a>`) são sempre **GET** e servem para *ver* coisas. **Apagar altera
  dados**, então usamos um `<form method="post">`. Boa prática: ações que mudam
  dados nunca vão por GET.
- `onsubmit="return confirm(...)"` → um toque de JavaScript que abre a caixinha
  "Tem certeza?". Se a pessoa cancelar, o envio é abortado.
- `url_for('quartos.excluir', quarto_id=quarto['id'])` → gera a URL da rota
  `excluir` **com o id daquele quarto** encaixado no lugar do `<int:quarto_id>`.

---

## 6. `templates/quartos_form.html` — o formulário

O mesmo arquivo serve para **criar** e **editar**. O truque está no começo:

```html
{% if quarto and quarto["id"] %}
    {% set titulo = "Editar quarto" %}
    {% set acao = url_for("quartos.atualizar", quarto_id=quarto["id"]) %}
{% else %}
    {% set titulo = "Novo quarto" %}
    {% set acao = url_for("quartos.criar") %}
{% endif %}
```

- Se recebemos um `quarto` **que já tem `id`** → estamos **editando**: o título vira
  "Editar quarto" e o formulário aponta (`acao`) para a rota `atualizar`.
- Senão → estamos **criando**: título "Novo quarto" e envio para a rota `criar`.
- Ou seja, a **mesma** tela se adapta. Menos código repetido.

```html
<form method="post" action="{{ acao }}" class="formulario">
```

- `method="post"` → vai enviar dados (Create ou Update).
- `action="{{ acao }}"` → para **qual** rota enviar (definido no `if` acima).

```html
<label for="numero">Número</label>
<input type="text" id="numero" name="numero" required
       value="{{ quarto['numero'] if quarto else '' }}">
```

- `name="numero"` → **este** nome é o que chega no `quartos.py` como
  `request.form.get("numero")`. Se os nomes não baterem, o dado se perde. É o elo
  entre o HTML e o Python.
- `required` → o navegador nem deixa enviar se estiver vazio (uma primeira camada
  de validação; a validação "de verdade" continua sendo a do servidor).
- `value="{{ quarto['numero'] if quarto else '' }}"` → se estamos editando (ou
  reexibindo após erro), o campo já vem **preenchido**; senão, vem **vazio**.

```html
<select id="tipo" name="tipo">
    {% for opcao in tipos %}
    <option value="{{ opcao }}"
        {% if quarto and quarto["tipo"] == opcao %}selected{% endif %}>
        {{ rotulos_tipo[opcao] }}
    </option>
    {% endfor %}
</select>
```

- `<select>` é a **caixa de seleção** (menu suspenso). Cada `<option>` é uma opção.
- `{% for opcao in tipos %}` → cria uma opção para cada valor da lista `TIPOS` que
  o `quartos.py` mandou. Assim, se um dia você adicionar um tipo novo no Python, o
  menu se atualiza sozinho.
- `{% if quarto and quarto["tipo"] == opcao %}selected{% endif %}` → marca como
  **selecionada** a opção que bate com o tipo atual do quarto (importante ao
  editar, para o menu já mostrar o valor certo).

O bloco do `status` funciona igualzinho.

```html
<div class="acoes-form">
    <button type="submit" class="botao">Salvar</button>
    <a class="botao botao-secundario" href="{{ url_for('quartos.index') }}">Cancelar</a>
</div>
```

- **Salvar** é um `<button type="submit">`: envia o formulário.
- **Cancelar** é um link comum de volta à lista — não envia nada.

---

## 7. `usuarios.py` e os templates de usuário

Aqui está a melhor parte da separação em blueprints: **você já entende usuários**.

O `usuarios.py` é uma **cópia da mesma estrutura** do `quartos.py`, só que mais
simples (o usuário tem apenas `nome` e `email`, sem tipo/preço/status). Ele:

- cria seu próprio blueprint: `bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")`;
- tem as **mesmas seis rotas** de CRUD (`index`, `novo`, `criar`, `editar`,
  `atualizar`, `excluir`), com o mesmo formato — mais duas para escolher quarto
  (seção 8);
- tem um validador `_validar_usuario` que checa nome e e-mail;
- usa `email TEXT NOT NULL UNIQUE` no banco → o tratamento de `IntegrityError` vira
  a mensagem "Já existe um usuário com esse e-mail" (igualzinho ao número do quarto).

Um detalhe do validador do e-mail vale destacar:

```python
if not email:
    erros.append("O e-mail é obrigatório.")
elif "@" not in email or "." not in email:
    erros.append("Informe um e-mail válido.")
```

- Isto é uma checagem **simples** (só exige um `@` e um `.`). Validar e-mail "de
  verdade" é surpreendentemente difícil, e a checagem definitiva é **enviar um
  e-mail de confirmação**. Para o nosso objetivo didático, essa verificação básica
  é suficiente — mas é bom você saber que ela não garante que o e-mail exista.

Os templates `usuarios_index.html` e `usuarios_form.html` são versões enxutas dos
de quartos, com as colunas/campos Nome e E-mail e os `url_for` apontando para o
blueprint `usuarios` (ex: `url_for('usuarios.novo')`).

> **A grande lição:** foi só criar `usuarios.py` + dois templates e "plugar" o
> blueprint no `app.py`. **Nada** do código de quartos precisou mudar. Essa é a
> vantagem de separar responsabilidades: cada parte cresce sem atrapalhar as outras.

---

## 8. Escolher um quarto: ligando as duas tabelas

Esta é a primeira vez que **usuário e quarto se conectam**. O `usuarios.py` ganhou
duas rotas para isso.

**A tela de escolha** (mostra só os quartos livres):

```python
@bp.route("/<int:usuario_id>/escolher-quarto")
def escolher_quarto(usuario_id):
    conexao = db.get_db()
    usuario = conexao.execute(
        "SELECT * FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()
    if usuario is None:
        flash("Usuário não encontrado.", "erro")
        return redirect(url_for("usuarios.index"))

    disponiveis = conexao.execute(
        "SELECT * FROM quartos WHERE status = 'disponivel' ORDER BY numero"
    ).fetchall()
    return render_template(
        "usuarios_escolher_quarto.html", usuario=usuario, quartos=disponiveis
    )
```

- O `WHERE status = 'disponivel'` é o que garante que o dropdown mostre **apenas**
  quartos livres. Repare que aqui uma rota de **usuários** consulta a tabela de
  **quartos** — os blueprints são separados, mas ambos usam o mesmo banco.

**A confirmação** (grava a escolha):

```python
@bp.route("/<int:usuario_id>/escolher-quarto", methods=["POST"])
def confirmar_quarto(usuario_id):
    conexao = db.get_db()
    quarto_id = request.form.get("quarto_id")

    conexao.execute(
        "UPDATE usuarios SET quarto_id = ? WHERE id = ?", (quarto_id, usuario_id)
    )
    conexao.execute(
        "UPDATE quartos SET status = 'ocupado' WHERE id = ?", (quarto_id,)
    )
    conexao.commit()

    flash("Quarto escolhido com sucesso.", "sucesso")
    return redirect(url_for("usuarios.index"))
```

- São **dois** `UPDATE`: um liga o quarto ao usuário (grava o `quarto_id`), o outro
  marca o quarto como ocupado. Os dois só valem depois do `commit()`.
- **Chave estrangeira:** a coluna `quarto_id` guarda o `id` de um quarto. É assim
  que uma linha "aponta" para outra tabela.

**Mostrando o quarto na lista** — a rota `index` foi ajustada para usar um **JOIN**:

```python
usuarios = db.get_db().execute(
    "SELECT u.*, q.numero AS quarto_numero "
    "FROM usuarios u "
    "LEFT JOIN quartos q ON q.id = u.quarto_id "
    "ORDER BY u.nome"
).fetchall()
```

- Um **JOIN** combina duas tabelas relacionadas numa consulta só. Aqui, para cada
  usuário, pegamos também o `numero` do quarto que ele escolheu.
- É um `LEFT JOIN` (e não só `JOIN`) para trazer **todos** os usuários, inclusive os
  que ainda não escolheram — nesses, `quarto_numero` vem vazio e a tela mostra "—".

> **Simplificações propositais:** não conferimos se o quarto continua disponível na
> hora de confirmar, nem liberamos o quarto anterior quando o usuário troca. São
> exercícios no `GUIA.md` (seção 10). Repare que "fazer funcionar" e "fazer robusto"
> são etapas diferentes — começar simples e endurecer depois é uma forma legítima
> (e comum) de trabalhar.

---

## E agora?

Você leu o projeto inteiro. Um bom próximo passo é **fazer uma mudança pequena** e
acompanhar o efeito em todas as camadas. Veja os exercícios no fim do
[`GUIA.md`](GUIA.md) — comece pelo de adicionar o campo `descricao`, seguindo o
caminho: `schema.sql` → `quartos_form.html` → `quartos.py` (INSERT/UPDATE) →
`quartos_index.html`.
