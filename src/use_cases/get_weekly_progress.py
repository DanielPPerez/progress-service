# src/use_cases/get_weekly_progress.py
import uuid
from datetime import datetime, timedelta
from src.ports.repositories.progress_repository import IProgressRepository
from src.use_cases.dtos import WeeklyProgressDTO

class GetWeeklyProgressUseCase:
    """Caso de uso para obtener el progreso semanal de un usuario."""
    
    def __init__(self, progress_repository: IProgressRepository):
        self.progress_repository = progress_repository
    
    def execute(self, user_id: uuid.UUID, week_start: datetime.date = None) -> WeeklyProgressDTO:
        """
        Obtiene el progreso semanal de un usuario.
        Si no se especifica week_start, usa la semana actual.
        """
        if week_start is None:
            today = datetime.now().date()
            # Calcular el lunes de la semana actual
            days_since_monday = today.weekday()
            week_start = today - timedelta(days=days_since_monday)
        
        week_end = week_start + timedelta(days=6)
        
        start_date_str = week_start.isoformat()
        end_date_str = week_end.isoformat()
        
        weekly_data = self.progress_repository.get_weekly_progress(
            user_id, start_date_str, end_date_str
        )
        
        return WeeklyProgressDTO(
            user_id=str(user_id),
            week_start=week_start,
            week_end=week_end,
            practices_count=weekly_data.get('practices_count', 0),
            days_active=weekly_data.get('days_active', 0),
            average_score=weekly_data.get('average_score', 0.0)
        )

