from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import datetime
import uuid

from app import models, schemas, auth
from app.database import get_db
from app.security import get_password_hash, create_access_token

router = APIRouter()
admin_required = auth.role_required("admin")

@router.post("/invitations", response_model=schemas.Invitation)
def invite_user(
    invitation_data: schemas.InvitationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """Crée une invitation et envoie un email (simulation)."""
    if not current_user.organization_id:
        raise HTTPException(status_code=403, detail="L'utilisateur n'appartient à aucune organisation")
    
    # Vérifier si l'utilisateur invité existe déjà
    existing_user = db.query(models.User).filter(models.User.email == invitation_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Un utilisateur avec cet email existe déjà.")

    # Vérifier si une invitation en attente existe déjà pour cet email
    existing_invitation = db.query(models.Invitation).filter(
        models.Invitation.email == invitation_data.email,
        models.Invitation.organization_id == current_user.organization_id,
        models.Invitation.is_accepted == False
    ).first()
    if existing_invitation:
        raise HTTPException(status_code=400, detail="Une invitation est déjà en attente pour cet email.")

    new_invitation = models.Invitation(
        email=invitation_data.email,
        role_to_grant=invitation_data.role,
        organization_id=current_user.organization_id,
        invited_by_id=current_user.id,
        token=str(uuid.uuid4()) # Générer un token unique
    )
    db.add(new_invitation)
    db.commit()
    db.refresh(new_invitation)
    
    # Simulation de l'envoi d'email (en production, utiliser un service d'email)
    print(f"Email d'invitation envoyé à {invitation_data.email} avec le token {new_invitation.token}")
    
    return new_invitation

@router.post("/invitations/accept", response_model=schemas.Token)
def accept_invitation(
    acceptance_data: schemas.InvitationAccept,
    db: Session = Depends(get_db)
):
    """Permet à un nouvel utilisateur d'accepter une invitation et de créer son compte."""
    invitation = db.query(models.Invitation).filter(
        models.Invitation.token == acceptance_data.token,
        models.Invitation.is_accepted == False
    ).first()

    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation invalide ou déjà utilisée.")

    # Vérifier si l'utilisateur existe déjà (sécurité)
    existing_user = db.query(models.User).filter(models.User.email == invitation.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Un utilisateur avec cet email existe déjà.")

    # Créer le nouvel utilisateur
    hashed_password = get_password_hash(acceptance_data.password)
    new_user = models.User(
        email=invitation.email,
        hashed_password=hashed_password,
        role=invitation.role_to_grant,
        organization_id=invitation.organization_id,
        has_completed_onboarding=True # L'onboarding est déjà fait par l'admin
    )
    db.add(new_user)
    
    # Marquer l'invitation comme acceptée
    invitation.is_accepted = True
    
    db.commit()
    db.refresh(new_user)
    
    # Renvoyer un token JWT pour une connexion immédiate
    access_token = create_access_token(data={"sub": new_user.email, "user_id": new_user.id})
    return {"access_token": access_token, "token_type": "bearer"}

# --- API Key Management ---

@router.post("/api-keys", response_model=schemas.APIKey)
def create_api_key(
    api_key_data: schemas.APIKeyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """Génère une nouvelle clé d'API pour l'organisation de l'utilisateur."""
    if not current_user.organization_id:
        raise HTTPException(status_code=403, detail="L'utilisateur n'appartient à aucune organisation")
    
    # Générer une clé secrète et son hachage
    raw_key = str(uuid.uuid4()) + str(uuid.uuid4()) # Clé longue et aléatoire
    hashed_key = get_password_hash(raw_key) # Utiliser le même hachage que pour les mots de passe
    key_prefix = "stn_pub_" + raw_key[:8] # Préfixe pour identification

    new_api_key = models.ApiKey(
        key_prefix=key_prefix,
        hashed_key=hashed_key,
        organization_id=current_user.organization_id,
        description=api_key_data.description
    )
    db.add(new_api_key)
    db.commit()
    db.refresh(new_api_key)

    # ATTENTION: La clé brute n'est montrée qu'une seule fois ici!
    # En production, on la renverrait au frontend pour affichage unique.
    print(f"Nouvelle clé API générée pour {current_user.organization.name}: {key_prefix}****{raw_key[-4:]}")
    
    # Pour le prototype, nous renvoyons la clé brute pour faciliter les tests.
    # En production, on ne renverrait que le préfixe et on demanderait à l'utilisateur de copier la clé complète.
    new_api_key.key_prefix = raw_key # Temporairement pour le retour
    return new_api_key

@router.get("/api-keys", response_model=List[schemas.APIKey])
def list_api_keys(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """Liste les clés d'API existantes pour l'organisation de l'utilisateur."""
    if not current_user.organization_id:
        return []
    
    api_keys = db.query(models.ApiKey).filter(models.ApiKey.organization_id == current_user.organization_id).all()
    return api_keys

@router.delete("/api-keys/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """Révoque une clé d'API existante."""
    db_api_key = db.query(models.ApiKey).filter(
        models.ApiKey.id == key_id,
        models.ApiKey.organization_id == current_user.organization_id
    ).first()

    if not db_api_key:
        raise HTTPException(status_code=404, detail="Clé d'API non trouvée ou non autorisée")
    
    db.delete(db_api_key)
    db.commit()
    return {"message": "Clé d'API révoquée avec succès"}

