# src/domain/entities/user_progress.py
import uuid
import datetime
from pydantic import BaseModel, Field

class UserProgress(BaseModel):
    """Entidad que representa el progreso general de un usuario."""
    user_id: uuid.UUID
    total_practices: int = Field(default=0, ge=0)
    active_days: int = Field(default=0, ge=0)
    total_achievements: int = Field(default=0, ge=0)
    last_activity_date: datetime.datetime | None = None
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)

    def increment_practices(self):
        """Incrementa el contador de prácticas."""
        self.total_practices += 1
        self.updated_at = datetime.datetime.utcnow()

    def update_activity_date(self, activity_date: datetime.datetime):
        """Actualiza la fecha de última actividad."""
        self.last_activity_date = activity_date
        self.updated_at = datetime.datetime.utcnow()

    def increment_achievements(self):
        """Incrementa el contador de logros."""
        self.total_achievements += 1
        self.updated_at = datetime.datetime.utcnow()

