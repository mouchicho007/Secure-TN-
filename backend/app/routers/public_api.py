from fastapi import APIRouter, Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy.orm import Session
from fastapi import Depends
from typing import List

from app import models, schemas
from app.database import get_db
from app.security import verify_password # Utilisé pour vérifier les clés API hachées

api_key_header = APIKeyHeader(name="X-API-Key")

async def get_api_key(api_key: str = Security(api_key_header), db: Session = Depends(get_db)) -> models.ApiKey:
    """Vérifie la validité d'une clé d'API et retourne l'objet ApiKey."""
    # Pour des raisons de sécurité, nous ne stockons pas la clé API en clair.
    # Nous stockons un hachage de la clé et comparons le hachage de la clé fournie.
    # Cependant, pour une comparaison directe avec un hachage, nous aurions besoin du préfixe
    # pour trouver la clé hachée correspondante.
    # Une approche plus robuste serait de générer un UUID pour la clé et de le stocker avec le hachage.
    # Pour ce prototype, nous allons simplifier en cherchant par le préfixe et en comparant le hachage.

    # On suppose que la clé fournie est la clé brute.
    # En production, on pourrait avoir un préfixe dans la clé elle-même pour la recherche.
    
    # Pour l'instant, on va chercher toutes les clés actives et vérifier le hachage.
    db_api_keys = db.query(models.ApiKey).filter(models.ApiKey.is_active == True).all()
    
    for db_api_key in db_api_keys:
        if verify_password(api_key, db_api_key.hashed_key): # Utilise la fonction de vérification de mot de passe
            return db_api_key

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN, detail="Clé d'API invalide ou manquante"
    )

router = APIRouter()

@router.get("/alerts", response_model=List[schemas.Alert])
def list_alerts_via_api(
    api_key: models.ApiKey = Depends(get_api_key),
    db: Session = Depends(get_db)
):
    """Endpoint public pour lister les alertes de l'organisation associée à la clé API."""
    org_id = api_key.organization_id
    alerts = db.query(models.Alert).filter(models.Alert.organization_id == org_id).all()
    return alerts

@router.get("/connectors", response_model=List[schemas.Connector])
def list_connectors_via_api(
    api_key: models.ApiKey = Depends(get_api_key),
    db: Session = Depends(get_db)
):
    """Endpoint public pour lister les connecteurs de l'organisation associée à la clé API."""
    org_id = api_key.organization_id
    connectors = db.query(models.Connector).filter(models.Connector.organization_id == org_id).all()
    return connectors


