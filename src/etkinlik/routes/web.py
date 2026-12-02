"""Web arayüzü (Jinja2 şablonları)."""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import services
from ..db import get_db
from ..errors import ServiceError, ValidationError
from ..services.validation import DATE_FORMAT, local_now

web_bp = Blueprint("web", __name__)

TR_MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
             "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]  # fmt: skip
TR_DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


@web_bp.app_template_filter()
def tr_date(value: str) -> dict:
    """'2026-12-12T19:00' -> gün, ay adı, hafta günü ve saat."""
    dt = datetime.fromisoformat(value)
    month = TR_MONTHS[dt.month - 1]
    return {
        "day": dt.day,
        "month": month,
        "weekday": TR_DAYS[dt.weekday()],
        "time": f"{dt:%H:%M}",
        "date": f"{dt.day} {month} {dt.year}",
    }


@web_bp.app_template_filter()
def event_status(event: dict) -> tuple[str, str]:
    """Kart rengi ve etiketi (%80 dolunca 'Son N yer')."""
    if event["is_past"]:
        return "past", "Sona erdi"
    if event["is_full"]:
        return "full", "Dolu"
    if event["registered_count"] * 5 >= event["capacity"] * 4:
        return "low", f"Son {event['remaining_seats']} yer"
    return "open", "Kayıt açık"


def _flash_error(exc: ServiceError) -> None:
    flash(" ".join([exc.message, *exc.details.values()]), "error")


def _render_event_form(form: dict, errors: dict, status: int = 200):
    # min_date: tarih seçicide geçmiş gün seçilemesin (asıl kontrol sunucuda)
    return render_template(
        "event_form.html", form=form, errors=errors, min_date=local_now().strftime(DATE_FORMAT)
    ), status


@web_bp.get("/")
def index():
    query = request.args.get("q", "").strip()
    events = services.list_events(get_db(), query)
    # Yaklaşanlar üstte (en yakın önce), geçmişler altta (en yeni önce)
    upcoming = [e for e in events if not e["is_past"]]
    past = [e for e in reversed(events) if e["is_past"]]
    return render_template("index.html", upcoming=upcoming, past=past, total=len(events), query=query)


@web_bp.route("/events/new", methods=["GET", "POST"])
def new_event():
    if request.method == "GET":
        return _render_event_form(form={}, errors={})
    form = request.form.to_dict()
    try:
        event = services.create_event(get_db(), form)
    except ValidationError as exc:
        flash("Etkinlik oluşturulamadı. Lütfen işaretli alanları düzeltin.", "error")
        return _render_event_form(form=form, errors=exc.details, status=400)
    flash(f"“{event['title']}” etkinliği oluşturuldu.", "success")
    return redirect(url_for("web.event_detail", event_id=event["id"]))


@web_bp.get("/events/<int:event_id>")
def event_detail(event_id: int):
    conn = get_db()
    event = services.get_event(conn, event_id)
    return render_template(
        "event_detail.html", event=event, registrations=services.list_registrations(conn, event_id)
    )


@web_bp.post("/events/<int:event_id>/register")
def register(event_id: int):
    conn = get_db()
    services.get_event(conn, event_id)  # etkinlik yoksa 404
    try:
        services.register_participant(conn, event_id, request.form.to_dict())
        flash("Kaydınız alındı. Etkinlikte görüşürüz!", "success")
    except ServiceError as exc:
        _flash_error(exc)
    return redirect(url_for("web.event_detail", event_id=event_id))


@web_bp.post("/events/<int:event_id>/cancel")
def cancel(event_id: int):
    conn = get_db()
    services.get_event(conn, event_id)
    try:
        services.cancel_registration(conn, event_id, request.form.get("email"), request.form.get("full_name"))
        flash("Kaydınız iptal edildi.", "success")
    except ServiceError as exc:
        _flash_error(exc)
    return redirect(url_for("web.event_detail", event_id=event_id))
