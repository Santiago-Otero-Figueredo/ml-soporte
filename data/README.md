# Data Directory

Esta carpeta contiene todos los datos del proyecto de clasificación de tickets de Freshdesk.

## Estructura

- `raw/` - Datos originales sin procesar de la API de Freshdesk
- `processed/` - Datos limpios listos para entrenamiento
- `contacts/` - Información de contactos/usuarios

## Uso

### Obtener datos raw:
```bash
python src/data/data_processing.py
```

### Verificar datos procesados:
```bash
ls -la data/processed/tickets_limpios.xlsx
```

## Ejemplo de flujo:
1. Los datos raw se descargan automáticamente desde Freshdesk API
2. Se procesan y limpian las etiquetas
3. Se guardan en `processed/` listos para entrenamiento

## Archivos típicos:
- `tickets_freshdesk.xlsx` - Dataset original completo
- `tickets_limpios.xlsx` - Dataset procesado para ML
- `contactos.csv` - Mapping de IDs a emails de usuarios