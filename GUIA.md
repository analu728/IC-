# Guia do Projeto — CRUD de Quartos de Hotel

> Material de apoio para alunos do **1º período de Ciência da Computação**.
> Este documento explica, do zero, **o que** é este projeto, **quais conceitos**
> ele usa, **quais ferramentas** foram escolhidas e **como** tudo se encaixa.

---

## 1. O que este projeto faz?

É uma pequena **aplicação web** para cadastrar quartos de um hotel. Pela tela do
navegador, o usuário consegue:

- **ver** a lista de quartos cadastrados;
- **cadastrar** um novo quarto;
- **editar** um quarto existente;
- **excluir** um quarto.

Cada quarto tem quatro informações: **número**, **tipo** (solteiro/casal/suíte),
**preço da diária** e **status** (disponível/ocupado/manutenção).

---

## 2. Conceitos fundamentais

Antes de olhar o código, é importante entender algumas ideias. Se você nunca viu
esses termos, leia esta seção com calma — o resto do guia depende dela.

### 2.1. Aplicação web e o modelo cliente–servidor

Uma aplicação web funciona com **duas partes** conversando:

```
        requisição HTTP (o pedido)  ───►
   ┌─────────────┐                     ┌─────────────┐
   │  NAVEGADOR  │                     │   SERVIDOR  │
   │  (cliente)  │                     │ (nosso app) │
   └─────────────┘                     └─────────────┘
        ◄───  resposta HTTP (uma página HTML)
```

> As **duas** mensagens trafegam por HTTP (veja a seção 2.2). O que muda é o
> conteúdo: a resposta, no nosso app, carrega uma **página HTML** para o navegador
> exibir.

- **Cliente**: o navegador (Chrome, Firefox...). Ele **pede** páginas e **mostra**
  o resultado para a pessoa.
- **Servidor**: o nosso programa em Python. Ele **recebe** os pedidos, **processa**
  (busca dados, salva, apaga) e **responde**.

Os dois trocam mensagens por um "idioma" combinado chamado **HTTP**.

### 2.2. HTTP, URLs e os métodos GET e POST

**HTTP** é o protocolo (o conjunto de regras) que o navegador e o servidor usam
para conversar. Todo pedido tem:

- uma **URL** (o endereço), por exemplo `http://127.0.0.1:5000/quartos/novo`;
- um **método**, que diz a *intenção* do pedido. Os dois que usamos:
  - **GET** → "me **mostre** uma página" (ex: abrir a lista, abrir um formulário);
  - **POST** → "estou **enviando dados** para você guardar/processar" (ex: enviar
    o formulário de cadastro).

> `127.0.0.1` é o endereço do "meu próprio computador" (também chamado
> `localhost`). `5000` é a **porta** — como se fosse a "sala" onde o servidor
> está atendendo.

### 2.3. Frontend e Backend

- **Frontend** ("parte da frente"): o que o usuário **vê e clica** — as páginas
  HTML e o visual feito com CSS.
- **Backend** ("parte de trás"): a **lógica** que roda no servidor — receber
  pedidos, validar dados, falar com o banco de dados. É o nosso código Python.

### 2.4. O que é um CRUD

**CRUD** é a sigla das quatro operações básicas sobre dados. É um dos padrões mais
comuns em toda a programação:

| Letra | Inglês     | Português  | No nosso app                    |
|-------|------------|------------|---------------------------------|
| **C** | Create     | Criar      | Cadastrar um quarto             |
| **R** | Read       | Ler        | Listar os quartos               |
| **U** | Update     | Atualizar  | Editar um quarto                |
| **D** | Delete     | Apagar     | Excluir um quarto               |

Quase todo sistema (rede social, banco, loja online) é, no fundo, um CRUD de
alguma coisa.

### 2.5. Banco de dados e SQL

Precisamos guardar os quartos em algum lugar que **não se perca** quando o
programa fecha. Para isso usamos um **banco de dados**: um programa especializado
em armazenar e organizar informação de forma **persistente** (ou seja, salva em
disco, sobrevive ao desligar o computador).

Os dados ficam organizados em **tabelas**, parecidas com uma planilha:

```
Tabela "quartos"
┌────┬────────┬──────────┬────────┬─────────────┐
│ id │ numero │ tipo     │ preco  │ status      │
├────┼────────┼──────────┼────────┼─────────────┤
│ 1  │ 101    │ casal    │ 250.00 │ disponivel  │
│ 2  │ 102    │ solteiro │ 150.00 │ ocupado     │
└────┴────────┴──────────┴────────┴─────────────┘
```

Cada **linha** é um quarto (um "registro"); cada **coluna** é uma informação.

Para conversar com o banco usamos a linguagem **SQL** (Structured Query Language).
Alguns comandos que aparecem no projeto:

- `CREATE TABLE ...` → cria a tabela;
- `INSERT INTO ...` → insere uma linha nova (Create);
- `SELECT ...` → lê linhas (Read);
- `UPDATE ...` → altera uma linha (Update);
- `DELETE ...` → apaga uma linha (Delete).

Repare que os comandos SQL batem exatamente com as letras do CRUD.

---

## 3. Ferramentas utilizadas

| Ferramenta   | O que é                          | Por que usamos aqui                                     |
|--------------|----------------------------------|---------------------------------------------------------|
| **Python**   | Linguagem de programação         | Escreve toda a lógica do servidor (o backend)           |
| **Flask**    | *Framework* web para Python      | Facilita receber pedidos HTTP e responder com páginas   |
| **SQLite**   | Banco de dados em um único arquivo | Guarda os quartos sem precisar instalar um servidor de banco |
| **Jinja2**   | *Template engine* (vem com Flask)| Monta páginas HTML misturando dados dentro do texto     |
| **HTML**     | Linguagem de marcação            | Descreve a **estrutura** das páginas (tabelas, formulários) |
| **CSS**      | Linguagem de estilo              | Define a **aparência** (cores, espaçamentos, botões)    |
| **venv**     | Ambiente virtual do Python       | Isola as bibliotecas do projeto das do resto do sistema |
| **Git**      | Sistema de controle de versão    | Guarda o histórico de mudanças do código                |

### Um pouco mais sobre cada uma

- **Framework** é um "conjunto de ferramentas prontas" que evita reinventar a roda.
  Sem o Flask, teríamos que escrever muito código de baixo nível só para o servidor
  entender um pedido HTTP. O Flask cuida disso e nos deixa focar na lógica.

- **SQLite** é especial porque o banco inteiro é **um arquivo** (`hotel.db`). Não
  precisa instalar nem ligar nenhum "servidor de banco de dados" — ótimo para
  aprender e para projetos pequenos.

- **Template**: em vez de escrever HTML fixo, escrevemos um HTML com "buracos"
  (`{{ ... }}`) que o Jinja2 preenche com dados reais na hora de responder. Assim a
  mesma página serve para 0, 1 ou 100 quartos.

- **Ambiente virtual (venv)**: uma "caixa" separada onde instalamos o Flask só para
  este projeto, sem bagunçar o Python do sistema.

---

## 4. Estrutura de arquivos

Este projeto tem **duas entidades**: quartos e usuários. Para o código não virar
uma bagunça, cada uma tem suas rotas em um arquivo próprio — um **Blueprint** do
Flask (veja o box abaixo).

```
projeto/
├── app.py              # Ponto de entrada: cria o app e "pluga" os blueprints
├── quartos.py          # Rotas do CRUD de quartos (blueprint "quartos")
├── usuarios.py         # Rotas do CRUD de usuários (blueprint "usuarios")
├── db.py               # Cuida da conexão com o banco de dados
├── schema.sql          # Comandos SQL que criam as tabelas
├── requirements.txt    # Lista de bibliotecas que o projeto precisa (Flask)
├── README.md           # Instruções rápidas de como rodar
├── GUIA.md             # Este documento
├── WALKTHROUGH.md      # Leitura guiada do código, linha a linha
├── .gitignore          # Diz ao Git quais arquivos NÃO versionar
├── hotel.db            # O banco de dados (criado automaticamente ao rodar)
│
├── static/
│   └── style.css       # A aparência do site (CSS)
│
└── templates/
    ├── base.html                    # "Molde" comum a todas as páginas
    ├── quartos_index.html           # Lista de quartos
    ├── quartos_form.html            # Formulário de quarto (criar E editar)
    ├── usuarios_index.html          # Lista de usuários
    ├── usuarios_form.html           # Formulário de usuário (criar E editar)
    └── usuarios_escolher_quarto.html  # Escolher um quarto disponível
```

Uma boa prática que o projeto segue: **separar responsabilidades**. Cada arquivo
tem um papel claro. Isso deixa o código mais fácil de entender e de mudar.

> **O que é um Blueprint?** É um jeito do Flask de agrupar rotas relacionadas em um
> módulo separado, que depois é "plugado" no app principal. Sem isso, as rotas de
> quartos e de usuários ficariam todas amontoadas em um único `app.py` gigante —
> difícil de ler e de mexer. Com blueprints, quem for mexer em usuários abre o
> `usuarios.py` e pronto. É a mesma ideia de "cada coisa no seu lugar".

### 4.1. `app.py` — o ponto de entrada

Ele **não** guarda mais as rotas. Seu papel agora é **montar a aplicação**: criar
o app Flask, ligar o banco de dados e registrar (plugar) os dois blueprints.

```python
def criar_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-secret-troque-em-producao"
    db.init_app(app)
    app.register_blueprint(quartos.bp)
    app.register_blueprint(usuarios.bp)
    ...
```

### 4.2. `quartos.py` e `usuarios.py` — as rotas (a lógica)

É aqui que ficam as **rotas**. Uma rota liga uma URL a um pedaço de código que
roda quando alguém acessa aquela URL. Exemplo (de `quartos.py`):

```python
@bp.route("/")
def index():
    quartos = db.get_db().execute("SELECT * FROM quartos ORDER BY numero").fetchall()
    return render_template("quartos_index.html", quartos=quartos)
```

Lendo em português: *"quando alguém abrir a página inicial de quartos, busque
todos os quartos no banco e devolva a página `quartos_index.html` já preenchida."*

Como este blueprint foi criado com `url_prefix="/quartos"`, a rota `/` acima na
verdade responde em **`/quartos`**. As rotas de quartos:

| Método | URL                          | O que faz                    | CRUD   |
|--------|------------------------------|------------------------------|--------|
| GET    | `/quartos`                   | Mostra a lista               | Read   |
| GET    | `/quartos/novo`              | Mostra o formulário vazio    | –      |
| POST   | `/quartos`                   | Salva um quarto novo         | Create |
| GET    | `/quartos/<id>/editar`       | Mostra o formulário preenchido | –    |
| POST   | `/quartos/<id>`              | Salva as alterações          | Update |
| POST   | `/quartos/<id>/excluir`      | Apaga o quarto               | Delete |

O `usuarios.py` tem as **mesmas seis rotas** de CRUD, trocando `/quartos` por
`/usuarios` e os campos do quarto pelos do usuário (nome e e-mail) — mais duas
rotas para **escolher um quarto** (veja a seção 6). A página inicial (`/`) apenas
**redireciona** para `/quartos`.

Esses arquivos também fazem a **validação** dos dados: antes de salvar, conferem
se os campos obrigatórios foram preenchidos, se o preço é um número, se o e-mail
tem formato válido, etc. Se algo estiver errado, mostram uma mensagem e **não**
salvam. Validar a entrada é uma regra de ouro: **nunca confie cegamente no que o
usuário digitou.**

### 4.3. `db.py` — a ponte com o banco

Concentra o código que **abre** a conexão com o SQLite e **cria as tabelas** na
primeira execução (usando o `schema.sql`). Deixar isso separado das rotas é
outro exemplo de separação de responsabilidades.

### 4.4. `schema.sql` — o desenho das tabelas

Contém os comandos SQL que definem as tabelas `quartos` e `usuarios` (quais
colunas existem e suas regras). Repare em duas regras importantes (o exemplo é de
quartos, mas a ideia vale para as duas tabelas):

- `numero TEXT NOT NULL UNIQUE` → todo quarto **precisa** de um número e ele não
  pode se repetir (não existem dois quartos "101"). Na tabela de usuários, é o
  **e-mail** que é `UNIQUE`.
- `id INTEGER PRIMARY KEY AUTOINCREMENT` → cada linha ganha um **identificador
  único** automático (1, 2, 3...). É a **chave primária**, usada para localizar um
  registro específico na hora de editar ou excluir.

### 4.5. `templates/` — as páginas (frontend)

- **`base.html`** é o molde. Tem a **barra de navegação** (com os links Quartos e
  Usuários) e um "espaço vazio" onde as outras páginas se encaixam. Assim não
  repetimos o cabeçalho em cada página (princípio **DRY** — *Don't Repeat
  Yourself*, "não se repita").
- **`quartos_index.html`** / **`usuarios_index.html`** desenham as tabelas. Usam um
  **laço** do Jinja2 para repetir uma linha para cada registro:

  ```html
  {% for quarto in quartos %}
      <tr><td>{{ quarto["numero"] }}</td> ... </tr>
  {% endfor %}
  ```

- **`quartos_form.html`** / **`usuarios_form.html`** são os formulários. Cada um
  serve para **criar** e **editar**: se recebe um registro existente, vem
  preenchido; se não, vem vazio.

### 4.6. `static/style.css` — a aparência

Enquanto o HTML diz *"aqui tem uma tabela e um botão"*, o CSS diz *"a tabela tem
cantos arredondados, o botão é azul e fica mais escuro quando o mouse passa por
cima"*. É a **separação entre estrutura (HTML) e estilo (CSS)** — mais um exemplo
de separar responsabilidades.

---

## 5. Como tudo se conecta: o caminho de um pedido

Vamos seguir o que acontece quando o usuário **cadastra um quarto**:

```
1. Usuário clica em "Novo quarto"
        │  (GET /quartos/novo)
        ▼
2. quartos.py responde com quartos_form.html (formulário vazio)
        │
        ▼
3. Usuário preenche os campos e clica em "Salvar"
        │  (POST /quartos, levando os dados do formulário)
        ▼
4. quartos.py VALIDA os dados
        ├── inválidos → volta o formulário com uma mensagem de erro
        └── válidos → executa "INSERT INTO quartos ..." (SQL)
                          │
                          ▼
5. SQLite grava a nova linha no arquivo hotel.db  (dado persistido!)
        │
        ▼
6. quartos.py redireciona o navegador de volta para /quartos (a lista)
        │  (GET /quartos)
        ▼
7. quartos.py faz "SELECT * FROM quartos", monta quartos_index.html com o Jinja2
        │
        ▼
8. Navegador mostra a lista já com o novo quarto
```

Esse vai-e-volta (**requisição → processamento → resposta**) é o coração de
qualquer aplicação web. Cada operação do CRUD segue o mesmo padrão, mudando apenas
o comando SQL e a página de resposta.

---

## 6. Ligando as duas entidades: escolher um quarto

Até aqui, quartos e usuários viviam separados. Agora um usuário pode **escolher um
quarto disponível** — o primeiro momento em que as duas tabelas conversam.

Como funciona:

1. Na lista de usuários, cada linha tem o botão **"Escolher quarto"**.
2. Ele abre uma página com um menu (dropdown) contendo **apenas os quartos com
   status `disponivel`** (a rota filtra com `WHERE status = 'disponivel'`).
3. Ao confirmar, o `usuarios.py` faz **duas** atualizações no banco:
   - guarda o quarto escolhido no usuário (`UPDATE usuarios SET quarto_id = ?`);
   - marca o quarto como ocupado (`UPDATE quartos SET status = 'ocupado'`).

Dois conceitos novos aparecem aqui:

- **Chave estrangeira (*foreign key*):** a coluna `quarto_id` na tabela `usuarios`
  guarda o `id` de um quarto. É assim que um registro "aponta" para outro — a forma
  como bancos relacionais ligam tabelas.
- **JOIN:** para mostrar o *número* do quarto (e não o id) na lista de usuários, a
  consulta combina as duas tabelas:

  ```sql
  SELECT u.*, q.numero AS quarto_numero
  FROM usuarios u
  LEFT JOIN quartos q ON q.id = u.quarto_id
  ```

  O `LEFT JOIN` traz **todos** os usuários, mesmo os que ainda não escolheram quarto
  (nesse caso `quarto_numero` fica vazio, e a tela mostra "—").

> **E a migração?** Adicionar a coluna `quarto_id` a um banco que **já existe** não
> acontece com `CREATE TABLE IF NOT EXISTS` (essa instrução só cria tabelas novas).
> Por isso o `db.py` roda um `ALTER TABLE ... ADD COLUMN` quando percebe que a
> coluna ainda não existe. Esse tipo de "atualização de um banco existente" se chama
> **migração** — assunto importante em qualquer sistema de verdade.

Para manter o exemplo simples, deixamos de fora **de propósito**: conferir se o
quarto ainda está disponível na hora de confirmar e **liberar** o quarto anterior
quando o usuário troca. São ótimos exercícios (veja a seção 10).

---

## 7. Por que os dados não se perdem?

Quando o `INSERT` roda, o SQLite **escreve no arquivo `hotel.db`, no disco** — não
só na memória. Por isso, ao desligar e religar o computador, os quartos continuam
lá. Isso se chama **persistência**.

A memória (RAM) é apagada quando o programa fecha; o disco não. Guardar em banco de
dados (arquivo em disco) é o que garante que a informação sobreviva.

---

## 8. Como rodar o projeto

```bash
cd projeto

# 1. Cria um ambiente virtual isolado
python3 -m venv .venv
source .venv/bin/activate      # No Windows: .venv\Scripts\activate

# 2. Instala as bibliotecas listadas em requirements.txt (o Flask)
pip install -r requirements.txt

# 3. Liga o servidor
python app.py
```

Depois, abra o navegador em **http://127.0.0.1:5000**.
Para desligar o servidor, volte ao terminal e pressione **Ctrl + C**.

---

## 9. Glossário rápido

- **Backend**: parte do sistema que roda no servidor (a lógica em Python).
- **Frontend**: parte que o usuário vê (HTML + CSS).
- **Requisição (request)**: o pedido que o navegador manda ao servidor.
- **Resposta (response)**: o que o servidor devolve (normalmente uma página HTML).
- **Rota**: ligação entre uma URL e o código que a atende.
- **CRUD**: Create, Read, Update, Delete — as quatro operações sobre dados.
- **Banco de dados**: programa que guarda dados de forma organizada e persistente.
- **SQL**: linguagem para conversar com o banco de dados.
- **Tabela / linha / coluna**: como os dados ficam organizados no banco.
- **Chave primária**: identificador único de cada linha (aqui, o `id`).
- **Chave estrangeira**: coluna que guarda o `id` de uma linha de outra tabela,
  ligando as duas (aqui, `usuarios.quarto_id`).
- **JOIN**: consulta SQL que combina dados de duas tabelas relacionadas.
- **Migração**: alteração na estrutura de um banco que já existe (ex: adicionar
  uma coluna com `ALTER TABLE`).
- **Persistência**: propriedade de os dados sobreviverem ao fechar o programa.
- **Template**: HTML com "buracos" que são preenchidos com dados.
- **Framework**: conjunto de ferramentas prontas que acelera o desenvolvimento.
- **Validação**: conferir se os dados enviados pelo usuário estão corretos.
- **Ambiente virtual (venv)**: espaço isolado para as bibliotecas do projeto.

---

## 10. Ideias para os alunos praticarem

Sugestões de exercícios para evoluir o projeto e fixar os conceitos:

1. **Novo campo**: adicione uma coluna `descricao` ao quarto (mexer em
   `schema.sql`, `quartos_form.html`, `quartos_index.html` e no `INSERT`/`UPDATE`
   de `quartos.py`).
2. **Busca**: crie um campo de pesquisa para filtrar quartos por número.
3. **Ordenação**: permita ordenar a lista por preço (dica: mudar o `ORDER BY`).
4. **Validação extra**: impedir preço acima de um limite e mostrar mensagem.
5. **Contagem**: mostrar no topo quantos quartos estão disponíveis.
6. **Liberar quarto**: ao trocar de quarto (seção 6), deixar o quarto anterior
   de volta como `disponivel`.
7. **Escolha segura**: na hora de confirmar, conferir se o quarto ainda está
   disponível (outra pessoa pode tê-lo ocupado enquanto isso).

Ao fazer qualquer um deles, tente identificar: *qual parte do CRUD estou mexendo?
É frontend ou backend? Preciso mudar o banco (SQL)?* Essas perguntas ajudam a
enxergar a estrutura por trás do código.
