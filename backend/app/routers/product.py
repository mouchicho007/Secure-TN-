from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import datetime

from app import models, schemas, auth
from app.database import get_db
from app.services.encryption import encrypt_data, decrypt_data

router = APIRouter()
admin_required = auth.role_required("admin")

@router.post("/connectors", response_model=schemas.Connector)
def create_connector(
    connector: schemas.ConnectorCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """Crée un nouveau connecteur pour l'organisation de l'utilisateur."""
    if not current_user.organization_id:
        raise HTTPException(status_code=403, detail="L'utilisateur n'appartient à aucune organisation")
    
    # Chiffrer les identifiants avant de les stocker
    encrypted_creds = encrypt_data(str(connector.credentials)) # Convertir le dict en str pour le chiffrement
    
    db_connector = models.Connector(
        type=connector.type,
        encrypted_credentials=encrypted_creds,
        organization_id=current_user.organization_id
    )
    db.add(db_connector)
    db.commit()
    db.refresh(db_connector)
    
    # Ici, on déclencherait un worker pour tester la connexion avec le connecteur
    # et le passer en statut "active" si tout est OK.
    
    return db_connector

@router.get("/alerts", response_model=List[schemas.Alert])
def get_user_alerts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Récupère toutes les alertes pour l'organisation de l'utilisateur."""
    if not current_user.organization_id:
        return []
    
    alerts = db.query(models.Alert).filter(models.Alert.organization_id == current_user.organization_id).order_by(models.Alert.timestamp.desc()).all()
    return alerts

@router.patch("/alerts/{alert_id}/status", response_model=schemas.Alert)
def update_alert_status(
    alert_id: int,
    status_update: schemas.AlertStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Met à jour le statut d'une alerte (ex: acknowledged, resolved)."""
    db_alert = db.query(models.Alert).filter(
        models.Alert.id == alert_id,
        models.Alert.organization_id == current_user.organization_id
    ).first()

    if not db_alert:
        raise HTTPException(status_code=404, detail="Alerte non trouvée ou non autorisée")

    new_status = status_update.status
    if new_status == "acknowledged":
        db_alert.status = "acknowledged"
        db_alert.acknowledged_by_id = current_user.id
        db_alert.acknowledged_at = datetime.datetime.utcnow()
    elif new_status == "resolved":
        db_alert.status = "resolved"
        db_alert.resolved_by_id = current_user.id
        db_alert.resolved_at = datetime.datetime.utcnow()
    # ... autres statuts comme "false_positive"
    else:
        raise HTTPException(status_code=400, detail="Statut invalide")

    db.commit()
    db.refresh(db_alert)
    return db_alert

@router.put("/alerts/{alert_id}/notes", response_model=schemas.Alert)
def update_alert_notes(
    alert_id: int,
    notes_data: schemas.AlertNotesUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Ajoute ou modifie les notes d'un analyste sur une alerte spécifique."""
    db_alert = db.query(models.Alert).filter(
        models.Alert.id == alert_id,
        models.Alert.organization_id == current_user.organization_id
    ).first()

    if not db_alert:
        raise HTTPException(status_code=404, detail="Alerte non trouvée ou accès non autorisé")
    
    db_alert.notes = notes_data.notes
    db.commit()
    db.refresh(db_alert)
    
    print(f"Notes mises à jour pour l'alerte {alert_id} par l'utilisateur {current_user.email}")
    return db_alert


