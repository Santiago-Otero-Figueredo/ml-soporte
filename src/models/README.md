# Model Training Scripts

Scripts para entrenar modelos de clasificación de tickets usando SetFit.

## Archivos

- `train_model.py` - Script principal de entrenamiento de modelos

## Uso

### Entrenar modelo desde cero:
```bash
python src/models/train_model.py
```

### Personalizar entrenamiento:
Editar parámetros en `train_model.py`:
```python
args = TrainingArguments(
    batch_size=4,        # Ajustar según RAM disponible
    num_epochs=1,        # Más épocas = mejor precisión
    num_iterations=5     # Más iteraciones = entrenamiento más profundo
)
```

## Funcionalidades

1. **Entrenamiento con SetFit** (sentence-transformers)
2. **Split estratificado** para balanceado de clases
3. **Guardado automático** de modelo + diccionario de etiquetas
4. **Evaluación** durante entrenamiento

## Salida

El modelo entrenado se guarda en:
- `models/trained/ticket_classifier/` (por defecto)
- Incluye `labels.json` con mapeo ID→Nombre de etiqueta

## Variables de entorno:
```
TRAINING_DATA_PATH=data/processed/tickets_limpios.xlsx
MODEL_OUTPUT_PATH=models/trained/ticket_classifier/
```