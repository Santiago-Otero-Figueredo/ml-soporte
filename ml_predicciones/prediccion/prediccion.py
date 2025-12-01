import os
import json
from setfit import SetFitModel
from dotenv import load_dotenv

load_dotenv()

# Configuración
ruta_modelo = os.getenv('MODEL_OUTPUT_PATH', 'ml_modelo/mi_modelo_tickets')

# 1. CARGAR MODELO
print(f"📂 Cargando cerebro desde: {ruta_modelo}")
try:
    model = SetFitModel.from_pretrained(ruta_modelo)
except Exception as e:
    print(f"❌ Error: {e}")
    exit()

# 2. CARGAR ETIQUETAS (El modelo ya las trae consigo)
ruta_labels = os.path.join(ruta_modelo, "labels.json")
try:
    with open(ruta_labels, "r") as f:
        # JSON guarda las claves como strings ("0"), convertimos a enteros (0)
        id2label = {int(k): v for k, v in json.load(f).items()}
    print("✅ Etiquetas cargadas exitosamente.")
except FileNotFoundError:
    print("❌ No encontré el archivo labels.json. Asegúrate de haber corrido el entrenamiento nuevo.")
    exit()

# 3. PROBAR
texto_a_probar = "No me sale el boton para cargar mi documento"
print(f"\n📝 Analizando: '{texto_a_probar}'")

# Predicción
pred_id = model.predict([texto_a_probar])[0]
nombre_etiqueta = id2label.get(int(pred_id), "Desconocido")

print("-" * 30)
print(f"✅ Resultado: {nombre_etiqueta}")
print("-" * 30)