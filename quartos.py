"""Rotas do CRUD de quartos (Blueprint)."""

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

TIPOS = ["solteiro", "casal", "suite"]
STATUS = ["disponivel", "ocupado", "manutencao"]

bp = Blueprint("quartos", __name__, url_prefix="/quartos")


def _validar(form):
    """Valida o formulário. Retorna (dados, erros)."""
    numero = (form.get("numero") or "").strip()
    tipo = (form.get("tipo") or "").strip()
    preco_raw = (form.get("preco") or "").strip()
    status = (form.get("status") or "").strip()

    erros = []

    if not numero:
        erros.append("O número do quarto é obrigatório.")
    if tipo not in TIPOS:
        erros.append("Tipo inválido.")
    if status not in STATUS:
        erros.append("Status inválido.")

    preco = None
    try:
        preco = float(preco_raw.replace(",", "."))
        if preco < 0:
            erros.append("O preço não pode ser negativo.")
    except ValueError:
        erros.append("Informe um preço numérico válido.")

    dados = {
        "numero": numero,
        "tipo": tipo,
        "preco": preco if preco is not None else preco_raw,
        "status": status,
    }
    return dados, erros


@bp.route("/")
def index():
    quartos = db.get_db().execute(
        "SELECT * FROM quartos ORDER BY numero"
    ).fetchall()
    return render_template("quartos_index.html", quartos=quartos)


@bp.route("/novo")
def novo():
    return render_template(
        "quartos_form.html",
        quarto=None,
        tipos=TIPOS,
        status_opcoes=STATUS,
    )


@bp.route("/", methods=["POST"])
def criar():
    dados, erros = _validar(request.form)
    if erros:
        for erro in erros:
            flash(erro, "erro")
        return render_template(
            "quartos_form.html", quarto=dados, tipos=TIPOS, status_opcoes=STATUS
        )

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


@bp.route("/<int:quarto_id>", methods=["POST"])
def atualizar(quarto_id):
    conexao = db.get_db()
    quarto = conexao.execute(
        "SELECT * FROM quartos WHERE id = ?", (quarto_id,)
    ).fetchone()
    if quarto is None:
        flash("Quarto não encontrado.", "erro")
        return redirect(url_for("quartos.index"))

    dados, erros = _validar(request.form)
    if erros:
        for erro in erros:
            flash(erro, "erro")
        dados["id"] = quarto_id
        return render_template(
            "quartos_form.html", quarto=dados, tipos=TIPOS, status_opcoes=STATUS
        )

    try:
        conexao.execute(
            "UPDATE quartos SET numero = ?, tipo = ?, preco = ?, status = ? "
            "WHERE id = ?",
            (
                dados["numero"],
                dados["tipo"],
                dados["preco"],
                dados["status"],
                quarto_id,
            ),
        )
        conexao.commit()
    except sqlite3.IntegrityError:
        flash("Já existe um quarto com esse número.", "erro")
        dados["id"] = quarto_id
        return render_template(
            "quartos_form.html", quarto=dados, tipos=TIPOS, status_opcoes=STATUS
        )

    flash("Quarto atualizado com sucesso.", "sucesso")
    return redirect(url_for("quartos.index"))


@bp.route("/<int:quarto_id>/excluir", methods=["POST"])
def excluir(quarto_id):
    conexao = db.get_db()
    conexao.execute("DELETE FROM quartos WHERE id = ?", (quarto_id,))
    conexao.commit()
    flash("Quarto excluído com sucesso.", "sucesso")
    return redirect(url_for("quartos.index"))
