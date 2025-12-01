import os
import sys
import pandas as pd
import json
import warnings
from dotenv import load_dotenv
from setfit import SetFitModel, Trainer, TrainingArguments
from datasets import Dataset
from sklearn.model_selection import train_test_split

# Silenciar advertencias de PyTorch
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Auto-configurar path
from pathlib import Path; sys.path.append(str(Path(__file__).parent.parent.parent))

load_dotenv()
from settings import TRAINING_DATA_PATH, MODEL_OUTPUT_PATH, CHECKPOINTS_PATH

# --- 1. CARGA Y LIMPIEZA ---
def limpiar_etiquetas(etiqueta_raw):
    if not isinstance(etiqueta_raw, str): return None
    partes = [p.strip() for p in etiqueta_raw.split(',')]
    validas = [t for t in partes if t not in ['Univalle', 'Unal', 'Sin etiquetas', 'Rollbar']]
    return validas[0] if validas else None

print(f"📂 Cargando datos para entrenamiento...")
df = pd.read_excel(TRAINING_DATA_PATH)

df['text'] = df['Asunto'].fillna('') + " " + df['Consulta del usuario'].fillna('')
df['label_texto'] = df['Etiquetas'].apply(limpiar_etiquetas)
df_clean = df.dropna(subset=['label_texto'])

# --- 2. MAPEO ---
etiquetas_unicas = df_clean['label_texto'].unique()
label2id = {label: i for i, label in enumerate(etiquetas_unicas)}
id2label = {i: label for label, i in label2id.items()}

# CORRECCIÓN WARNING PANDAS: Usamos .loc para evitar el SettingWithCopyWarning
df_clean.loc[:, 'label'] = df_clean['label_texto'].map(label2id)

print(f"✅ Registros válidos: {len(df_clean)}")

# --- 3. SPLIT ESTRATIFICADO Y SINCRONIZADO ---
# Mantenemos random_state=42 para consistencia con el test
train_df, test_df = train_test_split(
    df_clean, 
    test_size=0.2, 
    stratify=df_clean['label'], 
    random_state=42
)

train_dataset = Dataset.from_pandas(train_df[['text', 'label']])
test_dataset = Dataset.from_pandas(test_df[['text', 'label']])

print("🚀 Iniciando entrenamiento...")
model = SetFitModel.from_pretrained("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

args = TrainingArguments(
    output_dir=CHECKPOINTS_PATH,
    batch_size=16,         
    num_iterations=20,     
    num_epochs=1,
    # fp16=True,           <-- ELIMINADO: No es compatible con SetFitArgs actuales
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

# --- 4. GUARDADO ---
print("💾 Guardando modelo...")
model.save_pretrained(MODEL_OUTPUT_PATH)

ruta_labels = os.path.join(MODEL_OUTPUT_PATH, "labels.json")
with open(ruta_labels, "w") as f:
    json.dump(id2label, f)

print(f"✅ Modelo y etiquetas guardados en '{MODEL_OUTPUT_PATH}'")