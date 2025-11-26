# src/use_cases/get_achievements.py
import uuid
from typing import List
from src.ports.repositories.progress_repository import IProgressRepository
from src.use_cases.dtos import AchievementDTO

class GetAchievementsUseCase:
    """Caso de uso para obtener los logros de un usuario."""
    
    def __init__(self, progress_repository: IProgressRepository):
        self.progress_repository = progress_repository
    
    def execute(self, user_id: uuid.UUID) -> List[AchievementDTO]:
        """Obtiene todos los logros desbloqueados por un usuario."""
        achievements = self.progress_repository.get_achievements(user_id)
        
        return [
            AchievementDTO(
                achievement_id=str(a.achievement_id),
                achievement_type=a.achievement_type,
                letter=a.letter,
                unlocked_at=a.unlocked_at
            )
            for a in achievements
        ]

