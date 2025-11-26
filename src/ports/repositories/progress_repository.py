# src/ports/repositories/progress_repository.py
from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from src.domain.entities.user_progress import UserProgress
from src.domain.entities.letter_progress import LetterProgress
from src.domain.entities.achievement import Achievement

class IProgressRepository(ABC):
    """Puerto (interfaz) para el repositorio de progreso."""
    
    @abstractmethod
    def get_user_progress(self, user_id: uuid.UUID) -> Optional[UserProgress]:
        """Obtiene el progreso general de un usuario."""
        pass
    
    @abstractmethod
    def save_user_progress(self, user_progress: UserProgress) -> None:
        """Guarda o actualiza el progreso general de un usuario."""
        pass
    
    @abstractmethod
    def get_letter_progress(self, user_id: uuid.UUID, letter: str) -> Optional[LetterProgress]:
        """Obtiene el progreso de un usuario para una letra específica."""
        pass
    
    @abstractmethod
    def get_all_letter_progress(self, user_id: uuid.UUID) -> List[LetterProgress]:
        """Obtiene el progreso de todas las letras de un usuario."""
        pass
    
    @abstractmethod
    def save_letter_progress(self, letter_progress: LetterProgress) -> None:
        """Guarda o actualiza el progreso de una letra."""
        pass
    
    @abstractmethod
    def get_achievements(self, user_id: uuid.UUID) -> List[Achievement]:
        """Obtiene todos los logros de un usuario."""
        pass
    
    @abstractmethod
    def save_achievement(self, achievement: Achievement) -> None:
        """Guarda un nuevo logro."""
        pass
    
    @abstractmethod
    def has_achievement(self, user_id: uuid.UUID, achievement_type: str, letter: Optional[str] = None) -> bool:
        """Verifica si un usuario ya tiene un logro específico."""
        pass
    
    @abstractmethod
    def add_activity_day(self, user_id: uuid.UUID, activity_date: str) -> None:
        """Registra un día de actividad para un usuario."""
        pass
    
    @abstractmethod
    def get_activity_days_count(self, user_id: uuid.UUID) -> int:
        """Obtiene el número de días únicos de actividad de un usuario."""
        pass
    
    @abstractmethod
    def get_weekly_progress(self, user_id: uuid.UUID, start_date: str, end_date: str) -> dict:
        """Obtiene el progreso semanal de un usuario."""
        pass

