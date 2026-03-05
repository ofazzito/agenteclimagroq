import os
import importlib
import json
import requests
import gradio as gr
from groq import Groq
from dotenv import load_dotenv
import config

# Cargar las variables de entorno desde el archivo .env
load_dotenv()

# Obtener la API key de Groq
api_key = os.getenv("GROQ_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# Inicializar el cliente de Groq
client = Groq(api_key=api_key)

# ========== HERRAMIENTAS DEL AGENTE ==========

def obtener_clima(ciudad: str) -> str:
    """
    Obtiene el clima actual de una ciudad usando OpenWeatherMap API.
    
    Args:
        ciudad: Nombre de la ciudad (ej: "Buenos Aires", "Madrid")
    
    Returns:
        str: Información del clima en formato JSON
    """
    if not WEATHER_API_KEY:
        return json.dumps({"error": "WEATHER_API_KEY no configurada en el archivo .env"})
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={ciudad}&appid={WEATHER_API_KEY}&units=metric&lang=es"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            resultado = {
                "ciudad": data["name"],
                "pais": data["sys"]["country"],
                "temperatura": data["main"]["temp"],
                "sensacion_termica": data["main"]["feels_like"],
                "humedad": data["main"]["humidity"],
                "descripcion": data["weather"][0]["description"],
                "viento": data["wind"]["speed"]
            }
            return json.dumps(resultado, ensure_ascii=False)
        else:
            return json.dumps({"error": f"Ciudad no encontrada o error en la API (código: {response.status_code})"})
    
    except Exception as e:
        return json.dumps({"error": f"Error al obtener el clima: {str(e)}"})

# Definición de herramientas para Groq (function calling)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "obtener_clima",
            "description": "Obtiene el clima actual de una ciudad específica. Usa esta función cuando el usuario pregunte por el clima, temperatura o condiciones meteorológicas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ciudad": {
                        "type": "string",
                        "description": "El nombre de la ciudad (ej: 'Buenos Aires', 'Madrid', 'New York')"
                    }
                },
                "required": ["ciudad"]
            }
        }
    }
]

# Mapeo de nombres de funciones a sus implementaciones
AVAILABLE_FUNCTIONS = {
    "obtener_clima": obtener_clima
}

# Función para cargar el prompt del sistema desde config.py
def load_system_prompt():
    try:
        # Recargamos el módulo en cada mensaje para que tome los cambios en caliente
        importlib.reload(config)
        return config.SYSTEM_PROMPT
    except Exception as e:
        print(f"Error cargando config.py: {e}")
        return "Eres un asistente útil."

# Función principal del chat que interactúa con la API de Groq
def chat_with_groq(message, history):
    # Cargar el prompt cada vez permite cambiarlo en caliente editando config.py
    system_prompt = load_system_prompt()
    
    # 1. Agregar el prompt del sistema al inicio
    messages = [{"role": "system", "content": system_prompt}]
    
    # 2. Agregar el historial de la conversación previa para mantener la memoria
    if history:
        if isinstance(history[0], dict) and "role" in history[0]:
            # Formato de Gradio 5 (lista de diccionarios)
            for msg in history:
                messages.append({"role": msg.get("role"), "content": msg.get("content")})
        else:
            # Formato antiguo (lista de tuplas / listas)
            for user_msg, assistant_msg in history:
                messages.append({"role": "user", "content": user_msg})
                if assistant_msg:
                    messages.append({"role": "assistant", "content": assistant_msg})
            
    # 3. Agregar el mensaje actual del usuario
    messages.append({"role": "user", "content": message})
    
    try:
        # PRIMERA LLAMADA: Evaluación y Decisión
        # Aquí es donde ocurre la "magia" del Agente. Le pasamos el historial del chat
        # y la lista de herramientas disponibles (TOOLS).
        # Al poner tool_choice="auto", el propio modelo (llama-3.3-70b) analiza el mensaje 
        # del usuario y decide por sí mismo si:
        # A) Responde normalmente (ej: si el usuario dice "Hola")
        # B) Necesita ejecutar una herramienta (ej: si dice "¿Cómo está el clima en París?")
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            stream=False 
        )
        
        response_message = response.choices[0].message
        
        # El modelo llenará esta variable si decidió que NECESITA usar una herramienta
        tool_calls = response_message.tool_calls
        
        # Si el modelo decidió llamar a una herramienta (tool_calls no está vacío)
        if tool_calls:
            # Agregamos la respuesta del asistente (con la solicitud de la herramienta) al historial
            messages.append(response_message)
            
            # Procesamos cada herramienta solicitada (el modelo puede pedir varias a la vez)
            for tool_call in tool_calls:
                # El modelo dedujo y extrajo estos datos: el nombre de la función y la ciudad
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                print(f"🔧 El modelo decidió usar la herramienta: {function_name} con argumentos {function_args}")
                yield f"*(El Agente decidió consultar el clima de {function_args.get('ciudad', '...')}...)*"
                
                # Ejecutar la función
                if function_name in AVAILABLE_FUNCTIONS:
                    function_response = AVAILABLE_FUNCTIONS[function_name](**function_args)
                else:
                    function_response = json.dumps({"error": f"Función {function_name} no encontrada"})
                
                print(f"📊 Respuesta de la herramienta: {function_response}")
                
                # Agregar la respuesta de la función al historial
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": function_response
                })
            
            # SEGUNDA LLAMADA: Ahora con los datos de la herramienta, le pedimos la respuesta final al modelo (con streaming)
            second_response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                stream=True
            )
            
            partial_message = ""
            for chunk in second_response:
                if chunk.choices[0].delta.content is not None:
                    partial_message += chunk.choices[0].delta.content
                    yield partial_message
                    
        else:
            # Si NO usó herramientas, simplemente devolvemos la respuesta de la primera llamada
            # (Aunque Groq lo generó de una, se muestra rápido en la interfaz)
            yield response_message.content
                
    except Exception as e:
        yield f"**Error al comunicarse con la API:**\n{str(e)}\n\n*Asegúrate de haber puesto tu GROQ_API_KEY en el archivo .env*"

# Crear la interfaz gráfica con Gradio
demo = gr.ChatInterface(
    fn=chat_with_groq,
    title="🤖 Agente de Clima IA (Groq)",
    description="Un agente IA con memoria capaz de consultar el clima en tiempo real. Edita el archivo `config.py` para cambiar las instrucciones y `.env` para agregar tu GROQ_API_KEY y WEATHER_API_KEY.",
    examples=["Hola, ¿qué puedes hacer?", "¿Qué clima hace hoy en Buenos Aires?", "Dime la temperatura en Madrid."],
)

if __name__ == "__main__":
    # Lanzar la aplicación en local
    demo.launch()
