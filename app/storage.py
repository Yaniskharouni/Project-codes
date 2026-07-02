from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from uuid import uuid4

from .schemas import (
    CodeVerificationResponse,
    LicenseCreate,
    LicenseResponse,
    LicenseTransfer,
    ReceptionConfirmation,
    TransferEntry,
)


class LicenseRecord:
    def __init__(self, license_id: str, original_code: str, owner: str) -> None:
        self.license_id = license_id
        self.original_code = original_code
        self.current_code = original_code
        self.owner = owner
        self.created_at = datetime.utcnow()
        self.updated_at = self.created_at
        self.transfer_history: List[TransferEntry] = []
        self.blacklisted_codes: List[str] = []

    def to_response(self) -> LicenseResponse:
        return LicenseResponse(
            license_id=self.license_id,
            owner=self.owner,
            current_code=self.current_code,
            created_at=self.created_at,
            updated_at=self.updated_at,
            transfer_history=self.transfer_history,
        )


class InMemoryLicenseStore:
    def __init__(self) -> None:
        self._licenses: Dict[str, LicenseRecord] = {}
        self._code_index: Dict[str, str] = {}
        self._blacklist_index: Dict[str, str] = {}

    def create_license(self, data: LicenseCreate) -> LicenseResponse:
        license_id = str(uuid4())
        record = LicenseRecord(license_id, data.original_code, data.owner)
        self._licenses[license_id] = record
        self._code_index[data.original_code] = license_id
        return record.to_response()

    def get_license(self, license_id: str) -> LicenseResponse | None:
        record = self._licenses.get(license_id)
        return record.to_response() if record else None

    def verify_code(self, code: str) -> tuple[Optional[LicenseResponse], bool, Optional[str]]:
        if code in self._blacklist_index:
            license_id = self._blacklist_index[code]
            record = self._licenses[license_id]
            return (
                record.to_response(),
                True,
                "Code blacklisté - possible tentative de fraude",
            )

        license_id = self._code_index.get(code)
        if not license_id:
            return None, False, "Code invalide"

        record = self._licenses[license_id]
        return record.to_response(), False, "Code valide"

    def transfer_license(self, license_id: str, payload: LicenseTransfer) -> tuple[LicenseResponse, TransferEntry]:
        record = self._licenses[license_id]
        if payload.current_code != record.current_code:
            raise ValueError("Code actuel invalide")

        new_code = str(uuid4())
        previous_code = record.current_code
        now = datetime.utcnow()

        record.current_code = new_code
        record.owner = payload.buyer
        record.updated_at = now

        transfer = TransferEntry(
            buyer=payload.buyer,
            previous_code=previous_code,
            new_code=new_code,
            transferred_at=now,
            status="pending",
            confirmation_deadline=now + timedelta(minutes=30),
        )
        record.transfer_history.append(transfer)
        record.blacklisted_codes.append(previous_code)

        self._code_index.pop(previous_code, None)
        self._blacklist_index[previous_code] = license_id
        self._code_index[new_code] = license_id

        return record.to_response(), transfer

    def confirm_reception(self, license_id: str, payload: ReceptionConfirmation) -> LicenseResponse:
        record = self._licenses[license_id]
        now = datetime.utcnow()

        for entry in reversed(record.transfer_history):
            if entry.new_code != payload.received_code:
                continue

            if entry.status == "confirmed":
                raise ValueError("Réception déjà confirmée")

            if entry.buyer != payload.buyer:
                raise ValueError("Acheteur invalide pour ce transfert")

            if entry.confirmation_deadline and now > entry.confirmation_deadline:
                entry.status = "expired"
                raise ValueError("Délai de confirmation dépassé")

            entry.status = "confirmed"
            entry.confirmed_at = now
            record.updated_at = now
            return record.to_response()

        raise ValueError("Aucun transfert en attente pour ce code reçu")


store = InMemoryLicenseStore()
