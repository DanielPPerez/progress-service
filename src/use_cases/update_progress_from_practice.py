# src/use_cases/update_progress_from_practice.py
import uuid
from datetime import datetime
from src.ports.repositories.progress_repository import IProgressRepository
from src.use_cases.dtos import PracticeCompletedEventDTO
from src.domain.entities.user_progress import UserProgress
from src.domain.entities.letter_progress import LetterProgress

class UpdateProgressFromPracticeUseCase:
    """Caso de uso para actualizar el progreso cuando se completa una práctica."""
    
    def __init__(self, progress_repository: IProgressRepository):
        self.progress_repository = progress_repository
    
    def execute(self, event: PracticeCompletedEventDTO) -> None:
        """
        Actualiza el progreso del usuario basado en una práctica completada.
        - Actualiza el progreso general del usuario
        - Actualiza el progreso de la letra específica
        - Registra el día de actividad
        """
        user_id = uuid.UUID(event.user_id)
        activity_date = event.completed_at.date().isoformat()
        
        # 1. Actualizar progreso general del usuario
        user_progress = self.progress_repository.get_user_progress(user_id)
        if not user_progress:
            user_progress = UserProgress(
                user_id=user_id,
                total_practices=0,
                active_days=0,
                total_achievements=0
            )
        
        user_progress.increment_practices()
        user_progress.update_activity_date(event.completed_at)
        self.progress_repository.save_user_progress(user_progress)
        
        # 2. Registrar día de actividad
        self.progress_repository.add_activity_day(user_id, activity_date)
        
        # Actualizar días activos
        active_days = self.progress_repository.get_activity_days_count(user_id)
        if active_days != user_progress.active_days:
            user_progress.active_days = active_days
            self.progress_repository.save_user_progress(user_progress)
        
        # 3. Actualizar progreso de la letra
        letter_progress = self.progress_repository.get_letter_progress(user_id, event.letter)
        if not letter_progress:
            letter_progress = LetterProgress(
                user_id=user_id,
                letter=event.letter,
                total_practices=0,
                average_score=0.0,
                is_completed=False,
                high_score_practices=0
            )
        
        was_completed = letter_progress.is_completed
        letter_progress.add_practice(event.score)
        
        # Si la letra se acaba de completar, esto se manejará en check_achievements
        self.progress_repository.save_letter_progress(letter_progress)
        
        return {
            "letter_completed": letter_progress.is_completed and not was_completed,
            "letter": event.letter
        }

