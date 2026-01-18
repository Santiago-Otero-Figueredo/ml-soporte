import os
import sys
import json
import warnings
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from setfit import SetFitModel, Trainer, TrainingArguments
from datasets import Dataset
from sklearn.model_selection import train_test_split

# Auto-configurar path para imports relativos
sys.path.append(str(Path(__file__).parent.parent.parent))

# Cargar variables de entorno y configuración
load_dotenv()
from settings import TRAINING_DATA_PATH, MODEL_OUTPUT_PATH, CHECKPOINTS_PATH

# Silenciar advertencias de PyTorch para limpiar la consola
warnings.filterwarnings("ignore", category=DeprecationWarning)


# 2. FUNCIONES DE LIMPIEZA
# ------------------------------------------------------------------

def limpiar_etiquetas(etiqueta_raw):
    """Limpia etiquetas compuestas y elimina las de origen."""
    if not isinstance(etiqueta_raw, str):
        return None

    partes = [p.strip() for p in etiqueta_raw.split(',')]

    # Filtramos las etiquetas de origen/sistema
    validas = [t for t in partes if t not in ['Univalle', 'Unal', 'Sin etiquetas', 'Rollbar']]

    return validas[0] if validas else None


# 3. CARGA Y PREPROCESAMIENTO
# ------------------------------------------------------------------

print(f"📂 Cargando datos desde: {TRAINING_DATA_PATH}")
df = pd.read_excel(TRAINING_DATA_PATH)

# Crear texto combinado y limpiar etiquetas
df['text'] = df['Asunto'].fillna('') + " " + df['Consulta del usuario'].fillna('')
df['label_texto'] = df['Etiquetas'].apply(limpiar_etiquetas)
df_clean = df.dropna(subset=['label_texto'])

# Crear Mapeo ID <-> Etiqueta (Basado en todos los datos limpios)
etiquetas_unicas = df_clean['label_texto'].unique()
label2id = {label: i for i, label in enumerate(etiquetas_unicas)}
id2label = {i: label for label, i in label2id.items()}

print(f"✅ Total registros válidos: {len(df_clean)}")


# 4. SPLIT ESTRATIFICADO (PASO CRÍTICO 1)
# ------------------------------------------------------------------

# Separamos el 20% para el examen FINAL. Estos datos NO se tocan ni se duplican.
# Usamos random_state=42 para que coincida EXACTAMENTE con el script de test.
print("✂️  Separando datos de prueba (20%)...")

train_df_raw, test_df = train_test_split(
    df_clean,
    test_size=0.2,
    stratify=df_clean['label_texto'],  # Estratificar por texto para asegurar clases en ambos lados
    random_state=42
)


# 5. BALANCEO DE CLASES / OVERSAMPLING (PASO CRÍTICO 2)
# ------------------------------------------------------------------

# Solo duplicamos datos en el set de ENTRENAMIENTO (train_df_raw)
print("⚖️  Aplicando Oversampling (Balanceo) al set de entrenamiento...")

df_thesis = train_df_raw[train_df_raw['label_texto'] == 'Thesis']
df_semilleros = train_df_raw[train_df_raw['label_texto'] == 'semilleros']
df_success = train_df_raw[train_df_raw['label_texto'] == 'Academic Success']
df_curiculo = train_df_raw[train_df_raw['label_texto'] == 'Curiculo']

train_df_balanced = pd.concat([
    df_thesis,                               # x1 (~700 registros)
    pd.concat([df_semilleros] * 3),          # x3 (~510 registros) <-- CAMBIO AQUÍ (Antes x2)
    pd.concat([df_success] * 4),             # x4 (~480 registros)
    pd.concat([df_curiculo] * 25)            # x25 (~150 registros)
], ignore_index=True)

# Mezclamos
train_df_balanced = train_df_balanced.sample(frac=1, random_state=42).reset_index(drop=True)

print(f"   Entrenamiento original: {len(train_df_raw)} filas")
print(f"   Entrenamiento balanceado: {len(train_df_balanced)} filas")


# 6. PREPARACIÓN FINAL DE DATASETS
# ------------------------------------------------------------------

# Aplicamos los IDs numéricos
train_df_balanced['label'] = train_df_balanced['label_texto'].map(label2id)
test_df['label'] = test_df['label_texto'].map(label2id)

# Convertimos a formato Hugging Face
train_dataset = Dataset.from_pandas(train_df_balanced[['text', 'label']])
test_dataset = Dataset.from_pandas(test_df[['text', 'label']])


# 7. ENTRENAMIENTO
# ------------------------------------------------------------------

print("🚀 Iniciando entrenamiento optimizado (RTX 3060 Ti)...")
model = SetFitModel.from_pretrained("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

args = TrainingArguments(
    output_dir=CHECKPOINTS_PATH,

    # Configuración para 8GB VRAM + 32GB RAM
    batch_size=16,          # Buen equilibrio velocidad/memoria
    num_iterations=20,      # Alta calidad de pares (Generará ~25k pares)
    num_epochs=1,           # 1 época es suficiente tras el oversampling

    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=train_dataset,
    eval_dataset=test_dataset,
    metric="accuracy",
    column_mapping={"text": "text", "label": "label"}
)

trainer.train()


# 8. GUARDADO
# ------------------------------------------------------------------

print(f"💾 Guardando modelo final en: {MODEL_OUTPUT_PATH}")
model.save_pretrained(MODEL_OUTPUT_PATH)

# Guardar el diccionario de etiquetas (Vital para predecir después)
ruta_labels = os.path.join(MODEL_OUTPUT_PATH, "labels.json")
with open(ruta_labels, "w") as f:
    json.dump(id2label, f)

print("✅ ¡Proceso finalizado exitosamente!")