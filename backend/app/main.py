from fastapi import FastAPI
from .routers import stripe, users, product, organization, analytics, public_api

# Création de l'instance de l'application FastAPI
app = FastAPI(
    title="SECURE-TN SaaS API",
    description="API principale pour la plateforme SaaS de SECURE-TN.",
    version="1.0.0"
)

# Endpoint de santé pour les vérifications de Render
@app.get("/health", tags=["Monitoring"])
def health_check():
    """Vérifie que le service est opérationnel."""
    return {"status": "ok"}

# Inclusion des routeurs
app.include_router(stripe.router, prefix="/stripe", tags=["Stripe"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(product.router, prefix="/product", tags=["Product Features"])
app.include_router(organization.router, prefix="/organization", tags=["Organization Management"])
app.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
app.include_router(public_api.router, prefix="/public-api", tags=["Public API"])

print("SECURE-TN API démarrée avec succès.")


