from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel

class CrimeCreate(BaseModel):
    type: str
    date: date
    city: str
    state: str
    severity: int = 1
    description: str = None
    ip_address: str = None

class CrimeResponse(CrimeCreate):
    crime_id: int
    class Config:
        orm_mode = True

class SuspectCreate(BaseModel):
    name: str
    age: int = None
    gender: str = None
    address: str = None
    criminal_history: str = None

class SuspectResponse(SuspectCreate):
    suspect_id: int
    class Config:
        orm_mode = True

class VictimCreate(BaseModel):
    name: str
    age: int = None
    gender: str = None
    address: str = None

class VictimResponse(VictimCreate):
    victim_id: int
    class Config:
        orm_mode = True

class EvidenceCreate(BaseModel):
    crime_id: int
    type: str
    description: str = None
    file_path: str = None

class EvidenceResponse(EvidenceCreate):
    evidence_id: int
    class Config:
        orm_mode = True

class AnomalyCreate(BaseModel):
    crime_id: int = None
    date: Optional[date] = None
    city: str = None
    state: str = None
    type: str = None
    iso_score: float = None
    iso_flag: bool = None
    lof_score: float = None
    lof_flag: bool = None
    is_anomaly: bool = None

class AnomalyResponse(AnomalyCreate):
    id: int
    class Config:
        orm_mode = True

class ForecastCreate(BaseModel):
    city: str
    state: str
    month: str
    risk_score: float
    label: str

class PendingReportCreate(BaseModel):
    user_id: Optional[int] = None
    type: str
    city: str
    state: str
    date: date
    severity: int
    description: Optional[str] = None
    ip_address: Optional[str] = None

class PendingReportResponse(PendingReportCreate):
    report_id: int
    status: str
    evidence_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    decision_notes: Optional[str] = None
    approved_crime_id: Optional[int] = None

    class Config:
        orm_mode = True

class PendingDecision(BaseModel):
    reviewer: Optional[str] = None
    notes: Optional[str] = None

class UserAdminUpdate(BaseModel):
    role: Optional[str] = None
    is_banned: Optional[bool] = None

class NotificationResponse(BaseModel):
    notification_id: int
    user_id: int
    message: str
    is_read: bool
    created_at: datetime

    class Config:
        orm_mode = True

class ForecastResponse(ForecastCreate):
    id: int
    class Config:
        orm_mode = True

class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    role: Optional[str] = "USER"

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_banned: bool
    created_at: datetime
    class Config:
        orm_mode = True
