from sqlalchemy import (Column, Integer, String, ForeignKey, DateTime, Boolean)
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
import datetime
import uuid

Base = declarative_base()

class Organization(Base):
    __tablename__ = "organizations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    owner = relationship("User", back_populates="owned_organization")
    connectors = relationship("Connector", back_populates="organization")
    alerts = relationship("Alert", back_populates="organization")
    users = relationship("User", back_populates="organization")
    invitations = relationship("Invitation", back_populates="organization")

class Connector(Base):
    __tablename__ = "connectors"
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, nullable=False) # "aws", "m365", etc.
    # Les identifiants seront chiffrés avant d'être stockés
    encrypted_credentials = Column(String, nullable=False) # CHANGEMENT ICI
    status = Column(String, default="pending") # pending, active, error
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    
    organization = relationship("Organization", back_populates="connectors")

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    severity = Column(String, nullable=False) # "critical", "high", "medium"
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, default="new") # new, acknowledged, resolved
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    
    # Nouveaux champs pour le suivi
    acknowledged_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    resolved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    notes = Column(String, nullable=True)
    
    organization = relationship("Organization", back_populates="alerts")
    acknowledged_by = relationship("User", foreign_keys=[acknowledged_by_id])
    resolved_by = relationship("User", foreign_keys=[resolved_by_id])

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Lien vers Stripe
    stripe_customer_id = Column(String, unique=True, nullable=True)
    
    subscription = relationship("Subscription", back_populates="user", uselist=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    role = Column(String, default="viewer") # Rôles possibles: "admin", "viewer"
    has_completed_onboarding = Column(Boolean, default=False)

    organization = relationship("Organization", back_populates="users", foreign_keys=[organization_id])
    owned_organization = relationship("Organization", back_populates="owner", uselist=False, foreign_keys=[Organization.owner_id])

class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    stripe_subscription_id = Column(String, unique=True, nullable=False)
    status = Column(String, nullable=False) # ex: "active", "canceled", "past_due"
    current_period_end = Column(DateTime, nullable=False)
    
    user = relationship("User", back_populates="subscription")

class Invitation(Base):
    __tablename__ = "invitations"
    id = Column(Integer, primary_key=True)
    email = Column(String, nullable=False)
    # Token unique et non devinable pour l'invitation
    token = Column(String, unique=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    invited_by_id = Column(Integer, ForeignKey("users.id"))
    role_to_grant = Column(String, default="viewer")
    is_accepted = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    organization = relationship("Organization", back_populates="invitations")
    invited_by = relationship("User")

class ApiKey(Base):
    __tablename__ = "api_keys"
    id = Column(Integer, primary_key=True, index=True)
    key_prefix = Column(String, unique=True, nullable=False)
    hashed_key = Column(String, nullable=False)
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    is_active = Column(Boolean, default=True)

    organization = relationship("Organization")


