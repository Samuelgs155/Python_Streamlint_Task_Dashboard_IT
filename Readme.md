# Microservicio IT

Microservicio desarrollado en **Python** que expone una API simple, con separación clara entre modelos, lógica de negocio y punto de entrada. Pensado como base para servicios backend ligeros y fáciles de extender.

---

## 📂 Estructura del proyecto

.
├── main.py # Punto de entrada de la aplicación
├── service.py # Lógica de negocio
├── models.py # Modelos de datos
├── requirements.txt # Dependencias del proyecto
├── .vscode/
│ └── launch.json # Configuración de debug para VS Code
├── tests/
│ └── test_service.py # Tests básicos con pytest
├── .gitignore
├── LICENSE
└── README.md



---

## 🚀 Instalación y ejecución

### 1️ Clonar el repositorio
```bash
git clone https://github.com/TU_USUARIO/TU_REPO.git
cd TU_REPO


### 2️ Crear entorno virtual (recomendado)
python -m venv venv
source venv/bin/activate   # Linux / macOS
venv\Scripts\activate      # Windows


### 3️ Instalar dependencias

pip install -r requirements.txt


### 4️ Ejecutar la aplicación

python main.py


### 🧪 Tests

Para ejecutar los tests:

pytest


### 🛠️ Tecnologías usadas

Python 3.11+
pytest
VS Code (debug configurado)

