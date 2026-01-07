import os

from fastapi import FastAPI

from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from data_tp_ucema.app.routes.chatbotV2_finance import router as finance_router



# Creamos la instancia principal de la aplicación FastAPI
# Esta aplicación manejará todas las peticiones HTTP
app = FastAPI()

# Agregamos middleware CORS (Cross-Origin Resource Sharing)
# CORS permite que las páginas HTML (frontend) se comuniquen con la API (backend)
# sin ser bloqueadas por las políticas de seguridad del navegador
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ["*"] permite peticiones desde cualquier origen (útil para desarrollo)
    allow_credentials=True,  # Permite enviar cookies y credenciales
    allow_methods=["*"],  # Permite todos los métodos HTTP (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Permite todos los headers HTTP
)

app.include_router(finance_router)
#app.include_router(chatbotV2_finance.router)
# Registramos el router del ChatBot V1 (endpoints: /chat)
# Este router contiene el endpoint para el chatbot simple sin memoria
# app.include_router(chatbot.router)

# # Registramos el router del ChatBot V2 (endpoints: /chatt, /upload-data)
# # Este router contiene los endpoints para el chatbot avanzado con sistema de agentes y memoria
# app.include_router(chatbotV2.router)

# Decorador que define un endpoint HTTP GET para la ruta raíz "/"
# response_class=HTMLResponse: indica que retornamos HTML en lugar de JSON
@app.get("/", response_class=HTMLResponse)
async def read_root():
    """
    Endpoint que sirve la página principal (index.html)
    Esta página muestra un selector visual para elegir entre ChatBot V1 y V2
    """
    # Imprime el directorio actual (útil para debugging)
    print("Current Directory:", os.getcwd())
    # Abre y lee el archivo HTML de la página principal
    # encoding="utf-8": asegura que se lean correctamente caracteres especiales (tildes, ñ, etc.)
    with open("./app/static/index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    # Retorna el contenido HTML con código de estado 200 (éxito)
    return HTMLResponse(content=html_content, status_code=200)

# Endpoint GET para servir la interfaz del ChatBot V1
@app.get("/chatbot-v1", response_class=HTMLResponse)
async def chatbot_v1():
    """
    Endpoint que sirve la interfaz web del ChatBot V1 (chatbot-v1.html)
    Esta interfaz permite interactuar con el chatbot simple sin memoria
    """
    # Abre y lee el archivo HTML del ChatBot V1
    with open("./app/static/chatbot-v1.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    # Retorna el contenido HTML
    return HTMLResponse(content=html_content, status_code=200)

# Endpoint GET para servir la interfaz del ChatBot V2
@app.get("/chatbot-v2", response_class=HTMLResponse)
async def chatbot_v2():
    """
    Endpoint que sirve la interfaz web del ChatBot V2 (chatbot-v2.html)
    Esta interfaz permite interactuar con el chatbot avanzado con sistema de agentes y memoria
    """
    # Abre y lee el archivo HTML del ChatBot V2
    with open("./app/static/chatbot-v2.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    # Retorna el contenido HTML
    return HTMLResponse(content=html_content, status_code=200) 