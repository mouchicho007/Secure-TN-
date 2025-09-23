from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app import models, auth
from app.database import get_db
from app.services import llm_analyzer

router = APIRouter()

@router.get("/alerts/summary")
def get_alerts_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Fournit un résumé analytique des alertes sur les 30 derniers jours."""
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    # Agrégation par sévérité
    severity_counts = db.query(
        models.Alert.severity, func.count(models.Alert.id)
    ).filter(
        models.Alert.organization_id == current_user.organization_id,
        models.Alert.timestamp >= thirty_days_ago
    ).group_by(models.Alert.severity).all()
    
    # Agrégation par jour (pour un graphique temporel)
    daily_counts = db.query(
        func.date(models.Alert.timestamp), func.count(models.Alert.id)
    ).filter(
        models.Alert.organization_id == current_user.organization_id,
        models.Alert.timestamp >= thirty_days_ago
    ).group_by(func.date(models.Alert.timestamp)).order_by(func.date(models.Alert.timestamp)).all()

    return {
        "severity_summary": {severity: count for severity, count in severity_counts},
        "daily_trend": [{"date": date.isoformat(), "count": count} for date, count in daily_counts]
    }

@router.get("/alerts/{alert_id}/explain")
def explain_alert_with_ai(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Utilise un LLM pour expliquer une alerte en langage naturel."""
    db_alert = db.query(models.Alert).filter(
        models.Alert.id == alert_id,
        models.Alert.organization_id == current_user.organization_id
    ).first()

    if not db_alert:
        raise HTTPException(status_code=404, detail="Alerte non trouvée")

    # Appel au service d'analyse IA
    explanation = llm_analyzer.generate_explanation(db_alert)
    
    return {"explanation": explanation}


