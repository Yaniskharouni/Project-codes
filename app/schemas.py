from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class TransferEntry(BaseModel):
    buyer: str
    previous_code: str
    new_code: str
    transferred_at: datetime
    status: str = Field("pending", description="État du transfert")
    confirmation_deadline: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None


class LicenseCreate(BaseModel):
    original_code: str = Field(..., title="Code d'origine")
    owner: str = Field(..., title="Propriétaire actuel")


class LicenseResponse(BaseModel):
    license_id: str
    owner: str
    current_code: str
    created_at: datetime
    updated_at: datetime
    transfer_history: List[TransferEntry] = Field(default_factory=list)


class LicenseTransfer(BaseModel):
    current_code: str = Field(..., title="Code actuel fourni par le vendeur")
    buyer: str = Field(..., title="Nouvel acheteur")


class ReceptionConfirmation(BaseModel):
    received_code: str = Field(..., title="Code reçu par l'acheteur")
    buyer: str = Field(..., title="Acheteur qui confirme la réception")


class CodeVerification(BaseModel):
    code: str = Field(..., title="Code de téléchargement à vérifier")


class CodeVerificationResponse(BaseModel):
    valid: bool
    fraud: bool = False
    message: Optional[str] = None
    license_id: Optional[str] = None
    owner: Optional[str] = None
    current_code: Optional[str] = None

