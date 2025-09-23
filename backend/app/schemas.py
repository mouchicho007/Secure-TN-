from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

# --- Schémas de base pour les modèles SQLAlchemy ---

class OrganizationBase(BaseModel):
    name: str

class OrganizationCreate(OrganizationBase):
    pass

class Organization(OrganizationBase):
    id: int
    owner_id: int

    class Config:
        orm_mode = True

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool = True
    role: str
    organization_id: Optional[int]
    has_completed_onboarding: bool

    class Config:
        orm_mode = True

class ConnectorBase(BaseModel):
    type: str

class ConnectorCreate(ConnectorBase):
    credentials: dict # Les identifiants bruts, seront chiffrés par le backend

class Connector(ConnectorBase):
    id: int
    status: str
    organization_id: int

    class Config:
        orm_mode = True

class AlertBase(BaseModel):
    title: str
    description: str
    severity: str

class AlertCreate(AlertBase):
    pass

class Alert(AlertBase):
    id: int
    timestamp: datetime
    status: str
    organization_id: int
    acknowledged_by_id: Optional[int]
    resolved_by_id: Optional[int]
    acknowledged_at: Optional[datetime]
    resolved_at: Optional[datetime]
    notes: Optional[str]

    class Config:
        orm_mode = True

class SubscriptionBase(BaseModel):
    stripe_subscription_id: str
    status: str
    current_period_end: datetime

class SubscriptionCreate(SubscriptionBase):
    pass

class Subscription(SubscriptionBase):
    id: int
    user_id: int

    class Config:
        orm_mode = True

class InvitationBase(BaseModel):
    email: EmailStr
    role: str = "viewer"

class InvitationCreate(InvitationBase):
    pass

class Invitation(InvitationBase):
    id: int
    token: str
    organization_id: int
    invited_by_id: int
    is_accepted: bool
    created_at: datetime

    class Config:
        orm_mode = True

# --- Schémas spécifiques aux requêtes API ---

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class AlertStatusUpdate(BaseModel):
    status: str

class AlertNotesUpdate(BaseModel):
    notes: Optional[str] = None

class InvitationAccept(BaseModel):
    token: str
    password: str

class APIKeyCreate(BaseModel):
    description: Optional[str] = None

class APIKey(BaseModel):
    key_prefix: str
    description: Optional[str]
    created_at: datetime
    is_active: bool

    class Config:
        orm_mode = True


