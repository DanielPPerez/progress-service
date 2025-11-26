# Progress Service

Microservicio para gestionar el progreso, métricas y logros de los usuarios en Scriptoria AI.

## Descripción

Este servicio es responsable de:
- Rastrear el progreso general de los usuarios (días activos, total de prácticas, logros)
- Gestionar el progreso por letra (completado al 100% cuando se tienen 3 prácticas con score >= 90)
- Otorgar y gestionar logros (achievements)
- Proporcionar métricas semanales de progreso

## Arquitectura

El servicio sigue una arquitectura hexagonal (puertos y adaptadores):
- **Domain**: Entidades de negocio (UserProgress, LetterProgress, Achievement)
- **Ports**: Interfaces para repositorios
- **Use Cases**: Lógica de negocio
- **Adapters**: Implementaciones concretas (MySQL, API REST)

## Estructura del Proyecto

```
progress-service/
├── src/
│   ├── domain/
│   │   ├── entities/          # Entidades de dominio
│   │   └── value_objects/      # Value objects y enums
│   ├── ports/
│   │   └── repositories/      # Interfaces de repositorios
│   ├── use_cases/             # Casos de uso
│   ├── adapters/
│   │   └── repositories/      # Implementación MySQL
│   └── api/
│       └── routes/            # Endpoints REST
├── requirements.txt
├── Dockerfile
└── README.md
```

## Configuración

### Variables de Entorno

Crea un archivo `.env` con las siguientes variables:

```env
# Database
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=tu_password
DB_NAME=scriptoria_progress
DB_PORT=3306

# JWT (opcional, para validación de tokens)
SECRET_KEY=tu_secret_key
ALGORITHM=HS256
```

### Base de Datos

El servicio crea automáticamente las siguientes tablas:
- `user_progress`: Progreso general del usuario
- `letter_progress`: Progreso por letra
- `achievements`: Logros desbloqueados
- `user_activity_days`: Días únicos de actividad

## Endpoints

### GET `/api/v1/metrics/{user_id}`
Obtiene las métricas generales de un usuario (días activos, total prácticas, logros).

### GET `/api/v1/metrics/{user_id}/letters`
Obtiene el progreso de todas las letras de un usuario.

### GET `/api/v1/metrics/{user_id}/achievements`
Obtiene todos los logros desbloqueados por un usuario.

### GET `/api/v1/metrics/{user_id}/weekly-progress`
Obtiene el progreso semanal de un usuario.

### POST `/api/v1/metrics/practice-completed`
Webhook para actualizar métricas cuando se completa una práctica. Debe ser llamado por `trace-service`.

**Body:**
```json
{
  "user_id": "uuid",
  "practice_id": "uuid",
  "letter": "a",
  "score": 95,
  "completed_at": "2024-01-15T10:30:00Z"
}
```

## Criterio de Completado de Letra

Una letra se considera completada al **100%** cuando:
- El usuario tiene al menos **3 prácticas** de esa letra con `puntuacion_general >= 90`

## Tipos de Logros

1. **PRIMERA_SEMANA**: 7 días activos
2. **LETRA_COMPLETADA**: Completar una letra al 100%
3. **CIEN_PRACTICAS**: 100 prácticas totales
4. **PUNTUACION_90_PLUS**: 10 prácticas con score >= 90
5. **TRESCIENTOS_SESENTA_DIAS**: 365 días activos

## Ejecución

### Desarrollo Local

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus credenciales

# Ejecutar el servicio
uvicorn src.api.main:app --reload --port 8000
```

### Docker

```bash
# Construir la imagen
docker build -t progress-service .

# Ejecutar el contenedor
docker run -p 8000:8000 --env-file .env progress-service
```

## Integración con Trace Service

Para que el servicio funcione correctamente, `trace-service` debe llamar al endpoint `/api/v1/metrics/practice-completed` cuando una práctica se completa.

Ejemplo de integración en `trace-service`:

```python
# Después de completar un análisis
import httpx

async def notify_progress_service(user_id, letter, score):
    async with httpx.AsyncClient() as client:
        await client.post(
            "http://progress-service:8000/api/v1/metrics/practice-completed",
            json={
                "user_id": str(user_id),
                "practice_id": str(practice_id),
                "letter": letter,
                "score": score,
                "completed_at": datetime.utcnow().isoformat()
            }
        )
```

## Health Check

```bash
curl http://localhost:8000/health
```

Respuesta:
```json
{
  "status": "ok",
  "service": "ProgressService"
}
```

