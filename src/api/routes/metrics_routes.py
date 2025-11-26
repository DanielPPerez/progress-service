# src/api/routes/metrics_routes.py
from fastapi import APIRouter, Depends, HTTPException, status
import uuid
from typing import List
from datetime import date

# DTOs
from src.use_cases.dtos import (
    UserMetricsDTO, LetterProgressDTO, AchievementDTO, WeeklyProgressDTO, PracticeCompletedEventDTO
)

# Casos de Uso
from src.use_cases.get_user_metrics import GetUserMetricsUseCase
from src.use_cases.get_letter_progress import GetLetterProgressUseCase
from src.use_cases.get_achievements import GetAchievementsUseCase
from src.use_cases.get_weekly_progress import GetWeeklyProgressUseCase
from src.use_cases.update_progress_from_practice import UpdateProgressFromPracticeUseCase
from src.use_cases.check_achievements import CheckAchievementsUseCase

# Dependencias
from sqlalchemy.orm import Session
from src.adapters.repositories.database import get_db
from src.adapters.repositories.mysql_progress_repository import MySQLProgressRepository

router = APIRouter(prefix="/api/v1/metrics", tags=["Métricas de Progreso"])

# --- Inyección de Dependencias ---
def get_progress_repository(db: Session = Depends(get_db)) -> MySQLProgressRepository:
    """Dependencia para obtener el repositorio de progreso."""
    return MySQLProgressRepository(db=db)

# --- Endpoints ---

@router.get("/{user_id}", response_model=UserMetricsDTO, status_code=status.HTTP_200_OK)
def get_user_metrics(
    user_id: uuid.UUID,
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene las métricas generales de un usuario:
    - Días activos
    - Total de prácticas
    - Total de logros
    """
    use_case = GetUserMetricsUseCase(repo)
    return use_case.execute(user_id)

@router.get("/{user_id}/letters", response_model=List[LetterProgressDTO], status_code=status.HTTP_200_OK)
def get_letter_progress(
    user_id: uuid.UUID,
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene el progreso de todas las letras de un usuario.
    Muestra el progreso por cada letra, incluyendo si está completada al 100%.
    """
    use_case = GetLetterProgressUseCase(repo)
    return use_case.execute(user_id)

@router.get("/{user_id}/achievements", response_model=List[AchievementDTO], status_code=status.HTTP_200_OK)
def get_achievements(
    user_id: uuid.UUID,
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene todos los logros desbloqueados por un usuario.
    """
    use_case = GetAchievementsUseCase(repo)
    return use_case.execute(user_id)

@router.get("/{user_id}/weekly-progress", response_model=WeeklyProgressDTO, status_code=status.HTTP_200_OK)
def get_weekly_progress(
    user_id: uuid.UUID,
    week_start: date = None,
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene el progreso semanal de un usuario.
    Si no se especifica week_start, usa la semana actual.
    """
    use_case = GetWeeklyProgressUseCase(repo)
    return use_case.execute(user_id, week_start)

@router.post("/practice-completed", status_code=status.HTTP_200_OK)
def practice_completed(
    event: PracticeCompletedEventDTO,
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Webhook/endpoint para actualizar métricas cuando se completa una práctica.
    Este endpoint debería ser llamado por trace-service cuando una práctica se completa.
    
    También verifica y otorga logros automáticamente.
    """
    # Actualizar progreso
    update_uc = UpdateProgressFromPracticeUseCase(repo)
    result = update_uc.execute(event)
    
    # Verificar logros
    check_uc = CheckAchievementsUseCase(repo)
    user_id = uuid.UUID(event.user_id)
    new_achievements = check_uc.execute(user_id)
    
    return {
        "message": "Progreso actualizado exitosamente",
        "letter_completed": result.get("letter_completed", False),
        "letter": result.get("letter"),
        "new_achievements_count": len(new_achievements),
        "new_achievements": [
            {
                "achievement_type": a.achievement_type.value,
                "letter": a.letter
            }
            for a in new_achievements
        ]
    }

