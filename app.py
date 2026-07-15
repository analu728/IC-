"""Ponto de entrada: monta o app Flask e registra os blueprints.

Cada entidade (quartos, usuários) tem suas rotas em um módulo próprio
(um "blueprint"). Este arquivo apenas cria a aplicação, liga o banco de
dados e "pluga" esses blueprints.
"""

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


if __name__ == "__main__":
    app.run(debug=True)
