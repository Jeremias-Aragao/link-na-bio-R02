import csv
from io import StringIO
from datetime import datetime, timedelta

from flask import Blueprint, Response, flash, redirect, render_template, request, url_for
from sqlalchemy import func

from app.auth.routes import admin_required
from app.extensions import db
from app.models import BannerConfig, Click, Lead, LinkButton, Visit

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")
CATEGORIES = ["contatos", "servicos", "funil", "marca"]

@admin_bp.route("/")
@admin_required
def dashboard():
    total_visits = Visit.query.count()
    total_clicks = Click.query.count()

    top_links = (db.session.query(LinkButton.title, func.count(Click.id).label("total"))
                 .join(Click, Click.link_id == LinkButton.id)
                 .group_by(LinkButton.id)
                 .order_by(func.count(Click.id).desc())
                 .limit(10)
                 .all())

    days = 30 if int(request.args.get("days", 7)) == 30 else 7
    start_date = datetime.utcnow() - timedelta(days=days)
    visits_by_day = (db.session.query(func.date(Visit.created_at).label("day"), func.count(Visit.id).label("total"))
                     .filter(Visit.created_at >= start_date)
                     .group_by(func.date(Visit.created_at))
                     .order_by(func.date(Visit.created_at).asc())
                     .all())

    links = LinkButton.query.order_by(LinkButton.category.asc(), LinkButton.order.asc(), LinkButton.id.asc()).all()
    leads = Lead.query.order_by(Lead.created_at.desc()).limit(200).all()

    banner = BannerConfig.query.first()
    if not banner:
        banner = BannerConfig()
        db.session.add(banner); db.session.commit()

    return render_template("admin/dashboard.html", total_visits=total_visits, total_clicks=total_clicks,
                           top_links=top_links, visits_by_day=visits_by_day, links=links, leads=leads,
                           categories=CATEGORIES, banner=banner, selected_days=days)

@admin_bp.route("/links/create", methods=["POST"])
@admin_required
def create_link():
    title = (request.form.get("title") or "").strip()
    url = (request.form.get("url") or "").strip()
    if not title or not url:
        flash("Título e URL são obrigatórios.", "error")
        return redirect(url_for("admin.dashboard"))

    link = LinkButton(
        title=title,
        description=(request.form.get("description") or "").strip() or None,
        url=url,
        category=request.form.get("category") or "contatos",
        order=int(request.form.get("order") or 0),
        is_active=bool(request.form.get("is_active")),
        is_featured=bool(request.form.get("is_featured")),
    )
    db.session.add(link); db.session.commit()
    flash("Botão criado.", "success")
    return redirect(url_for("admin.dashboard"))

@admin_bp.route("/links/<int:link_id>/update", methods=["POST"])
@admin_required
def update_link(link_id: int):
    link = LinkButton.query.get_or_404(link_id)
    link.title = (request.form.get("title") or link.title).strip()
    link.description = (request.form.get("description") or "").strip() or None
    link.url = (request.form.get("url") or link.url).strip()
    link.category = request.form.get("category") or link.category
    link.order = int(request.form.get("order") or link.order)
    link.is_active = bool(request.form.get("is_active"))
    link.is_featured = bool(request.form.get("is_featured"))
    db.session.commit()
    flash("Botão atualizado.", "success")
    return redirect(url_for("admin.dashboard"))

@admin_bp.route("/links/<int:link_id>/delete", methods=["POST"])
@admin_required
def delete_link(link_id: int):
    link = LinkButton.query.get_or_404(link_id)
    db.session.delete(link); db.session.commit()
    flash("Botão removido.", "success")
    return redirect(url_for("admin.dashboard"))

@admin_bp.route("/banner", methods=["POST"])
@admin_required
def update_banner():
    banner = BannerConfig.query.first()
    if not banner:
        banner = BannerConfig()
        db.session.add(banner)
    banner.text = (request.form.get("text") or "").strip()[:140]
    banner.is_active = bool(request.form.get("is_active"))
    db.session.commit()
    flash("Banner atualizado.", "success")
    return redirect(url_for("admin.dashboard"))

@admin_bp.route("/leads/export")
@admin_required
def export_leads_csv():
    leads = Lead.query.order_by(Lead.created_at.desc()).all()
    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id","name","whatsapp","email","created_at"])
    for lead in leads:
        writer.writerow([lead.id, lead.name, lead.whatsapp, lead.email, lead.created_at.isoformat()])
    return Response(buffer.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition":"attachment; filename=leads.csv"})
