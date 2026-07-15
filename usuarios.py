"""Rotas do CRUD de usuários (Blueprint)."""

import sqlite3

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

import db

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


def _validar_usuario(form):
    """Valida o formulário de usuário. Retorna (dados, erros)."""
    nome = (form.get("nome") or "").strip()
    email = (form.get("email") or "").strip()

    erros = []

    if not nome:
        erros.append("O nome é obrigatório.")

    if not email:
        erros.append("O e-mail é obrigatório.")
    elif "@" not in email or "." not in email:
        erros.append("Informe um e-mail válido.")

    dados = {"nome": nome, "email": email}
    return dados, erros


@bp.route("/")
def index():
    # LEFT JOIN: traz o número do quarto escolhido (ou NULL se o usuário
    # ainda não escolheu nenhum).
    usuarios = db.get_db().execute(
        "SELECT u.*, q.numero AS quarto_numero "
        "FROM usuarios u "
        "LEFT JOIN quartos q ON q.id = u.quarto_id "
        "ORDER BY u.nome"
    ).fetchall()
    return render_template("usuarios_index.html", usuarios=usuarios)


@bp.route("/novo")
def novo():
    return render_template("usuarios_form.html", usuario=None)


@bp.route("/", methods=["POST"])
def criar():
    dados, erros = _validar_usuario(request.form)
    if erros:
        for erro in erros:
            flash(erro, "erro")
        return render_template("usuarios_form.html", usuario=dados)

    try:
        conexao = db.get_db()
        conexao.execute(
            "INSERT INTO usuarios (nome, email) VALUES (?, ?)",
            (dados["nome"], dados["email"]),
        )
        conexao.commit()
    except sqlite3.IntegrityError:
        flash("Já existe um usuário com esse e-mail.", "erro")
        return render_template("usuarios_form.html", usuario=dados)

    flash("Usuário cadastrado com sucesso.", "sucesso")
    return redirect(url_for("usuarios.index"))


@bp.route("/<int:usuario_id>/editar")
def editar(usuario_id):
    usuario = db.get_db().execute(
        "SELECT * FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()
    if usuario is None:
        flash("Usuário não encontrado.", "erro")
        return redirect(url_for("usuarios.index"))
    return render_template("usuarios_form.html", usuario=usuario)


@bp.route("/<int:usuario_id>", methods=["POST"])
def atualizar(usuario_id):
    conexao = db.get_db()
    usuario = conexao.execute(
        "SELECT * FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()
    if usuario is None:
        flash("Usuário não encontrado.", "erro")
        return redirect(url_for("usuarios.index"))

    dados, erros = _validar_usuario(request.form)
    if erros:
        for erro in erros:
            flash(erro, "erro")
        dados["id"] = usuario_id
        return render_template("usuarios_form.html", usuario=dados)

    try:
        conexao.execute(
            "UPDATE usuarios SET nome = ?, email = ? WHERE id = ?",
            (dados["nome"], dados["email"], usuario_id),
        )
        conexao.commit()
    except sqlite3.IntegrityError:
        flash("Já existe um usuário com esse e-mail.", "erro")
        dados["id"] = usuario_id
        return render_template("usuarios_form.html", usuario=dados)

    flash("Usuário atualizado com sucesso.", "sucesso")
    return redirect(url_for("usuarios.index"))


@bp.route("/<int:usuario_id>/excluir", methods=["POST"])
def excluir(usuario_id):
    conexao = db.get_db()
    conexao.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
    conexao.commit()
    flash("Usuário excluído com sucesso.", "sucesso")
    return redirect(url_for("usuarios.index"))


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


@bp.route("/<int:usuario_id>/escolher-quarto", methods=["POST"])
def confirmar_quarto(usuario_id):
    conexao = db.get_db()
    quarto_id = request.form.get("quarto_id")

    # Associa o quarto ao usuário e marca o quarto como ocupado.
    conexao.execute(
        "UPDATE usuarios SET quarto_id = ? WHERE id = ?", (quarto_id, usuario_id)
    )
    conexao.execute(
        "UPDATE quartos SET status = 'ocupado' WHERE id = ?", (quarto_id,)
    )
    conexao.commit()

    flash("Quarto escolhido com sucesso.", "sucesso")
    return redirect(url_for("usuarios.index"))
