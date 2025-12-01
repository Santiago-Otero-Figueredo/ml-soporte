# Data Processing Scripts

Scripts para obtención, limpieza y procesamiento de datos desde Freshdesk API.

## Archivos

- `data_processing.py` - Script principal para obtener y limpiar datos de tickets

## Uso

### Procesar datos completos:
```bash
python src/data/data_processing.py
```

### Procesar datos con filtro de fechas:
```bash
# Modificar el main() en data_processing.py con fechas específicas
python src/data/data_processing.py
```

## Funcionalidades

1. **Descarga automática de tickets** desde Freshdesk API
2. **Filtrado inteligente** de etiquetas (excluye Univalle, Unal, etc.)
3. **Limpieza de datos** para preparar dataset de entrenamiento
4. **Cache de contactos** para evitar re-descargas

## Variables de entorno requeridas:
```
FRESHDESK_DOMAIN=your-domain.freshdesk.com
FRESHDESK_API_KEY=your_api_key
TICKETS_CLEAN_PATH=data/processed/tickets_limpios.xlsx
```