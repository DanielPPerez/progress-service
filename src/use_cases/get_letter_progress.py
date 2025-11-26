# src/use_cases/get_letter_progress.py
import uuid
from typing import List
from src.ports.repositories.progress_repository import IProgressRepository
from src.use_cases.dtos import LetterProgressDTO

class GetLetterProgressUseCase:
    """Caso de uso para obtener el progreso de las letras de un usuario."""
    
    def __init__(self, progress_repository: IProgressRepository):
        self.progress_repository = progress_repository
    
    def execute(self, user_id: uuid.UUID) -> List[LetterProgressDTO]:
        """Obtiene el progreso de todas las letras de un usuario."""
        letter_progresses = self.progress_repository.get_all_letter_progress(user_id)
        
        return [
            LetterProgressDTO(
                letter=lp.letter,
                total_practices=lp.total_practices,
                average_score=lp.average_score,
                is_completed=lp.is_completed,
                completed_at=lp.completed_at,
                high_score_practices=lp.high_score_practices
            )
            for lp in letter_progresses
        ]

