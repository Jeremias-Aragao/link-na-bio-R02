import os
from functools import wraps
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from app.extensions import db
from app.models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            flash("Faça login para continuar.", "error")
            return redirect(url_for("auth.login", next=request.path))
        user = User.query.get(user_id)
        if not user or not user.is_admin:
            flash("Acesso negado.", "error")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapper

@auth_bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Credenciais inválidas.", "error")
            return render_template("auth/login.html")
        session["user_id"] = user.id
        flash("Login realizado.", "success")
        nxt = request.args.get("next") or url_for("admin.dashboard")
        return redirect(nxt)
    return render_template("auth/login.html")

@auth_bp.route("/logout")
def logout():
    session.pop("user_id", None)
    flash("Você saiu.", "success")
    return redirect(url_for("public.home"))

def ensure_bootstrap_admin() -> None:
    if User.query.filter_by(is_admin=True).first():
        return
    email = (os.getenv("ADMIN_EMAIL") or "").strip().lower()
    password = os.getenv("ADMIN_PASSWORD") or ""
    if not email or not password:
        return
    user = User(email=email, is_admin=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
