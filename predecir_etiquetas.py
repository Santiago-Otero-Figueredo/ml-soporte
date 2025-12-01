import os
import pandas as pd
from dotenv import load_dotenv
from setfit import SetFitModel, Trainer, TrainingArguments
from datasets import Dataset
from sklearn.model_selection import train_test_split

# Cargar variables de entorno
load_dotenv()

# --- 1. CARGA Y LIMPIEZA ---
def limpiar_etiquetas(etiqueta_raw):
    if not isinstance(etiqueta_raw, str):
        return None
    partes = [p.strip() for p in etiqueta_raw.split(',')]
    # Filtro estándar (ajusta si tus etiquetas raw tienen variaciones)
    etiquetas_validas = [tag for tag in partes if tag not in ['Univalle', 'Unal', 'Sin etiquetas', 'Rollbar']]
    if not etiquetas_validas:
        return None
    return etiquetas_validas[0]

input_tickets = os.getenv('INPUT_TICKETS_PATH', 'tickets_freshdesk.xlsx')
print(f"📂 Cargando archivo: {input_tickets}")
df = pd.read_excel(input_tickets)

df['text'] = df['Asunto'].fillna('') + " " + df['Consulta del usuario'].fillna('')
df['label_raw'] = df['Etiquetas']
df['label'] = df['label_raw'].apply(limpiar_etiquetas)
df_clean = df.dropna(subset=['label'])

print("--- Distribución Real ---")
print(df_clean['label'].value_counts())

# --- 2. PREPARACIÓN CON ESTRATIFICACIÓN (EL CAMBIO CLAVE) ---
# Convertimos etiquetas a números
label2id = {label: i for i, label in enumerate(df_clean['label'].unique())}
id2label = {i: label for label, i in label2id.items()}
df_clean['label_id'] = df_clean['label'].map(label2id)

# CAMBIO: Usamos sklearn para dividir asegurando que 'Curiculo' esté en ambos lados
# stratify=df_clean['label_id'] obliga a mantener la proporción de las clases
train_df, test_df = train_test_split(
    df_clean,
    test_size=0.2,
    random_state=42,
    stratify=df_clean['label_id'] # <--- ¡ESTO SALVA A LA CLASE 'CURICULO'!
)

# Convertimos los DataFrames divididos a Datasets de HuggingFace
train_dataset = Dataset.from_pandas(train_df[['text', 'label_id']])
test_dataset = Dataset.from_pandas(test_df[['text', 'label_id']])

print(f"Entrenamiento: {len(train_dataset)} | Prueba: {len(test_dataset)}")

# --- 3. ENTRENAMIENTO (CORREGIDO PARA SETFIT v1.0+) ---
print("🚀 Configurando el modelo...")
model = SetFitModel.from_pretrained("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

# CORRECCIÓN CLAVE 1: 'num_iterations' se mueve AQUÍ dentro de TrainingArguments
args = TrainingArguments(
    output_dir="./checkpoints",
    batch_size=16,
    num_epochs=1,
    eval_strategy="epoch",       # CORRECCIÓN 2: Se renombró de 'evaluation_strategy' a 'eval_strategy'
    save_strategy="epoch",
    load_best_model_at_end=True,
    num_iterations=5             # <--- AQUÍ ES SU NUEVO LUGAR
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=train_dataset,  # CORREGIDO: Usamos la variable directa
    eval_dataset=test_dataset,    # CORREGIDO: Usamos la variable directa
    metric="accuracy",
    column_mapping={"text": "text", "label_id": "label"}
)

print(f"⏳ Entrenando con {len(train_dataset)} registros de entrenamiento...")
trainer.train()

# --- 4. EVALUACIÓN Y GUARDADO ---
metrics = trainer.evaluate()
print(f"✅ Métricas finales: {metrics}")

# Guardar
model_path = os.getenv('MODEL_OUTPUT_PATH', 'ml_modelo/mi_modelo_tickets')
model.save_pretrained(model_path)
print(f"💾 Modelo guardado en '{model_path}'")