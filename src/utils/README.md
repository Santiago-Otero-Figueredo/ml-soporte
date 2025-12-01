# Utilities Directory

Funciones y utilidades comunes reutilizables en todo el proyecto.

## Propósito

Centralizar código común que se usa en múltiples módulos:
- Funciones de validación
- Helpers de procesamiento
- Utilidades de logging
- Funciones de I/O comunes

## Ejemplo de uso

### Validación de datos:
```python
from src.utils.validation import validate_ticket_data

if validate_ticket_data(ticket):
    process_ticket(ticket)
```

### Logging configurado:
```python
from src.utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Procesando tickets...")
```

### Helpers de archivos:
```python
from src.utils.file_helpers import ensure_dir_exists

ensure_dir_exists("data/processed/")
```

## Archivos típicos:
- `validation.py` - Funciones de validación de datos
- `logger.py` - Configuración de logging
- `file_helpers.py` - Utilidades de manejo de archivos
- `constants.py` - Constantes del proyecto

## Principios:
- **DRY** (Don't Repeat Yourself)
- **Funciones puras** cuando sea posible
- **Documentación clara** de cada función
- **Tests unitarios** para funciones críticas