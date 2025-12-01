# Configuración automática del PYTHONPATH para imports limpios
import sys
from pathlib import Path

# Detectar automáticamente la raíz del proyecto (donde está settings/)
current_file = Path(__file__)
project_root = current_file.parent.parent  # Subir dos niveles desde src/__init__.py

# Añadir al path solo si no está ya
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Ahora 'from settings import X' funcionará desde cualquier lugar