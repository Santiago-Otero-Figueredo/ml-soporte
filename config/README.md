# Configuration Directory

Archivos de configuración del proyecto.

## Propósito

Centralizar configuraciones específicas del proyecto como:
- Parámetros de modelos
- Configuraciones de API
- Settings de preprocessing
- Configuraciones de deployment

## Uso

### Configuración de entrenamiento:
```json
{
  "model_config": {
    "batch_size": 4,
    "num_epochs": 1,
    "learning_rate": 2e-5
  },
  "data_config": {
    "test_size": 0.2,
    "stratify": true
  }
}
```

### Configuración de API:
```json
{
  "freshdesk": {
    "timeout": 10,
    "rate_limit": 60,
    "retry_attempts": 3
  }
}
```

## Variables principales

Las configuraciones principales se manejan via `.env`:
```bash
FRESHDESK_DOMAIN=your-domain.freshdesk.com
FRESHDESK_API_KEY=your_api_key
MODEL_OUTPUT_PATH=models/trained/ticket_classifier/
```

## Archivos típicos:
- `model_params.json` - Hiperparámetros del modelo
- `api_settings.json` - Configuración de APIs
- `preprocessing.json` - Reglas de limpieza de datos