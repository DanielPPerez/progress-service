# src/adapters/repositories/db_models.py
from sqlalchemy import Column, String, Integer, DateTime, Boolean, Float, Enum as SQLAlchemyEnum, Date, UniqueConstraint, Index
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from src.adapters.repositories.base import Base
from src.domain.value_objects.enums import AchievementType
import datetime

class UserProgressDB(Base):
    """Modelo de base de datos para el progreso general del usuario."""
    __tablename__ = "user_progress"
    
    user_id = Column(CHAR(36), primary_key=True)
    total_practices = Column(Integer, default=0, nullable=False)
    active_days = Column(Integer, default=0, nullable=False)
    total_achievements = Column(Integer, default=0, nullable=False)
    last_activity_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow, nullable=False)

class LetterProgressDB(Base):
    """Modelo de base de datos para el progreso de una letra específica."""
    __tablename__ = "letter_progress"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(CHAR(36), nullable=False, index=True)
    letter = Column(String(1), nullable=False)
    total_practices = Column(Integer, default=0, nullable=False)
    average_score = Column(Float, default=0.0, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    high_score_practices = Column(Integer, default=0, nullable=False)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'letter', name='unique_user_letter'),
        Index('idx_user_id', 'user_id'),
    )

class AchievementDB(Base):
    """Modelo de base de datos para logros desbloqueados."""
    __tablename__ = "achievements"
    
    achievement_id = Column(CHAR(36), primary_key=True)
    user_id = Column(CHAR(36), nullable=False, index=True)
    achievement_type = Column(SQLAlchemyEnum(AchievementType), nullable=False)
    letter = Column(String(1), nullable=True)
    unlocked_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
    
    __table_args__ = (
        Index('idx_user_id', 'user_id'),
        Index('idx_user_type_letter', 'user_id', 'achievement_type', 'letter'),
    )

class UserActivityDayDB(Base):
    """Modelo de base de datos para registrar días únicos de actividad."""
    __tablename__ = "user_activity_days"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(CHAR(36), nullable=False, index=True)
    activity_date = Column(Date, nullable=False)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'activity_date', name='unique_user_date'),
        Index('idx_user_id', 'user_id'),
        Index('idx_activity_date', 'activity_date'),
    )

