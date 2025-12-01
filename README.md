# Freshdesk Ticket Classification Project

Sistema de clasificación automática de etiquetas para tickets de soporte usando Machine Learning.

## 📁 Estructura del Proyecto

```
freshdesk-ticket-classification/
├── data/                       # Datos del proyecto
│   ├── raw/                    # Datos originales de Freshdesk
│   ├── processed/              # Datos procesados para ML
│   └── contacts/               # Información de contactos
├── src/                        # Código fuente
│   ├── data/                   # Scripts de obtención y limpieza
│   ├── models/                 # Scripts de entrenamiento
│   ├── prediction/             # Scripts de predicción
│   └── utils/                  # Utilidades comunes
├── models/                     # Modelos entrenados
│   ├── trained/                # Modelos finales
│   └── checkpoints/            # Checkpoints de entrenamiento
├── tests/                      # Tests y validación
├── config/                     # Configuraciones
├── old/                        # Archivos legacy
├── requirements.txt            # Dependencias Python
├── .env.example               # Ejemplo de variables de entorno
└── README.md                  # Este archivo
```

## 🚀 Instalación

1. **Clonar el repositorio**
```bash
git clone <repo-url>
cd freshdesk-ticket-classification
```

2. **Crear entorno virtual**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**
```bash
cp .env.example .env
# Editar .env con tus credenciales de Freshdesk
```

## ⚙️ Configuración

### Variables de entorno (.env)
```env
# API Freshdesk
FRESHDESK_DOMAIN=tu-dominio.freshdesk.com
FRESHDESK_API_KEY=tu_api_key

# Rutas de datos
RAW_DATA_PATH=data/raw/
PROCESSED_DATA_PATH=data/processed/
CONTACTS_PATH=data/contacts/contactos.csv
TICKETS_CLEAN_PATH=data/processed/tickets_limpios.xlsx

# Rutas de modelos
MODELS_PATH=models/trained/
CHECKPOINTS_PATH=models/checkpoints/
MODEL_OUTPUT_PATH=models/trained/ticket_classifier/
```

## 🔄 Flujo de Trabajo

### Pipeline completo automatizado
```bash
python main.py
```

### Ejecutar procesos individualmente

#### 1. Obtener y procesar datos
```bash
python src/data/data_processing.py
```

#### 2. Entrenar modelo
```bash
python src/models/train_model.py
```

#### 3. Evaluar modelo
```bash
python tests/test_model.py
```

#### 4. Realizar predicciones
```bash
python src/prediction/predict.py
```

### Personalizar pipeline
Edita `main.py` para activar/desactivar procesos:
```python
PROCESOS = {
    'OBTENER_DATOS': True,       # Descargar datos
    'ENTRENAR_MODELO': True,     # Entrenar modelo
    'EVALUAR_MODELO': True,      # Evaluar precisión
    'DEMO_PREDICCION': True      # Demo de predicción
}
```

## 📊 Uso del Modelo

### Predicción simple
```python
from setfit import SetFitModel
import json

# Cargar modelo
model = SetFitModel.from_pretrained('models/trained/ticket_classifier/')

# Cargar etiquetas
with open('models/trained/ticket_classifier/labels.json') as f:
    id2label = {int(k): v for k, v in json.load(f).items()}

# Predecir
texto = "No puedo acceder a mi cuenta"
pred_id = model.predict([texto])[0]
etiqueta = id2label[int(pred_id)]
print(f"Etiqueta predicha: {etiqueta}")
```

## 🧪 Testing

Ejecutar evaluación completa del modelo:
```bash
python tests/test_model.py
```

Ejecutar tests unitarios:
```bash
python -m pytest tests/ -v
```

## 📋 Características

- **Clasificación automática** de tickets por etiquetas
- **Procesamiento inteligente** de texto en español
- **Evaluación completa** con métricas detalladas
- **Configuración flexible** via variables de entorno
- **Estructura modular** y escalable

## 🔧 Tecnologías

- **SetFit** - Framework de clasificación few-shot
- **Sentence Transformers** - Modelos de embeddings
- **Pandas** - Manipulación de datos
- **Scikit-learn** - Métricas y validación
- **Freshdesk API** - Obtención de datos

## 📖 Documentación

Cada directorio contiene un README.md específico:
- [data/README.md](data/README.md) - Gestión de datos
- [src/data/README.md](src/data/README.md) - Procesamiento de datos
- [src/models/README.md](src/models/README.md) - Entrenamiento
- [src/prediction/README.md](src/prediction/README.md) - Predicción
- [tests/README.md](tests/README.md) - Testing y validación

## 🚨 Notas Importantes

- Los archivos en `old/` están deprecated
- Los modelos pueden ser grandes (>100MB)
- Se recomienda Git LFS para modelos en producción
- Las credenciales nunca deben commitearse