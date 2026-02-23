import os
import click
from flask import Flask

from app.extensions import db
from app.models import LinkButton, User


def register_cli(app: Flask) -> None:
    @app.cli.command("create-admin")
    def create_admin():
        "Cria/atualiza o admin via env ADMIN_EMAIL/ADMIN_PASSWORD."
        email = (os.getenv("ADMIN_EMAIL") or "").strip().lower()
        password = os.getenv("ADMIN_PASSWORD") or ""
        if not email or not password:
            raise click.ClickException("Defina ADMIN_EMAIL e ADMIN_PASSWORD.")

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, is_admin=True)
            user.set_password(password)
            db.session.add(user)
        else:
            user.is_admin = True
            user.set_password(password)

        db.session.commit()
        click.echo(f"Admin pronto: {email}")

    @app.cli.command("seed-links")
    def seed_links():
        "Cria alguns botões padrão."
        samples = [
            ("WhatsApp", "Fale comigo agora", "https://wa.me/5581999999999", "contatos", 1, True),
            ("Instagram", "Me segue lá", "https://instagram.com/digitalaragao", "marca", 2, False),
        ]
        for title, desc, url, cat, order, feat in samples:
            exists = LinkButton.query.filter_by(title=title, category=cat).first()
            if not exists:
                db.session.add(
                    LinkButton(
                        title=title,
                        description=desc,
                        url=url,
                        category=cat,
                        order=order,
                        is_featured=feat,
                        is_active=True,
                    )
                )
        db.session.commit()
        click.echo("Links seedados.")
