# src/use_cases/dtos.py
from pydantic import BaseModel
from typing import Optional, List
import datetime
from src.domain.value_objects.enums import AchievementType

class UserMetricsDTO(BaseModel):
    """DTO para las métricas generales de un usuario."""
    user_id: str
    total_practices: int
    active_days: int
    total_achievements: int
    last_activity_date: Optional[datetime.datetime] = None

class LetterProgressDTO(BaseModel):
    """DTO para el progreso de una letra."""
    letter: str
    total_practices: int
    average_score: float
    is_completed: bool
    completed_at: Optional[datetime.datetime] = None
    high_score_practices: int

class AchievementDTO(BaseModel):
    """DTO para un logro."""
    achievement_id: str
    achievement_type: AchievementType
    letter: Optional[str] = None
    unlocked_at: datetime.datetime

class WeeklyProgressDTO(BaseModel):
    """DTO para el progreso semanal."""
    user_id: str
    week_start: datetime.date
    week_end: datetime.date
    practices_count: int
    days_active: int
    average_score: float

class PracticeCompletedEventDTO(BaseModel):
    """DTO para el evento de práctica completada."""
    user_id: str
    practice_id: str
    letter: str
    score: int
    completed_at: datetime.datetime

