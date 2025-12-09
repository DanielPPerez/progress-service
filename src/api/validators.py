"""
Utilidades de validación y sanitización para el servicio de progreso.
Implementa validaciones robustas según los estándares de seguridad OWASP.
"""
from typing import Optional
from datetime import date, datetime
from pydantic import UUID4


def sanitize_string(value: str, max_length: Optional[int] = None) -> str:
    """
    Sanitiza un string eliminando caracteres peligrosos y aplicando trim.
    
    Args:
        value: String a sanitizar
        max_length: Longitud máxima permitida (opcional)
        
    Returns:
        String sanitizado
    """
    if not value:
        return ""
    
    # Trim de espacios al inicio y final
    value = value.strip()
    
    # Eliminar caracteres de control (ASCII 0-31 y 127)
    value = ''.join(char for char in value if ord(char) >= 32 and ord(char) != 127)
    
    # Limitar longitud si se especifica
    if max_length:
        value = value[:max_length]
    
    return value


def validate_uuid(uuid_string: str) -> str:
    """
    Valida que un string sea un UUID válido.
    
    Args:
        uuid_string: String a validar como UUID
        
    Returns:
        String UUID validado
        
    Raises:
        ValueError: Si el UUID no es válido
    """
    try:
        # Intentar crear un UUID4 desde el string
        validated_uuid = UUID4(uuid_string)
        return str(validated_uuid)
    except (ValueError, TypeError) as e:
        raise ValueError(f"UUID inválido: {uuid_string}")


def validate_date_range(start_date: date, end_date: date) -> None:
    """
    Valida que end_date sea posterior o igual a start_date.
    
    Args:
        start_date: Fecha de inicio
        end_date: Fecha de fin
        
    Raises:
        ValueError: Si end_date es anterior a start_date
    """
    if end_date < start_date:
        raise ValueError(f"La fecha de fin ({end_date}) debe ser posterior o igual a la fecha de inicio ({start_date})")


def validate_score(score: int, min_value: int = 0, max_value: int = 100) -> int:
    """
    Valida que un score esté dentro del rango permitido.
    
    Args:
        score: Score a validar
        min_value: Valor mínimo permitido (default: 0)
        max_value: Valor máximo permitido (default: 100)
        
    Returns:
        Score validado (clamped al rango)
        
    Raises:
        ValueError: Si el score está fuera del rango
    """
    if score < min_value:
        raise ValueError(f"El score ({score}) no puede ser menor que {min_value}")
    if score > max_value:
        raise ValueError(f"El score ({score}) no puede ser mayor que {max_value}")
    return max(min_value, min(max_value, score))


def validate_date_not_future(date_value: date) -> None:
    """
    Valida que una fecha no sea futura.
    
    Args:
        date_value: Fecha a validar
        
    Raises:
        ValueError: Si la fecha es futura
    """
    today = date.today()
    if date_value > today:
        raise ValueError(f"La fecha ({date_value}) no puede ser futura")


def validate_datetime_not_future(datetime_value: datetime) -> None:
    """
    Valida que un datetime no sea futuro.
    
    Args:
        datetime_value: Datetime a validar
        
    Raises:
        ValueError: Si el datetime es futuro
    """
    now = datetime.utcnow()
    if datetime_value > now:
        raise ValueError(f"El datetime ({datetime_value}) no puede ser futuro")

