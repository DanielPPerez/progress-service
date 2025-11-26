# src/adapters/repositories/mysql_progress_repository.py
from typing import Optional, List
import uuid
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from src.ports.repositories.progress_repository import IProgressRepository

# Entidades de dominio
from src.domain.entities.user_progress import UserProgress
from src.domain.entities.letter_progress import LetterProgress
from src.domain.entities.achievement import Achievement

# Modelos de base de datos
from .db_models import UserProgressDB, LetterProgressDB, AchievementDB, UserActivityDayDB

class MySQLProgressRepository(IProgressRepository):
    """Implementación MySQL del repositorio de progreso."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_progress(self, user_id: uuid.UUID) -> Optional[UserProgress]:
        """Obtiene el progreso general de un usuario."""
        user_progress_db = self.db.query(UserProgressDB).filter(
            UserProgressDB.user_id == str(user_id)
        ).first()
        
        if not user_progress_db:
            return None
        
        return self._map_db_to_user_progress(user_progress_db)
    
    def save_user_progress(self, user_progress: UserProgress) -> None:
        """Guarda o actualiza el progreso general de un usuario."""
        user_progress_db = self.db.query(UserProgressDB).filter(
            UserProgressDB.user_id == str(user_progress.user_id)
        ).first()
        
        if user_progress_db:
            # Actualizar
            user_progress_db.total_practices = user_progress.total_practices
            user_progress_db.active_days = user_progress.active_days
            user_progress_db.total_achievements = user_progress.total_achievements
            user_progress_db.last_activity_date = user_progress.last_activity_date
            user_progress_db.updated_at = datetime.utcnow()
        else:
            # Crear nuevo
            user_progress_db = self._map_user_progress_to_db(user_progress)
            self.db.add(user_progress_db)
        
        self.db.commit()
    
    def get_letter_progress(self, user_id: uuid.UUID, letter: str) -> Optional[LetterProgress]:
        """Obtiene el progreso de un usuario para una letra específica."""
        letter_progress_db = self.db.query(LetterProgressDB).filter(
            and_(
                LetterProgressDB.user_id == str(user_id),
                LetterProgressDB.letter == letter
            )
        ).first()
        
        if not letter_progress_db:
            return None
        
        return self._map_db_to_letter_progress(letter_progress_db)
    
    def get_all_letter_progress(self, user_id: uuid.UUID) -> List[LetterProgress]:
        """Obtiene el progreso de todas las letras de un usuario."""
        letter_progresses_db = self.db.query(LetterProgressDB).filter(
            LetterProgressDB.user_id == str(user_id)
        ).all()
        
        return [self._map_db_to_letter_progress(lp) for lp in letter_progresses_db]
    
    def save_letter_progress(self, letter_progress: LetterProgress) -> None:
        """Guarda o actualiza el progreso de una letra."""
        letter_progress_db = self.db.query(LetterProgressDB).filter(
            and_(
                LetterProgressDB.user_id == str(letter_progress.user_id),
                LetterProgressDB.letter == letter_progress.letter
            )
        ).first()
        
        if letter_progress_db:
            # Actualizar
            letter_progress_db.total_practices = letter_progress.total_practices
            letter_progress_db.average_score = letter_progress.average_score
            letter_progress_db.is_completed = letter_progress.is_completed
            letter_progress_db.completed_at = letter_progress.completed_at
            letter_progress_db.high_score_practices = letter_progress.high_score_practices
        else:
            # Crear nuevo
            letter_progress_db = self._map_letter_progress_to_db(letter_progress)
            self.db.add(letter_progress_db)
        
        self.db.commit()
    
    def get_achievements(self, user_id: uuid.UUID) -> List[Achievement]:
        """Obtiene todos los logros de un usuario."""
        achievements_db = self.db.query(AchievementDB).filter(
            AchievementDB.user_id == str(user_id)
        ).order_by(AchievementDB.unlocked_at.desc()).all()
        
        return [self._map_db_to_achievement(a) for a in achievements_db]
    
    def save_achievement(self, achievement: Achievement) -> None:
        """Guarda un nuevo logro."""
        achievement_db = self._map_achievement_to_db(achievement)
        self.db.add(achievement_db)
        self.db.commit()
    
    def has_achievement(self, user_id: uuid.UUID, achievement_type: str, letter: Optional[str] = None) -> bool:
        """Verifica si un usuario ya tiene un logro específico."""
        query = self.db.query(AchievementDB).filter(
            and_(
                AchievementDB.user_id == str(user_id),
                AchievementDB.achievement_type == achievement_type
            )
        )
        
        if letter:
            query = query.filter(AchievementDB.letter == letter)
        else:
            query = query.filter(AchievementDB.letter.is_(None))
        
        return query.first() is not None
    
    def add_activity_day(self, user_id: uuid.UUID, activity_date: str) -> None:
        """Registra un día de actividad para un usuario."""
        activity_date_obj = date.fromisoformat(activity_date)
        
        # Verificar si ya existe
        existing = self.db.query(UserActivityDayDB).filter(
            and_(
                UserActivityDayDB.user_id == str(user_id),
                UserActivityDayDB.activity_date == activity_date_obj
            )
        ).first()
        
        if not existing:
            activity_day_db = UserActivityDayDB(
                user_id=str(user_id),
                activity_date=activity_date_obj
            )
            self.db.add(activity_day_db)
            self.db.commit()
    
    def get_activity_days_count(self, user_id: uuid.UUID) -> int:
        """Obtiene el número de días únicos de actividad de un usuario."""
        count = self.db.query(func.count(UserActivityDayDB.id)).filter(
            UserActivityDayDB.user_id == str(user_id)
        ).scalar()
        
        return count or 0
    
    def get_weekly_progress(self, user_id: uuid.UUID, start_date: str, end_date: str) -> dict:
        """Obtiene el progreso semanal de un usuario."""
        start_date_obj = date.fromisoformat(start_date)
        end_date_obj = date.fromisoformat(end_date)
        
        # Contar días activos en el rango
        days_active = self.db.query(func.count(func.distinct(UserActivityDayDB.activity_date))).filter(
            and_(
                UserActivityDayDB.user_id == str(user_id),
                UserActivityDayDB.activity_date >= start_date_obj,
                UserActivityDayDB.activity_date <= end_date_obj
            )
        ).scalar() or 0
        
        # Para prácticas y promedio, necesitaríamos consultar trace-service
        # Por ahora retornamos datos básicos
        # En una implementación completa, esto podría hacer una llamada HTTP a trace-service
        # o tener una tabla de prácticas en este servicio
        
        return {
            'practices_count': 0,  # Se calcularía consultando trace-service
            'days_active': days_active,
            'average_score': 0.0  # Se calcularía consultando trace-service
        }
    
    # --- MÉTODOS PRIVADOS DE MAPEO ---
    
    def _map_db_to_user_progress(self, db_model: UserProgressDB) -> UserProgress:
        """Mapea un modelo de BD a una entidad de dominio."""
        return UserProgress(
            user_id=uuid.UUID(db_model.user_id),
            total_practices=db_model.total_practices,
            active_days=db_model.active_days,
            total_achievements=db_model.total_achievements,
            last_activity_date=db_model.last_activity_date,
            created_at=db_model.created_at,
            updated_at=db_model.updated_at
        )
    
    def _map_user_progress_to_db(self, entity: UserProgress) -> UserProgressDB:
        """Mapea una entidad de dominio a un modelo de BD."""
        return UserProgressDB(
            user_id=str(entity.user_id),
            total_practices=entity.total_practices,
            active_days=entity.active_days,
            total_achievements=entity.total_achievements,
            last_activity_date=entity.last_activity_date,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )
    
    def _map_db_to_letter_progress(self, db_model: LetterProgressDB) -> LetterProgress:
        """Mapea un modelo de BD a una entidad de dominio."""
        return LetterProgress(
            user_id=uuid.UUID(db_model.user_id),
            letter=db_model.letter,
            total_practices=db_model.total_practices,
            average_score=db_model.average_score,
            is_completed=db_model.is_completed,
            completed_at=db_model.completed_at,
            high_score_practices=db_model.high_score_practices
        )
    
    def _map_letter_progress_to_db(self, entity: LetterProgress) -> LetterProgressDB:
        """Mapea una entidad de dominio a un modelo de BD."""
        return LetterProgressDB(
            user_id=str(entity.user_id),
            letter=entity.letter,
            total_practices=entity.total_practices,
            average_score=entity.average_score,
            is_completed=entity.is_completed,
            completed_at=entity.completed_at,
            high_score_practices=entity.high_score_practices
        )
    
    def _map_db_to_achievement(self, db_model: AchievementDB) -> Achievement:
        """Mapea un modelo de BD a una entidad de dominio."""
        from src.domain.value_objects.enums import AchievementType
        return Achievement(
            achievement_id=uuid.UUID(db_model.achievement_id),
            user_id=uuid.UUID(db_model.user_id),
            achievement_type=AchievementType(db_model.achievement_type.value),
            letter=db_model.letter,
            unlocked_at=db_model.unlocked_at
        )
    
    def _map_achievement_to_db(self, entity: Achievement) -> AchievementDB:
        """Mapea una entidad de dominio a un modelo de BD."""
        return AchievementDB(
            achievement_id=str(entity.achievement_id),
            user_id=str(entity.user_id),
            achievement_type=entity.achievement_type,
            letter=entity.letter,
            unlocked_at=entity.unlocked_at
        )

