"""REST API (JSON)."""

from flask import Blueprint, jsonify, request, url_for

from .. import services
from ..db import get_db
from ..errors import ValidationError

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("İstek gövdesi JSON nesnesi olmalıdır (Content-Type: application/json).")
    return data


@api_bp.get("/events")
def list_events():
    """F2: GET /api/events?q=arama"""
    events = services.list_events(get_db(), request.args.get("q"))
    return jsonify(count=len(events), events=events)


@api_bp.post("/events")
def create_event():
    """F1: POST /api/events  {title, location, event_date, capacity, description?}"""
    event = services.create_event(get_db(), _json_body())
    return jsonify(event=event), 201, {"Location": url_for("api.get_event", event_id=event["id"])}


@api_bp.get("/events/<int:event_id>")
def get_event(event_id: int):
    """F2: GET /api/events/<id> -> etkinlik ve katılımcı listesi"""
    conn = get_db()
    event = services.get_event(conn, event_id)
    return jsonify(event=event, registrations=services.list_registrations(conn, event_id))


@api_bp.post("/events/<int:event_id>/registrations")
def register(event_id: int):
    """F3 + F4: POST /api/events/<id>/registrations  {full_name, email}"""
    registration = services.register_participant(get_db(), event_id, _json_body())
    return jsonify(registration=registration), 201


@api_bp.post("/events/<int:event_id>/registrations/cancel")
def cancel(event_id: int):
    """F5: POST /api/events/<id>/registrations/cancel  {email, full_name}"""
    body = _json_body()
    services.cancel_registration(get_db(), event_id, body.get("email"), body.get("full_name"))
    return jsonify(message="Kayıt iptal edildi.")
