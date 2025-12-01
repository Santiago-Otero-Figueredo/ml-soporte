# Tests Directory

Scripts de testing y validación para el proyecto de clasificación.

## Archivos

- `test_model.py` - Tests de precisión y evaluación del modelo

## Uso

### Ejecutar evaluación completa:
```bash
python tests/test_model.py
```

### Tests unitarios básicos:
```bash
python -m pytest tests/ -v
```

## Funcionalidades

### test_model.py:
1. **Evaluación en conjunto de prueba** separado del entrenamiento
2. **Métricas detalladas** (accuracy, precision, recall, F1)
3. **Análisis de errores** con ejemplos específicos
4. **Matriz de confusión** simplificada

## Métricas reportadas:

- **Accuracy global** - Porcentaje de aciertos
- **Precision por clase** - Calidad de predicciones positivas  
- **Recall por clase** - Cobertura de casos positivos
- **F1-Score** - Media armónica precision/recall

## Ejemplo de salida:
```
🏆 TASA DE ÉXITO GLOBAL: 85.34%

Desglose por Categoría:
              precision    recall  f1-score   support
Academic Success    0.89      0.92      0.90        25
Technical Issue     0.82      0.78      0.80        18
...
```

## Variables de entorno:
```
MODEL_OUTPUT_PATH=models/trained/ticket_classifier/
TRAINING_DATA_PATH=data/processed/tickets_limpios.xlsx
```