import os
import uuid
from pathlib import Path
from flask import current_app
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models.document import Document
from app.models.campaign import Campaign
from app.models.activity_log import ActivityLog
from app.utils.auth_helpers import get_user_business


def serialize_document(doc: Document) -> dict:
    """Convert a Document model into a JSON-serializable dictionary."""
    return {
        "id": doc.id,
        "business_id": doc.business_id,
        "campaign_id": doc.campaign_id,
        "uploaded_by": doc.uploaded_by,
        "original_filename": doc.original_filename,
        "file_size": doc.file_size,
        "mime_type": doc.mime_type,
        "description": doc.description,
        "created_at": doc.created_at.isoformat() if doc.created_at else None,
    }


def _is_valid_pdf(file_storage) -> bool:
    """Check .pdf extension and PDF magic bytes (%PDF-)."""
    filename = (file_storage.filename or "").lower()
    if not filename.endswith(".pdf"):
        return False
    header = file_storage.stream.read(5)
    file_storage.stream.seek(0)
    return header == b"%PDF-"


def upload_document(user_id: int, file_storage, form_data: dict) -> tuple[dict, int]:
    """Validate and save an uploaded PDF document to local storage."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    if not file_storage or not file_storage.filename:
        return {"error": "No file provided"}, 400

    if not _is_valid_pdf(file_storage):
        return {"error": "Only valid PDF files (.pdf) are allowed"}, 400

    campaign_id = form_data.get("campaign_id")
    parsed_campaign_id = None
    if campaign_id not in (None, ""):
        try:
            parsed_campaign_id = int(campaign_id)
        except (TypeError, ValueError):
            return {"error": "campaign_id must be an integer"}, 400

        campaign = Campaign.query.filter_by(
            id=parsed_campaign_id, business_id=business.id
        ).first()
        if not campaign:
            return {"error": "Associated campaign not found"}, 404

    safe_name = secure_filename(file_storage.filename) or "document.pdf"
    stored_name = f"{uuid.uuid4().hex}_{safe_name}"

    upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
    upload_dir.mkdir(parents=True, exist_ok=True)
    dest_path = upload_dir / stored_name
    file_storage.save(str(dest_path))

    file_size = dest_path.stat().st_size
    doc = Document(
        business_id=business.id,
        campaign_id=parsed_campaign_id,
        uploaded_by=user_id,
        original_filename=safe_name,
        stored_filename=stored_name,
        file_path=str(dest_path),
        file_size=file_size,
        mime_type="application/pdf",
        description=(form_data.get("description") or "").strip() or None,
    )
    db.session.add(doc)
    db.session.flush()

    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business.id,
            action="document_uploaded",
            entity_type="document",
            entity_id=doc.id,
            details=f"Uploaded document '{doc.original_filename}'",
        )
    )
    db.session.commit()

    return {
        "message": "Document uploaded successfully",
        "document": serialize_document(doc),
    }, 201


def list_documents(user_id: int, filters: dict) -> tuple[dict, int]:
    """List documents belonging to the authenticated user's business."""
    business = get_user_business(user_id)
    if not business:
        return {"error": "Business profile not found for this user"}, 404

    query = Document.query.filter_by(business_id=business.id)
    campaign_id = filters.get("campaign_id")
    if campaign_id not in (None, ""):
        try:
            query = query.filter(Document.campaign_id == int(campaign_id))
        except (TypeError, ValueError):
            return {"error": "campaign_id must be an integer"}, 400

    docs = query.order_by(Document.created_at.desc()).all()
    return {"documents": [serialize_document(d) for d in docs]}, 200


def get_document_record(user_id: int, doc_id: int) -> tuple[Document | None, dict | None, int]:
    """Fetch a Document record if owned by user's business."""
    business = get_user_business(user_id)
    if not business:
        return None, {"error": "Business profile not found for this user"}, 404

    doc = Document.query.filter_by(id=doc_id, business_id=business.id).first()
    if not doc:
        return None, {"error": "Document not found"}, 404

    return doc, None, 200


def delete_document(user_id: int, doc_id: int) -> tuple[dict, int]:
    """Delete a document record and its stored file from disk."""
    doc, err, status = get_document_record(user_id, doc_id)
    if err:
        return err, status

    file_path = Path(doc.file_path)
    if file_path.exists():
        os.remove(file_path)

    original_name = doc.original_filename
    business_id = doc.business_id
    db.session.delete(doc)
    db.session.add(
        ActivityLog(
            user_id=user_id,
            business_id=business_id,
            action="document_deleted",
            entity_type="document",
            entity_id=doc_id,
            details=f"Deleted document '{original_name}'",
        )
    )
    db.session.commit()
    return {"message": "Document deleted successfully"}, 200
