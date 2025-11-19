from sqlalchemy import Column, Integer, String, Date, Text, Boolean, Float, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

# Junction tables
crime_suspect = Table('crime_suspect', Base.metadata,
    Column('crime_id', Integer, ForeignKey('crimes.crime_id'), primary_key=True),
    Column('suspect_id', Integer, ForeignKey('suspects.suspect_id'), primary_key=True)
)

crime_victim = Table('crime_victim', Base.metadata,
    Column('crime_id', Integer, ForeignKey('crimes.crime_id'), primary_key=True),
    Column('victim_id', Integer, ForeignKey('victims.victim_id'), primary_key=True)
)

class Crime(Base):
    __tablename__ = "crimes"
    crime_id = Column(Integer, primary_key=True)
    type = Column(String(100), nullable=False)
    date = Column(Date, nullable=False)
    city = Column(String(120), nullable=False)
    state = Column(String(120), nullable=False)
    severity = Column(Integer, nullable=False, default=1)
    description = Column(Text)
    ip_address = Column(String(255), nullable=True, default="0.0.0.0")

    # Relationships
    evidences = relationship("Evidence", back_populates="crime")
    suspects = relationship("Suspect", secondary=crime_suspect, back_populates="crimes")
    victims = relationship("Victim", secondary=crime_victim, back_populates="crimes")
    anomalies = relationship("Anomaly", back_populates="crime")

class Suspect(Base):
    __tablename__ = "suspects"
    suspect_id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    age = Column(Integer)
    gender = Column(String(20))
    address = Column(Text)
    criminal_history = Column(Text)

    # Relationships
    crimes = relationship("Crime", secondary=crime_suspect, back_populates="suspects")

class Victim(Base):
    __tablename__ = "victims"
    victim_id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    age = Column(Integer)
    gender = Column(String(20))
    address = Column(Text)

    # Relationships
    crimes = relationship("Crime", secondary=crime_victim, back_populates="victims")

class Evidence(Base):
    __tablename__ = "evidence"
    evidence_id = Column(Integer, primary_key=True)
    crime_id = Column(Integer, ForeignKey("crimes.crime_id"), nullable=False)
    type = Column(String(100), nullable=False)
    description = Column(Text)
    file_path = Column(String(255))

    # Relationships
    crime = relationship("Crime", back_populates="evidences")

class Forecast(Base):
    __tablename__ = "forecasts"
    id = Column(Integer, primary_key=True)
    city = Column(String(120), nullable=False)
    state = Column(String(120), nullable=False)
    month = Column(String(7), nullable=False)
    risk_score = Column(Float, nullable=False)
    label = Column(String(20), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

class Anomaly(Base):
    __tablename__ = "anomalies"
    id = Column(Integer, primary_key=True)
    crime_id = Column(Integer, ForeignKey("crimes.crime_id"))
    date = Column(Date)
    city = Column(String(120))
    state = Column(String(120))
    type = Column(String(120))
    iso_score = Column(Float)
    iso_flag = Column(Boolean)
    lof_score = Column(Float)
    lof_flag = Column(Boolean)
    is_anomaly = Column(Boolean)
    detected_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    crime = relationship("Crime", back_populates="anomalies")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String(20), nullable=False, default="USER")
    is_banned = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    reports = relationship("PendingReport", back_populates="reporter")
    notifications = relationship("Notification", back_populates="user")


class PendingReport(Base):
    __tablename__ = "pending_reports"

    report_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    type = Column(String(100), nullable=False)
    city = Column(String(120), nullable=False)
    state = Column(String(120), nullable=False)
    date = Column(Date, nullable=False)
    severity = Column(Integer, nullable=False)
    description = Column(Text)
    ip_address = Column(String(255))
    evidence_path = Column(String(255))
    status = Column(String(20), nullable=False, default="PENDING")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    reviewed_by = Column(String(120))
    reviewed_at = Column(DateTime(timezone=True))
    decision_notes = Column(Text)
    approved_crime_id = Column(Integer, ForeignKey("crimes.crime_id"))

    reporter = relationship("User", back_populates="reports")
    approved_crime = relationship("Crime")



class Notification(Base):
    __tablename__ = "notifications"

    notification_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user = relationship("User", back_populates="notifications")
