# 🌦️ Agente de Clima IA con Groq y Gradio

Un agente de inteligencia artificial construido con Python que no solo conversa, sino que **utiliza herramientas (Function Calling)** para consultar el clima en tiempo real. Utiliza la interfaz de usuario de **Gradio** y se conecta al poderoso modelo `llama-3.3-70b-versatile` a través de la API ultrarrápida de **Groq**.

Este proyecto ha evolucionado de un simple chatbot a un **Agente IA**. Cuenta con **soporte de memoria** (recuerda el contexto de la conversación), un **sistema de prompts dinámico** y la capacidad de conectarse a la API de **OpenWeatherMap** para brindar datos meteorológicos precisos.

## 🚀 Características principales

*   **Uso de Herramientas (Tool Use / Function Calling)**: El agente es capaz de decidir cuándo necesita consultar el clima y ejecuta la función correspondiente de forma autónoma.
*   **Velocidad extrema**: Impulsado por la inferencia ultra rápida de Groq.
*   **Memoria de contexto**: El agente recuerda los mensajes anteriores de la conversación actual.
*   **Prompting dinámico en vivo**: Puedes editar las instrucciones de comportamiento (prompt del sistema) en el archivo `config.py` y el agente adoptará la nueva personalidad en el momento, sin necesidad de reiniciar el servidor.
*   **Interfaz elegante**: Gracias a Gradio, tendrás una UI web lista para usar en segundos.

---

## 🛠️ Requisitos previos

Para correr este proyecto necesitas:
1. Tener **Python 3.8+** instalado en tu computadora.
2. Un manejador de paquetes de Python (recomendamos `uv` por su velocidad, o el clásico `pip`).
3. Una **API Key gratuita de Groq**. Puedes obtenerla en [console.groq.com/keys](https://console.groq.com/keys).
4. Una **API Key de OpenWeatherMap** para los datos del clima. Puedes obtenerla en [openweathermap.org](https://openweathermap.org/api).

---

## ⚙️ Instalación y Configuración

Sigue estos pasos para poner a correr tu agente localmente:

### 1. Clonar o descargar el proyecto
Asegúrate de tener todos los archivos en una misma carpeta (incluyendo `app.py`, `config.py`, `requirements.txt` y tu archivo de entorno).

### 2. Configurar tus API Keys
Crea un archivo llamado `.env` en la raíz del proyecto (si no existe, puedes guiarte con `.env_ejemplo`) y agrega tus claves de API de Groq y OpenWeatherMap de esta manera:

```env
GROQ_API_KEY=tu_api_key_de_groq_aqui
WEATHER_API_KEY=tu_api_key_de_openweathermap_aqui
```

### 3. Instalar las dependencias
Abre una terminal en la carpeta del proyecto e instala las librerías necesarias.

Si usas **uv** (recomendado):
```bash
uv pip install -r requirements.txt
```

Si usas **pip** normal:
```bash
pip install -r requirements.txt
```
*(Nota: asegúrate de que `requests` esté incluido en tus dependencias si no lo estaba)*

---

## 🏃‍♂️ Cómo ejecutarlo

Una vez instaladas las dependencias, simplemente corre el archivo principal:

Usando **Python** estándar:
```bash
python app.py
```
*(O `uv run app.py` si estás utilizando un entorno gestionado por uv)*

En la consola verás un mensaje indicando que el servidor está corriendo en una URL local, generalmente:
👉 `http://127.0.0.1:7860`

¡Abre ese enlace en tu navegador web y prueba preguntarle por el clima!

---

## ✏️ ¿Cómo personalizar al Agente?

Abre el archivo `config.py`. Allí encontrarás la variable `SYSTEM_PROMPT`. 
Puedes modificar ese texto usando lenguaje natural para decirle a la IA cómo quieres que actúe. Al guardar el archivo, los cambios aplicarán inmediatamente en los próximos mensajes del chat.
