# src/api/security.py
import uuid
from fastapi import Depends, HTTPException, status, Header
from typing import Optional

def get_current_user_id_from_context(
    x_user_context: Optional[str] = Header(None, alias="X-User-Context")
) -> uuid.UUID:
    """
    Obtiene el user_id del header X-User-Context adjuntado por el API Gateway.
    
    El API Gateway valida el JWT y adjunta este header, por lo que confiamos
    en él sin necesidad de decodificar el JWT nuevamente (mTLS trust).
    
    Args:
        x_user_context: Header X-User-Context con el user_id (UUID como string)
        
    Returns:
        UUID del usuario
        
    Raises:
        HTTPException: Si el header no está presente o es inválido
    """
    if not x_user_context:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header X-User-Context no presente. El request debe pasar por el API Gateway.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        user_id = uuid.UUID(x_user_context)
        return user_id
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El valor del header X-User-Context no es un UUID válido."
        )

