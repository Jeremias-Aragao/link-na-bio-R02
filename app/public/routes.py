from flask import Blueprint, flash, redirect, render_template, request, url_for
from app.extensions import db
from app.models import BannerConfig, Click, Lead, LinkButton, Visit
from app.services.tracking import extract_utms, hash_ip

public_bp = Blueprint("public", __name__)
CATEGORIES = ["contatos", "servicos", "funil", "marca"]

@public_bp.route("/")
def home():
    utms = extract_utms(request)
    visit = Visit(ip_hash=hash_ip(request), user_agent=request.user_agent.string, referer=request.referrer, **utms)
    db.session.add(visit); db.session.commit()

    links = (LinkButton.query.filter_by(is_active=True)
             .order_by(LinkButton.category.asc(), LinkButton.order.asc(), LinkButton.id.asc())
             .all())
    grouped_links = {cat: [l for l in links if l.category == cat] for cat in CATEGORIES}

    banner = BannerConfig.query.first()
    if not banner:
        banner = BannerConfig()
        db.session.add(banner); db.session.commit()

    return render_template("public/home.html", grouped_links=grouped_links, banner=banner, categories=CATEGORIES)

@public_bp.route("/go/<int:link_id>")
def track_click(link_id: int):
    link = LinkButton.query.get_or_404(link_id)
    utms = extract_utms(request)
    click = Click(link_id=link.id, ip_hash=hash_ip(request), user_agent=request.user_agent.string, referer=request.referrer, **utms)
    db.session.add(click); db.session.commit()
    return redirect(link.url)

@public_bp.route("/leads", methods=["POST"])
def create_lead():
    name = (request.form.get("name") or "").strip()
    whatsapp = (request.form.get("whatsapp") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    if not name or not whatsapp or not email or "@" not in email:
        flash("Preencha nome, WhatsApp e e-mail corretamente.", "error")
        return redirect(url_for("public.home"))
    db.session.add(Lead(name=name, whatsapp=whatsapp, email=email))
    db.session.commit()
    flash("Cadastro enviado! ✅", "success")
    return redirect(url_for("public.home"))
