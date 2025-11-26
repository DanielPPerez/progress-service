# src/domain/value_objects/enums.py
from enum import Enum

class AchievementType(str, Enum):
    """Tipos de logros que puede desbloquear un usuario."""
    PRIMERA_SEMANA = "primera_semana"           # 7 días activos consecutivos
    LETRA_COMPLETADA = "letra_completada"       # 100% de una letra (3 prácticas con score >= 90)
    CIEN_PRACTICAS = "cien_practicas"          # 100 prácticas totales completadas
    PUNTUACION_90_PLUS = "puntuacion_90_plus"  # 10 prácticas con score >= 90
    TRESCIENTOS_SESENTA_DIAS = "365_dias"      # 365 días activos

