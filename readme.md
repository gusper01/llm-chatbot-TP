# 📌 README.md — Trabajo Final IA Generativa

## 1. Descripción general del proyecto

Este proyecto implementa un Chatbot basado en LLM con arquitectura RAG, orientado al dominio de finanzas cuantitativas, utilizando:

OpenAI (LLM)
LangChain
ChromaDB como vector store persistente
FastAPI como interfaz de acceso (API REST)
Memoria conversacional por sesión (chat_id)

El sistema permite realizar preguntas conceptuales sobre finanzas (por ejemplo VaR, modelos financieros, econometría) utilizando recuperación semántica sobre documentos propios y manteniendo contexto conversacional.

## 2. Arquitectura general

```text
Diagrama lógico (descriptivo)
Usuario
  │
  ▼
FastAPI (main.py)
  │
  ▼
Router (/chat-finance-v2)
  │
  ▼
ChatbotServiceV2Finance
  │
  ├── Memory (por chat_id)
  ├── Retriever (ChromaDB persistente)
  ├── Prompt / Chain (LangChain)
  └── LLM (OpenAI)

```

## 3. Componentes requeridos (según consigna)

🔗 Chains

Se utilizan chains de LangChain para:

combinar contexto recuperado (RAG) + historial de conversación

estructurar el prompt enviado al LLM

Implementado en:

app/services/chatbot_serviceV2_finance.py

🧠 Memory (Memoria conversacional)

Memoria por chat_id

Permite mantener contexto entre preguntas sucesivas

Ejemplo:

“¿Qué es el VaR?”

“¿Y cómo se calcula?”

Implementado dentro del servicio V2 utilizando estructuras de memoria de LangChain.

🧰 Tools

El Retriever (Chroma) funciona como herramienta semántica

El servicio decide cuándo consultar el vector store

(No se usan tools externas tipo APIs financieras para mantener el scope acotado al curso).

🤖 Agents

El chatbot V2 actúa como agente único especializado en finanzas

El diseño permite extender a múltiples agentes por dominio

Implementado en:

app/services/agents/finance_agent.py

📚 RAG (Retrieval Augmented Generation)

Vector store persistente con ChromaDB

Documentos financieros en texto plano

Chunking + embeddings

Recuperación top-k antes de generar la respuesta

Persistencia en:

app/rag/chroma_data/

🔌 LLM OpenAI

Se utiliza la API oficial de OpenAI

La API Key se carga desde variables de entorno

Centralizada en un único archivo de configuración

Archivo:

models/configOpenAI.py

## 4. Estructura del repositorio

```text
cursoGenAIUcema/
│
├── data_tp_ucema/
│   ├── app/
│   │   ├── main.py                 # FastAPI app
│   │   ├── routes/
│   │   │   └── chatbotV2_finance.py
│   │   ├── services/
│   │   │   ├── chatbot_serviceV2_finance.py
│   │   │   └── agents/
│   │   │       └── finance_agent.py
│   │   └── rag/
│   │       └── chroma_data/         # Vector store persistente
│   │
│   ├── scripts/
│   │   ├── ingesta_rag.py           # Ingesta de documentos
│   │   └── test_retrieval.py        # Test de recuperación
│   │
│   └── models/
│       └── configOpenAI.py          # Configuración OpenAI (test)
│
├── requirements.txt
├── README.md
└── .env (no versionado)

```

## 5. Dependencias

Las dependencias principales se encuentran en requirements.txt.

Instalación:

pip install -r requirements.txt

## 6. Configuración de entorno

Crear archivo .env en la raíz del proyecto:

OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx


La clave es cargada automáticamente mediante load_dotenv().

## 7. Construcción del vector store (RAG)

### 7.1 Ingesta de documentos

Los documentos fuente se colocan en:

app/rag/docs/


Ejecución de la ingesta:

python data_tp_ucema/scripts/ingesta_rag.py

lee los documentos

los divide en chunks

genera embeddings

persiste el vector store en chroma_data

### 7.2 Persistencia

ChromaDB se ejecuta en modo persistente

La base se reutiliza entre ejecuciones

No es necesario re-ingestar para cada arranque del chatbot

## 8. Ejecución del chatbot (FastAPI)

Desde la raíz del proyecto:

uvicorn data_tp_ucema.app.main:app --reload


Acceso a documentación interactiva:

http://127.0.0.1:8000/docs


Endpoint principal:

POST /chat-finance-v2


Ejemplo de request:

{
  "chat_id": "demo-001",
  "message": "¿Qué es el Value at Risk?"
}

## Requisitos

- Python 3.10 o superior
- Git
- API Key válida de OpenAI


## Instalación del entorno

Clonar el repositorio:

```bash
git clone https://github.com/gusper01/llm-chatbot-TP.git
cd llm-chatbot-TP
```

Crear un entorno conda virtual

```bash 
conda create -n llm-chatbot python=3.10
```

Activar entorno conda

```bash 
conda activate llm-chatbot

```

Instalar dependencias

```bash 
pip install -r requirements.txt

```
