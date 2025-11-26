# src/domain/entities/achievement.py
import uuid
import datetime
from typing import Optional
from pydantic import BaseModel, Field
from ..value_objects.enums import AchievementType

class Achievement(BaseModel):
    """Entidad que representa un logro desbloqueado por un usuario."""
    achievement_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    user_id: uuid.UUID
    achievement_type: AchievementType
    letter: Optional[str] = None  # Letra asociada si es un logro de letra completada
    unlocked_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

