# src/domain/entities/letter_progress.py
import uuid
import datetime
from typing import Optional
from pydantic import BaseModel, Field

class LetterProgress(BaseModel):
    """Entidad que representa el progreso de un usuario en una letra específica."""
    user_id: uuid.UUID
    letter: str  # LetraPermitida como string
    total_practices: int = Field(default=0, ge=0)
    average_score: float = Field(default=0.0, ge=0.0, le=100.0)
    is_completed: bool = Field(default=False)
    completed_at: Optional[datetime.datetime] = None
    high_score_practices: int = Field(default=0, ge=0)  # Prácticas con score >= 90

    def add_practice(self, score: int):
        """
        Añade una nueva práctica y actualiza el promedio.
        Una letra se considera completada al 100% cuando tiene al menos 3 prácticas con score >= 90.
        """
        self.total_practices += 1
        
        # Actualizar promedio
        if self.total_practices == 1:
            self.average_score = float(score)
        else:
            # Promedio ponderado
            total_score = self.average_score * (self.total_practices - 1) + score
            self.average_score = total_score / self.total_practices
        
        # Contar prácticas con alta puntuación
        if score >= 90:
            self.high_score_practices += 1
        
        # Verificar si se completa la letra (3 prácticas con score >= 90)
        if not self.is_completed and self.high_score_practices >= 3:
            self.is_completed = True
            self.completed_at = datetime.datetime.utcnow()

