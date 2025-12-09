# src/use_cases/dtos.py
from pydantic import BaseModel, Field, validator, UUID4
from typing import Optional, List
import datetime
from datetime import date
from src.domain.value_objects.enums import AchievementType

class UserMetricsDTO(BaseModel):
    """DTO para las métricas generales de un usuario."""
    user_id: str
    total_practices: int = Field(..., ge=0, description="Total de prácticas (no negativo)")
    active_days: int = Field(..., ge=0, description="Días activos (no negativo)")
    total_achievements: int = Field(..., ge=0, description="Total de logros (no negativo)")
    last_activity_date: Optional[datetime.datetime] = None
    
    @validator('user_id')
    def validate_user_id(cls, v):
        """Valida que user_id sea un UUID válido."""
        import uuid
        try:
            uuid.UUID(v)
            return v
        except (ValueError, TypeError):
            raise ValueError(f"UUID inválido: {v}")
    
    @validator('last_activity_date')
    def validate_last_activity_date(cls, v):
        """Valida que la fecha de última actividad no sea futura."""
        if v:
            now = datetime.datetime.utcnow()
            if v > now:
                raise ValueError(f"La fecha de última actividad ({v}) no puede ser futura")
        return v

class LetterProgressDTO(BaseModel):
    """DTO para el progreso de una letra."""
    letter: str = Field(..., min_length=1, max_length=1, description="Letra (un solo carácter)")
    total_practices: int = Field(..., ge=0, description="Total de prácticas (no negativo)")
    average_score: float = Field(..., ge=0.0, le=100.0, description="Puntuación promedio (0-100)")
    is_completed: bool
    completed_at: Optional[datetime.datetime] = None
    high_score_practices: int = Field(..., ge=0, description="Prácticas con score alto (no negativo)")
    
    @validator('letter')
    def validate_letter(cls, v):
        """Valida y sanitiza la letra."""
        if not v:
            raise ValueError("La letra no puede estar vacía")
        # Trim y sanitización básica
        v = v.strip()
        v = ''.join(char for char in v if ord(char) >= 32 and ord(char) != 127)
        if not v or len(v) != 1:
            raise ValueError("La letra debe ser un solo carácter")
        return v
    
    @validator('completed_at')
    def validate_completed_at(cls, v):
        """Valida que la fecha de completado no sea futura."""
        if v:
            now = datetime.datetime.utcnow()
            if v > now:
                raise ValueError(f"La fecha de completado ({v}) no puede ser futura")
        return v

class AchievementDTO(BaseModel):
    """DTO para un logro."""
    achievement_id: str
    achievement_type: AchievementType
    letter: Optional[str] = Field(None, max_length=1, description="Letra asociada (opcional)")
    unlocked_at: datetime.datetime
    
    @validator('achievement_id')
    def validate_achievement_id(cls, v):
        """Valida que achievement_id sea un UUID válido."""
        import uuid
        try:
            uuid.UUID(v)
            return v
        except (ValueError, TypeError):
            raise ValueError(f"UUID inválido: {v}")
    
    @validator('letter')
    def validate_letter(cls, v):
        """Valida y sanitiza la letra si está presente."""
        if v:
            # Trim y sanitización básica
            v = v.strip()
            v = ''.join(char for char in v if ord(char) >= 32 and ord(char) != 127)
            if len(v) != 1:
                raise ValueError("La letra debe ser un solo carácter")
        return v
    
    @validator('unlocked_at')
    def validate_unlocked_at(cls, v):
        """Valida que la fecha de desbloqueo no sea futura."""
        now = datetime.datetime.utcnow()
        if v > now:
            raise ValueError(f"La fecha de desbloqueo ({v}) no puede ser futura")
        return v

class WeeklyProgressDTO(BaseModel):
    """DTO para el progreso semanal."""
    user_id: str
    week_start: datetime.date
    week_end: datetime.date
    practices_count: int = Field(..., ge=0, description="Número de prácticas (no negativo)")
    days_active: int = Field(..., ge=0, le=7, description="Días activos en la semana (0-7)")
    average_score: float = Field(..., ge=0.0, le=100.0, description="Puntuación promedio (0-100)")
    
    @validator('user_id')
    def validate_user_id(cls, v):
        """Valida que user_id sea un UUID válido."""
        import uuid
        try:
            uuid.UUID(v)
            return v
        except (ValueError, TypeError):
            raise ValueError(f"UUID inválido: {v}")
    
    @validator('week_end')
    def validate_week_end(cls, v, values):
        """Valida que week_end sea posterior o igual a week_start."""
        if 'week_start' in values:
            if v < values['week_start']:
                raise ValueError(f"La fecha de fin ({v}) debe ser posterior o igual a la fecha de inicio ({values['week_start']})")
        return v
    
    @validator('week_start', 'week_end')
    def validate_dates_not_future(cls, v):
        """Valida que las fechas no sean futuras."""
        today = date.today()
        if v > today:
            raise ValueError(f"La fecha ({v}) no puede ser futura")
        return v

class PracticeCompletedEventDTO(BaseModel):
    """DTO para el evento de práctica completada."""
    user_id: str
    practice_id: str
    letter: str = Field(..., min_length=1, max_length=1, description="Letra (un solo carácter)")
    score: int = Field(..., ge=0, le=100, description="Puntuación (0-100)")
    completed_at: datetime.datetime
    
    @validator('user_id', 'practice_id')
    def validate_uuids(cls, v):
        """Valida que los IDs sean UUIDs válidos."""
        import uuid
        try:
            uuid.UUID(v)
            return v
        except (ValueError, TypeError):
            raise ValueError(f"UUID inválido: {v}")
    
    @validator('letter')
    def validate_letter(cls, v):
        """Valida y sanitiza la letra."""
        if not v:
            raise ValueError("La letra no puede estar vacía")
        # Trim y sanitización básica
        v = v.strip()
        v = ''.join(char for char in v if ord(char) >= 32 and ord(char) != 127)
        if not v or len(v) != 1:
            raise ValueError("La letra debe ser un solo carácter")
        return v
    
    @validator('score')
    def validate_score(cls, v):
        """Valida que el score esté en el rango permitido."""
        if v < 0:
            raise ValueError(f"El score ({v}) no puede ser menor que 0")
        if v > 100:
            raise ValueError(f"El score ({v}) no puede ser mayor que 100")
        return v
    
    @validator('completed_at')
    def validate_completed_at(cls, v):
        """Valida que la fecha de completado no sea futura."""
        now = datetime.datetime.utcnow()
        if v > now:
            raise ValueError(f"La fecha de completado ({v}) no puede ser futura")
        return v

