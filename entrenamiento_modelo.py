import os
import pandas as pd
import json # <--- NUEVO
from dotenv import load_dotenv
from setfit import SetFitModel, Trainer, TrainingArguments
from datasets import Dataset
from sklearn.model_selection import train_test_split

load_dotenv()

# --- 1. CARGA Y LIMPIEZA (Igual que antes) ---
def limpiar_etiquetas(etiqueta_raw):
    if not isinstance(etiqueta_raw, str): return None
    partes = [p.strip() for p in etiqueta_raw.split(',')]
    validas = [t for t in partes if t not in ['Univalle', 'Unal', 'Sin etiquetas', 'Rollbar']]
    return validas[0] if validas else None

input_tickets = os.getenv('INPUT_TICKETS_PATH', 'tickets_freshdesk.xlsx')
print(f"📂 Cargando datos...")
df = pd.read_excel(input_tickets)
df['text'] = df['Asunto'].fillna('') + " " + df['Consulta del usuario'].fillna('')
df['label_texto'] = df['Etiquetas'].apply(limpiar_etiquetas)
df_clean = df.dropna(subset=['label_texto'])

# --- 2. MAPEO (Esto es lo que necesitamos guardar) ---
# Creamos el diccionario ID -> NOMBRE
etiquetas_unicas = df_clean['label_texto'].unique()
label2id = {label: i for i, label in enumerate(etiquetas_unicas)}
id2label = {i: label for label, i in label2id.items()} # ESTE ES EL DICCIONARIO CLAVE

df_clean['label'] = df_clean['label_texto'].map(label2id)

# --- 3. ENTRENAMIENTO RÁPIDO ---
# Split estratificado
train_df, test_df = train_test_split(df_clean, test_size=0.2, stratify=df_clean['label'])
train_dataset = Dataset.from_pandas(train_df[['text', 'label']])
test_dataset = Dataset.from_pandas(test_df[['text', 'label']])

print("🚀 Entrenando...")
model = SetFitModel.from_pretrained("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

args = TrainingArguments(
    output_dir="./checkpoints",
    batch_size=4,        # Bajo consumo RAM
    num_epochs=1,
    num_iterations=5,    # Pocas iteraciones para que sea rápido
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

# --- 4. GUARDADO INTELIGENTE (LA SOLUCIÓN) ---
model_path = os.getenv('MODEL_OUTPUT_PATH', 'ml_modelo/mi_modelo_tickets')
model.save_pretrained(model_path)

# ¡AQUÍ ESTÁ EL TRUCO! Guardamos el diccionario como un archivo JSON dentro de la carpeta del modelo
ruta_labels = os.path.join(model_path, "labels.json")
with open(ruta_labels, "w") as f:
    json.dump(id2label, f)

print(f"💾 Modelo Y ETIQUETAS guardados en '{model_path}'")
print("✅ Ahora el modelo es 100% autosuficiente.")