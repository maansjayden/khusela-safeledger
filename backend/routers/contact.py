import logging
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter
from pydantic import BaseModel, Field

logger = logging.getLogger("khusela.contact")
router = APIRouter()

# In-memory lead log (non-PII partner inquiries only; zero survivor data)
PARTNER_INQUIRIES: List[dict] = []


class PartnerInquiryRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    organisation: Optional[str] = Field("", max_length=160)
    email: str = Field(..., min_length=5, max_length=160)
    partner_type: str = Field(..., min_length=2, max_length=80)
    message: str = Field(..., min_length=5, max_length=2000)


@router.post("/partner-inquiry")
async def submit_partner_inquiry(payload: PartnerInquiryRequest):
    entry = {
        "id": f"INQ-{len(PARTNER_INQUIRIES) + 1:04d}",
        "received_at_utc": datetime.now(timezone.utc).isoformat(),
        "name": payload.name.strip(),
        "organisation": (payload.organisation or "").strip(),
        "email": payload.email.strip(),
        "partner_type": payload.partner_type.strip(),
        "message": payload.message.strip(),
    }
    PARTNER_INQUIRIES.insert(0, entry)
    if len(PARTNER_INQUIRIES) > 100:
        PARTNER_INQUIRIES.pop()

    logger.info(
        f"[PARTNER INQUIRY] {entry['id']} | {entry['partner_type']} | "
        f"{entry['name']} ({entry['organisation']}) <{entry['email']}>"
    )
    return {
        "status": "received",
        "reference_id": entry["id"],
        "message": "Thank you for reaching out to Khusela. Jayden will respond shortly.",
    }
