from pathlib import Path
from flask import request, jsonify, send_file
from flask_jwt_extended import get_jwt_identity
from app.services import document_service


def upload_document():
    user_id = int(get_jwt_identity())
    file_storage = request.files.get("file")
    payload, status = document_service.upload_document(user_id, file_storage, request.form)
    return jsonify(payload), status


def list_documents():
    user_id = int(get_jwt_identity())
    filters = {"campaign_id": request.args.get("campaign_id")}
    payload, status = document_service.list_documents(user_id, filters)
    return jsonify(payload), status


def get_document(doc_id: int):
    user_id = int(get_jwt_identity())
    doc, err, status = document_service.get_document_record(user_id, doc_id)
    if err:
        return jsonify(err), status

    if request.args.get("download") == "true":
        return _serve_document_file(doc)

    return jsonify({"document": document_service.serialize_document(doc)}), 200


def download_document(doc_id: int):
    user_id = int(get_jwt_identity())
    doc, err, status = document_service.get_document_record(user_id, doc_id)
    if err:
        return jsonify(err), status
    return _serve_document_file(doc)


def _serve_document_file(doc):
    file_path = Path(doc.file_path)
    if not file_path.exists():
        return jsonify({"error": "File is missing from storage"}), 404
    return send_file(
        str(file_path),
        mimetype=doc.mime_type,
        as_attachment=True,
        download_name=doc.original_filename,
    )


def delete_document(doc_id: int):
    user_id = int(get_jwt_identity())
    payload, status = document_service.delete_document(user_id, doc_id)
    return jsonify(payload), status
