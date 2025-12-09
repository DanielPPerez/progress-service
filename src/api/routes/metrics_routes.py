# src/api/routes/metrics_routes.py
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import UUID4
from typing import List, Optional
from datetime import date
import uuid
from src.api.security import get_current_user_id_from_context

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
    user_id: UUID4,  # Pydantic valida automáticamente el formato UUID
    context_user_id: uuid.UUID = Depends(get_current_user_id_from_context),
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene las métricas generales de un usuario:
    - Días activos
    - Total de prácticas
    - Total de logros
    
    Validaciones aplicadas:
    - UUID válido (validado automáticamente por Pydantic UUID4)
    - Validación contextual: solo puede ver sus propias métricas
    """
    # Validación contextual: solo puede ver sus propias métricas
    if user_id != context_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver las métricas de otro usuario."
        )
    
    try:
        use_case = GetUserMetricsUseCase(repo)
        return use_case.execute(user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        # No exponer detalles del error interno
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las métricas del usuario"
        )

@router.get("/{user_id}/letters", response_model=List[LetterProgressDTO], status_code=status.HTTP_200_OK)
def get_letter_progress(
    user_id: UUID4,  # Pydantic valida automáticamente el formato UUID
    context_user_id: uuid.UUID = Depends(get_current_user_id_from_context),
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene el progreso de todas las letras de un usuario.
    Muestra el progreso por cada letra, incluyendo si está completada al 100%.
    
    Validaciones aplicadas:
    - UUID válido (validado automáticamente por Pydantic UUID4)
    - Validación contextual: solo puede ver su propio progreso
    """
    # Validación contextual: solo puede ver su propio progreso
    if user_id != context_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver el progreso de otro usuario."
        )
    
    try:
        use_case = GetLetterProgressUseCase(repo)
        return use_case.execute(user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        # No exponer detalles del error interno
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener el progreso de letras"
        )

@router.get("/{user_id}/achievements", response_model=List[AchievementDTO], status_code=status.HTTP_200_OK)
def get_achievements(
    user_id: UUID4,  # Pydantic valida automáticamente el formato UUID
    context_user_id: uuid.UUID = Depends(get_current_user_id_from_context),
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene todos los logros desbloqueados por un usuario.
    
    Validaciones aplicadas:
    - UUID válido (validado automáticamente por Pydantic UUID4)
    - Validación contextual: solo puede ver sus propios logros
    """
    # Validación contextual: solo puede ver sus propios logros
    if user_id != context_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver los logros de otro usuario."
        )
    
    try:
        use_case = GetAchievementsUseCase(repo)
        return use_case.execute(user_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        # No exponer detalles del error interno
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener los logros"
        )

@router.get("/{user_id}/weekly-progress", response_model=WeeklyProgressDTO, status_code=status.HTTP_200_OK)
def get_weekly_progress(
    user_id: UUID4,  # Pydantic valida automáticamente el formato UUID
    week_start: Optional[date] = None,
    context_user_id: uuid.UUID = Depends(get_current_user_id_from_context),
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Obtiene el progreso semanal de un usuario.
    Si no se especifica week_start, usa la semana actual.
    
    Validaciones aplicadas:
    - UUID válido (validado automáticamente por Pydantic UUID4)
    - Validación contextual: solo puede ver su propio progreso
    - Fecha no futura (validada en el DTO)
    - Rango de fechas válido (week_end >= week_start)
    """
    # Validación contextual: solo puede ver su propio progreso
    if user_id != context_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para ver el progreso semanal de otro usuario."
        )
    
    try:
        # Validar que week_start no sea futura si se proporciona
        if week_start:
            from src.api.validators import validate_date_not_future
            validate_date_not_future(week_start)
        
        use_case = GetWeeklyProgressUseCase(repo)
        return use_case.execute(user_id, week_start)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        # No exponer detalles del error interno
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener el progreso semanal"
        )

@router.post("/practice-completed", status_code=status.HTTP_200_OK)
def practice_completed(
    event: PracticeCompletedEventDTO,
    repo: MySQLProgressRepository = Depends(get_progress_repository)
):
    """
    Webhook/endpoint para actualizar métricas cuando se completa una práctica.
    Este endpoint debería ser llamado por trace-service cuando una práctica se completa.
    
    También verifica y otorga logros automáticamente.
    
    Validaciones aplicadas:
    - UUIDs válidos (user_id, practice_id)
    - Letra válida (un solo carácter, sanitizada)
    - Score en rango (0-100)
    - Fecha no futura (completed_at)
    """
    try:
        # Las validaciones del DTO ya se aplicaron automáticamente por Pydantic
        # Convertir user_id a UUID para el use case
        import uuid
        user_id = uuid.UUID(event.user_id)
        
        # Actualizar progreso
        update_uc = UpdateProgressFromPracticeUseCase(repo)
        result = update_uc.execute(event)
        
        # Verificar logros
        check_uc = CheckAchievementsUseCase(repo)
        new_achievements = check_uc.execute(user_id)
        
        # Sanitizar campos de texto en la respuesta
        letter = result.get("letter")
        if letter:
            from src.api.validators import sanitize_string
            letter = sanitize_string(letter, max_length=1)
        
        return {
            "message": "Progreso actualizado exitosamente",
            "letter_completed": result.get("letter_completed", False),
            "letter": letter,
            "new_achievements_count": len(new_achievements),
            "new_achievements": [
                {
                    "achievement_type": a.achievement_type.value,
                    "letter": sanitize_string(a.letter, max_length=1) if a.letter else None
                }
                for a in new_achievements
            ]
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        # No exponer detalles del error interno
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al actualizar el progreso"
        )

