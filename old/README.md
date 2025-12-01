# Old/Legacy Files

Archivos antiguos y deprecated del proyecto.

## Contenido

- `freshdesk_api.py` - Cliente legacy de Freshdesk API (reemplazado por src/data/)

## ⚠️ Importante

Los archivos en esta carpeta están **deprecated** y no deben usarse en nuevas implementaciones.

Se mantienen por:
1. **Referencias históricas**
2. **Recuperación de funcionalidad** si es necesario
3. **Documentación** de evolución del proyecto

## Migración

### freshdesk_api.py → src/data/
- Funcionalidad movida a `src/data/data_processing.py`
- API mejorada y modularizada
- Mejor manejo de errores y configuración

## No usar en producción

Los archivos aquí pueden:
- Tener dependencias desactualizadas
- Carecer de validaciones de seguridad
- No seguir las nuevas convenciones del proyecto
- Estar obsoletos funcionalmente