# Guía de Integración con Trace Service

Este documento explica cómo integrar `progress-service` con `trace-service` para actualizar métricas automáticamente cuando se completa una práctica.

## Opción 1: Llamada HTTP Síncrona (Recomendada para empezar)

### Modificar `trace-service/src/use_cases/update_practice_analysis.py`

Después de completar el análisis, notificar a progress-service:

```python
# Al final del método execute(), después de actualizar la práctica
import httpx
from datetime import datetime

# ... código existente ...

# Después de self.practice_repository.update(practice_entity)
try:
    # Notificar a progress-service
    async with httpx.AsyncClient() as client:
        await client.post(
            "http://progress-service:8000/api/v1/metrics/practice-completed",
            json={
                "user_id": str(updated_practice.user_id),
                "practice_id": str(updated_practice.practice_id),
                "letter": updated_practice.letra_plantilla.value,
                "score": updated_practice.analisis.puntuacion_general,
                "completed_at": updated_practice.fecha_carga.isoformat()
            },
            timeout=5.0
        )
except Exception as e:
    # Log el error pero no fallar la operación principal
    print(f"Error al notificar progress-service: {e}")
```

### Agregar dependencia en `trace-service/requirements.txt`

```
httpx
```

## Opción 2: Eventos Asíncronos (Para producción escalable)

### Configurar RabbitMQ/Kafka

1. **Publicar evento desde trace-service:**

```python
# En update_practice_analysis.py
from pika import BlockingConnection, ConnectionParameters
import json

def publish_practice_completed_event(user_id, practice_id, letter, score):
    connection = BlockingConnection(ConnectionParameters('localhost'))
    channel = connection.channel()
    
    channel.queue_declare(queue='practice_completed')
    
    event = {
        "event_type": "practice_completed",
        "user_id": str(user_id),
        "practice_id": str(practice_id),
        "letter": letter,
        "score": score,
        "completed_at": datetime.utcnow().isoformat()
    }
    
    channel.basic_publish(
        exchange='',
        routing_key='practice_completed',
        body=json.dumps(event)
    )
    
    connection.close()
```

2. **Consumir evento en progress-service:**

Crear `src/adapters/messaging/practice_event_consumer.py`:

```python
import pika
import json
from src.use_cases.update_progress_from_practice import UpdateProgressFromPracticeUseCase
from src.use_cases.dtos import PracticeCompletedEventDTO
from src.adapters.repositories.database import SessionLocal

def consume_practice_events():
    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()
    
    channel.queue_declare(queue='practice_completed')
    
    def callback(ch, method, properties, body):
        event_data = json.loads(body)
        
        # Crear DTO
        event = PracticeCompletedEventDTO(**event_data)
        
        # Procesar
        db = SessionLocal()
        try:
            from src.adapters.repositories.mysql_progress_repository import MySQLProgressRepository
            repo = MySQLProgressRepository(db)
            use_case = UpdateProgressFromPracticeUseCase(repo)
            use_case.execute(event)
        finally:
            db.close()
        
        ch.basic_ack(delivery_tag=method.delivery_tag)
    
    channel.basic_consume(
        queue='practice_completed',
        on_message_callback=callback
    )
    
    channel.start_consuming()
```

## Variables de Entorno

Agregar en `trace-service/.env`:

```env
PROGRESS_SERVICE_URL=http://progress-service:8000
```

O para eventos:

```env
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest
```

## Testing

### Probar la integración manualmente

```bash
# Desde trace-service, después de completar una práctica
curl -X POST http://localhost:8000/api/v1/metrics/practice-completed \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "uuid-del-usuario",
    "practice_id": "uuid-de-la-practica",
    "letter": "a",
    "score": 95,
    "completed_at": "2024-01-15T10:30:00Z"
  }'
```

### Verificar métricas actualizadas

```bash
curl http://localhost:8000/api/v1/metrics/{user_id}
```

## Consideraciones

1. **Manejo de errores**: Si progress-service está caído, trace-service no debe fallar. Usar try-except.
2. **Timeout**: Configurar timeout corto (5 segundos) para no bloquear la respuesta.
3. **Idempotencia**: El endpoint debe ser idempotente (llamarlo múltiples veces con el mismo evento no debe duplicar datos).
4. **Retry**: Para producción, considerar reintentos con backoff exponencial.

