# src/use_cases/check_achievements.py
import uuid
from datetime import datetime, timedelta
from src.ports.repositories.progress_repository import IProgressRepository
from src.domain.entities.achievement import Achievement
from src.domain.value_objects.enums import AchievementType

class CheckAchievementsUseCase:
    """Caso de uso para verificar y otorgar logros a un usuario."""
    
    def __init__(self, progress_repository: IProgressRepository):
        self.progress_repository = progress_repository
    
    def execute(self, user_id: uuid.UUID) -> list[Achievement]:
        """
        Verifica todos los logros posibles y otorga los que aún no tiene el usuario.
        Retorna la lista de nuevos logros otorgados.
        """
        new_achievements = []
        
        user_progress = self.progress_repository.get_user_progress(user_id)
        if not user_progress:
            return new_achievements
        
        # 1. Verificar logro de letra completada (se verifica por letra)
        letter_progresses = self.progress_repository.get_all_letter_progress(user_id)
        for letter_progress in letter_progresses:
            if letter_progress.is_completed:
                achievement_type = AchievementType.LETRA_COMPLETADA
                if not self.progress_repository.has_achievement(
                    user_id, achievement_type.value, letter_progress.letter
                ):
                    achievement = Achievement(
                        user_id=user_id,
                        achievement_type=achievement_type,
                        letter=letter_progress.letter
                    )
                    self.progress_repository.save_achievement(achievement)
                    user_progress.increment_achievements()
                    new_achievements.append(achievement)
        
        # 2. Verificar logro de 100 prácticas
        if user_progress.total_practices >= 100:
            achievement_type = AchievementType.CIEN_PRACTICAS
            if not self.progress_repository.has_achievement(user_id, achievement_type.value):
                achievement = Achievement(
                    user_id=user_id,
                    achievement_type=achievement_type
                )
                self.progress_repository.save_achievement(achievement)
                user_progress.increment_achievements()
                new_achievements.append(achievement)
        
        # 3. Verificar logro de primera semana (7 días activos)
        if user_progress.active_days >= 7:
            achievement_type = AchievementType.PRIMERA_SEMANA
            if not self.progress_repository.has_achievement(user_id, achievement_type.value):
                achievement = Achievement(
                    user_id=user_id,
                    achievement_type=achievement_type
                )
                self.progress_repository.save_achievement(achievement)
                user_progress.increment_achievements()
                new_achievements.append(achievement)
        
        # 4. Verificar logro de 365 días
        if user_progress.active_days >= 365:
            achievement_type = AchievementType.TRESCIENTOS_SESENTA_DIAS
            if not self.progress_repository.has_achievement(user_id, achievement_type.value):
                achievement = Achievement(
                    user_id=user_id,
                    achievement_type=achievement_type
                )
                self.progress_repository.save_achievement(achievement)
                user_progress.increment_achievements()
                new_achievements.append(achievement)
        
        # 5. Verificar logro de puntuación 90+ (10 prácticas con score >= 90)
        # Contar prácticas con alta puntuación
        high_score_count = 0
        for letter_progress in letter_progresses:
            high_score_count += letter_progress.high_score_practices
        
        if high_score_count >= 10:
            achievement_type = AchievementType.PUNTUACION_90_PLUS
            if not self.progress_repository.has_achievement(user_id, achievement_type.value):
                achievement = Achievement(
                    user_id=user_id,
                    achievement_type=achievement_type
                )
                self.progress_repository.save_achievement(achievement)
                user_progress.increment_achievements()
                new_achievements.append(achievement)
        
        # Guardar progreso actualizado
        if new_achievements:
            self.progress_repository.save_user_progress(user_progress)
        
        return new_achievements

