from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from .db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name = Column(String(140), nullable=False)
    company = Column(String(160), default="")
    email = Column(String(180), default="")
    phone = Column(String(40), default="")
    source = Column(String(60), default="Site")
    status = Column(String(40), default="Novo", index=True)
    temperature = Column(String(20), default="Morno")
    value = Column(Float, default=0)
    probability = Column(Integer, default=20)
    score = Column(Integer, default=50)
    job_title = Column(String(120), default="")
    industry = Column(String(120), default="")
    notes = Column(Text, default="")
    last_contact = Column(DateTime, nullable=True)
    next_action = Column(String(180), default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class Activity(Base):
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    kind = Column(String(40), default="Tarefa")
    title = Column(String(180), nullable=False)
    description = Column(Text, default="")
    due_at = Column(DateTime, nullable=True)
    done = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    lead = relationship("Lead")

class Automation(Base):
    __tablename__ = "automations"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name = Column(String(160), nullable=False)
    trigger_type = Column(String(60), default="score_gt")
    trigger_value = Column(String(120), default="75")
    action_type = Column(String(60), default="create_task")
    action_value = Column(Text, default="Entrar em contato com lead prioritário")
    active = Column(Boolean, default=True)
    runs = Column(Integer, default=0)
    last_run = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class AutomationLog(Base):
    __tablename__ = "automation_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    automation_id = Column(Integer, ForeignKey("automations.id"), nullable=False)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=True)
    message = Column(String(255), nullable=False)
    success = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class GeneratedMessage(Base):
    __tablename__ = "generated_messages"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    channel = Column(String(30), default="email")
    tone = Column(String(40), default="consultivo")
    subject = Column(String(200), default="")
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    lead = relationship("Lead")
