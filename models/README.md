# Models Directory

Almacenamiento de modelos entrenados y checkpoints del proyecto.

## Estructura

- `trained/` - Modelos finales listos para producción
- `checkpoints/` - Checkpoints intermedios durante entrenamiento

## Modelos disponibles

### ticket_classifier/
Modelo principal para clasificación de etiquetas de tickets.

**Archivos incluidos:**
- `model.safetensors` - Pesos del modelo
- `config.json` - Configuración del modelo
- `labels.json` - Mapeo ID→Nombre de etiquetas
- `tokenizer.json` - Configuración del tokenizador

## Uso

### Cargar modelo en producción:
```python
from setfit import SetFitModel
model = SetFitModel.from_pretrained('models/trained/ticket_classifier/')
```

### Verificar modelos disponibles:
```bash
ls -la models/trained/
```

## Versionado

Para versionar modelos:
```bash
cp -r models/trained/ticket_classifier models/trained/ticket_classifier_v1.0
```

## Notas importantes

- Los archivos `.safetensors` pueden ser grandes (>100MB)
- Se recomienda usar Git LFS para modelos en producción
- Los checkpoints son temporales y pueden eliminarse después del entrenamiento exitoso