from flask import request, jsonify, Response
from flask_jwt_extended import get_jwt_identity
from app.services import lead_service


def create_lead():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = lead_service.create_lead(user_id, data)
    return jsonify(payload), status


def list_leads():
    user_id = int(get_jwt_identity())
    filters = {
        "search": request.args.get("search"),
        "status": request.args.get("status"),
        "location": request.args.get("location"),
        "business_category": request.args.get("business_category"),
        "sort_by": request.args.get("sort_by", "created_at"),
        "sort_dir": request.args.get("sort_dir", "desc"),
        "page": request.args.get("page", 1),
        "per_page": request.args.get("per_page", 10),
    }
    payload, status = lead_service.list_leads(user_id, filters)
    return jsonify(payload), status


def bulk_update_status():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = lead_service.bulk_update_status(user_id, data)
    return jsonify(payload), status


def import_leads():
    user_id = int(get_jwt_identity())
    if "file" in request.files:
        f = request.files["file"]
        csv_text = f.read().decode("utf-8-sig", errors="replace")
        source_name = request.form.get("source_name") or f.filename or "CSV Upload"
    else:
        data = request.get_json(silent=True) or {}
        csv_text = data.get("csv_text", "")
        source_name = data.get("source_name") or "CSV Upload"
    payload, status = lead_service.import_leads_csv(user_id, csv_text, source_name)
    return jsonify(payload), status


def export_leads():
    user_id = int(get_jwt_identity())
    result, status = lead_service.export_leads_csv(user_id)
    if status != 200:
        return jsonify(result), status
    return Response(
        result,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=voicereach_leads.csv"},
    )


def get_eligibility(lead_id: int):
    user_id = int(get_jwt_identity())
    payload, status = lead_service.get_contact_eligibility(user_id, lead_id)
    return jsonify(payload), status


def update_eligibility(lead_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = lead_service.update_contact_eligibility(user_id, lead_id, data)
    return jsonify(payload), status


def get_lead(lead_id: int):
    user_id = int(get_jwt_identity())
    payload, status = lead_service.get_lead(user_id, lead_id)
    return jsonify(payload), status


def update_lead(lead_id: int):
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}
    payload, status = lead_service.update_lead(user_id, lead_id, data)
    return jsonify(payload), status


def delete_lead(lead_id: int):
    user_id = int(get_jwt_identity())
    payload, status = lead_service.delete_lead(user_id, lead_id)
    return jsonify(payload), status
