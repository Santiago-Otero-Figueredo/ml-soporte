# Prediction Scripts

Scripts para realizar predicciones usando modelos entrenados.

## Archivos

- `predict.py` - Script de predicción/inferencia

## Uso

### Predicción simple:
```bash
python src/prediction/predict.py
```

### Predicción personalizada:
Editar el texto en `predict.py`:
```python
texto_a_probar = "No puedo cargar mi documento de identidad"
```

### Predicción por lotes:
```python
textos = ["Problema con login", "Error en carga de archivo", "Consulta sobre notas"]
predicciones = model.predict(textos)
```

## Funcionalidades

1. **Carga automática** de modelo y etiquetas
2. **Predicción de texto libre** 
3. **Mapeo automático** de IDs a nombres de etiquetas
4. **Validación** de modelo cargado correctamente

## Ejemplo de uso en código:
```python
from setfit import SetFitModel
import json

# Cargar modelo
model = SetFitModel.from_pretrained('models/trained/ticket_classifier/')

# Cargar etiquetas
with open('models/trained/ticket_classifier/labels.json') as f:
    id2label = {int(k): v for k, v in json.load(f).items()}

# Predecir
pred_id = model.predict(["Mi texto"])[0]
etiqueta = id2label[int(pred_id)]
```

## Variables de entorno:
```
MODEL_OUTPUT_PATH=models/trained/ticket_classifier/
```