"""Web arayüzü (Jinja2 şablonları)."""

from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import services
from ..db import get_db
from ..errors import ServiceError, ValidationError
from ..logging_config import log_rejected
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
    """Doluluk etiketi ve rengi (%80 dolunca 'Son N yer')."""
    if event["is_past"]:
        return "past", "Kayıt kapandı"
    if event["is_full"]:
        return "full", "Kontenjan dolu"
    if event["remaining_seats"] <= event["capacity"] / 5:
        return "low", f"Son {event['remaining_seats']} yer"
    return "open", f"{event['remaining_seats']} yer var"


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
    try:
        event = services.create_event(get_db(), request.form)
    except ValidationError as exc:
        log_rejected(exc)
        flash("Etkinlik oluşturulamadı. Lütfen işaretli alanları düzeltin.", "error")
        return _render_event_form(form=request.form, errors=exc.details, status=400)
    flash(f"“{event['title']}” etkinliği oluşturuldu.", "success")
    return redirect(url_for("web.event_detail", event_id=event["id"]))


def _render_detail(event_id: int, action: str = "", error: ServiceError | None = None):
    """Detay sayfası. Form reddedildiyse (action: register/cancel) yazılanlar ve hatalar formda kalır."""
    event = services.get_event(get_db(), event_id)  # etkinlik yoksa 404
    if error:
        log_rejected(error)
        flash(error.message, "error")
    return render_template(
        "event_detail.html",
        event=event,
        registrations=services.list_registrations(get_db(), event_id),
        action=action,
        form=request.form,
        errors=error.details if error else {},
    ), error.status_code if error else 200


@web_bp.get("/events/<int:event_id>")
def event_detail(event_id: int):
    return _render_detail(event_id)


@web_bp.get("/events/<int:event_id>/<any(register, cancel):action>")
def form_address(event_id: int, action: str):
    # Hatalı formdan sonra adres çubuğunda bu adres kalıyor, yeniden açılınca etkinliğe dönsün
    return redirect(url_for("web.event_detail", event_id=event_id))


@web_bp.post("/events/<int:event_id>/register")
def register(event_id: int):
    try:
        services.register_participant(get_db(), event_id, request.form)
    except ServiceError as exc:
        return _render_detail(event_id, "register", exc)
    flash("Kaydınız alındı. Gelemezseniz bu sayfadan iptal edebilirsiniz.", "registered")
    return redirect(url_for("web.event_detail", event_id=event_id))


@web_bp.post("/events/<int:event_id>/cancel")
def cancel(event_id: int):
    try:
        services.cancel_registration(get_db(), event_id, request.form)
    except ServiceError as exc:
        return _render_detail(event_id, "cancel", exc)
    flash("Kaydınız iptal edildi.", "success")
    return redirect(url_for("web.event_detail", event_id=event_id))
