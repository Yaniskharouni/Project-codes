import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .schemas import (
    CodeVerification,
    CodeVerificationResponse,
    LicenseCreate,
    LicenseTransfer,
    ReceptionConfirmation,
)
from .storage import store

app = FastAPI(
    title="Project Codes",
    description="API de rotation de clé au transfert pour la revente de licences.",
    version="0.1.0",
)

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", response_class=FileResponse)
def root() -> FileResponse:
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/licenses", response_model=dict)
def create_license(payload: LicenseCreate) -> dict:
    license_data = store.create_license(payload)
    return {"license": license_data}


@app.get("/licenses/{license_id}", response_model=dict)
def get_license(license_id: str) -> dict:
    license_data = store.get_license(license_id)
    if license_data is None:
        raise HTTPException(status_code=404, detail="Licence introuvable")
    return {"license": license_data}


@app.post("/licenses/{license_id}/transfer", response_model=dict)
def transfer_license(license_id: str, payload: LicenseTransfer) -> dict:
    try:
        license_data, transfer_entry = store.transfer_license(license_id, payload)
    except KeyError:
        raise HTTPException(status_code=404, detail="Licence introuvable")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {
        "license": license_data,
        "secure_delivery": {
            "channel": "secure",
            "payload": transfer_entry.new_code,
        },
        "confirmation_deadline": transfer_entry.confirmation_deadline,
    }


@app.post("/licenses/{license_id}/confirm-reception", response_model=dict)
def confirm_reception(license_id: str, payload: ReceptionConfirmation) -> dict:
    try:
        license_data = store.confirm_reception(license_id, payload)
    except KeyError:
        raise HTTPException(status_code=404, detail="Licence introuvable")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {
        "license": license_data,
        "message": "Réception confirmée par l'acheteur.",
    }


@app.post("/verify-code", response_model=CodeVerificationResponse)
def verify_code(payload: CodeVerification) -> CodeVerificationResponse:
    license_data, fraud, message = store.verify_code(payload.code)
    if license_data is None:
        return CodeVerificationResponse(valid=False, fraud=False, message=message)

    if fraud:
        return CodeVerificationResponse(
            valid=False,
            fraud=True,
            message=message,
            license_id=license_data.license_id,
            owner=license_data.owner,
        )

    return CodeVerificationResponse(
        valid=True,
        fraud=False,
        message=message,
        license_id=license_data.license_id,
        owner=license_data.owner,
        current_code=license_data.current_code,
    )
