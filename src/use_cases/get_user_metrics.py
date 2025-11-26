# src/use_cases/get_user_metrics.py
import uuid
from typing import Optional
from src.ports.repositories.progress_repository import IProgressRepository
from src.use_cases.dtos import UserMetricsDTO
from src.domain.entities.user_progress import UserProgress

class GetUserMetricsUseCase:
    """Caso de uso para obtener las métricas generales de un usuario."""
    
    def __init__(self, progress_repository: IProgressRepository):
        self.progress_repository = progress_repository
    
    def execute(self, user_id: uuid.UUID) -> UserMetricsDTO:
        """
        Obtiene las métricas generales de un usuario.
        Si el usuario no existe, crea un registro inicial con valores en cero.
        """
        user_progress = self.progress_repository.get_user_progress(user_id)
        
        # Si no existe, crear uno nuevo
        if not user_progress:
            user_progress = UserProgress(
                user_id=user_id,
                total_practices=0,
                active_days=0,
                total_achievements=0
            )
            self.progress_repository.save_user_progress(user_progress)
        
        # Obtener días activos actualizados
        active_days = self.progress_repository.get_activity_days_count(user_id)
        if active_days != user_progress.active_days:
            user_progress.active_days = active_days
            self.progress_repository.save_user_progress(user_progress)
        
        return UserMetricsDTO(
            user_id=str(user_progress.user_id),
            total_practices=user_progress.total_practices,
            active_days=user_progress.active_days,
            total_achievements=user_progress.total_achievements,
            last_activity_date=user_progress.last_activity_date
        )

