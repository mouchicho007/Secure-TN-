import stripe
import os
from fastapi import APIRouter, Request, Header, HTTPException
from sqlalchemy.orm import Session
from fastapi import Depends
from datetime import datetime

from app.database import get_db
from app import models, schemas

router = APIRouter()

stripe.api_key = os.getenv("STRIPE_API_KEY")
webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")

@router.post("/create-checkout-session")
async def create_checkout_session(request: Request, db: Session = Depends(get_db)):
    """
    Crée une session de paiement pour un abonnement.
    Le frontend appelle cet endpoint pour rediriger l'utilisateur vers Stripe.
    """
    try:
        # Pour ce prototype, le prix est codé en dur.
        # En production, il serait récupéré dynamiquement.
        # Il faudrait aussi lier la session à un user_id ou organization_id
        checkout_session = stripe.checkout.Session.create(
            line_items=[
                {
                    'price': 'price_1Lxxxxxxxxxxxxxxxxx', # ID du tarif dans votre dashboard Stripe
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url='https://app.secure-tn.com/dashboard?session_id={CHECKOUT_SESSION_ID}',
            cancel_url='https://app.secure-tn.com/pricing',
        )
        return {"url": checkout_session.url}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/webhook")
async def stripe_webhook(request: Request, stripe_signature: str = Header(None), db: Session = Depends(get_db)):
    """
    Écoute les événements de Stripe (ex: paiement réussi) pour mettre à jour
    la base de données de notre application.
    """
    try:
        payload = await request.body()
        event = stripe.Webhook.construct_event(
            payload=payload, sig_header=stripe_signature, secret=webhook_secret
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        raise HTTPException(status_code=400, detail="Invalid signature")

    # Gérer l'événement
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        customer_id = session.get("customer")
        subscription_id = session.get("subscription")
        user_id = session.get("client_reference_id") # Récupérer l'ID utilisateur si fourni lors de la création de la session

        print(f"Paiement réussi ! Client Stripe ID: {customer_id}, Abonnement ID: {subscription_id}")
        
        if user_id:
            user = db.query(models.User).filter(models.User.id == user_id).first()
            if user:
                user.stripe_customer_id = customer_id
                # Créer ou mettre à jour l'abonnement
                subscription = models.Subscription(
                    user_id=user.id,
                    stripe_subscription_id=subscription_id,
                    status="active", # Ou le statut réel de Stripe
                    current_period_end=datetime.fromtimestamp(session.get("current_period_end")) if session.get("current_period_end") else datetime.utcnow()
                )
                db.add(subscription)
                db.commit()
                db.refresh(user)
                db.refresh(subscription)
                print(f"Base de données mise à jour pour l'utilisateur {user_id}")

    return {"status": "success"}


