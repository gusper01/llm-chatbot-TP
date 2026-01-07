# app/services/chatbot_serviceV2_finance.py

import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import HTTPException

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.memory import ConversationSummaryBufferMemory
from langchain_community.chat_message_histories import FileChatMessageHistory


from data_tp_ucema.models.chatbot import ChatRequest, ChatResponse

# Agente Finance (app/services/agents/finance_questions/finance_agent.py)
from data_tp_ucema.app.services.agents.finance_agent import FinanceAgent

import openai


# ------------------------------------------------------------------------------
# Carga .env (misma estrategia que tu service V2 actual)
# ------------------------------------------------------------------------------
project_dir = Path(__file__).resolve().parent.parent.parent  # .../app
env_path = project_dir / ".env"

if env_path.exists():
    load_dotenv(env_path, override=True)
else:
    load_dotenv(override=True)


class ChatbotServiceV2Finance:
    """
    FINANCE V2:
    - 1 agente principal (FinanceAgent) con RAG persistente (Chroma)
    - Memoria conversacional persistente por chat_id (ConversationSummaryBufferMemory + FileChatMessageHistory)
    """

    def __init__(self):
        # ---------------------------
        # API Key OpenAI
        # ---------------------------
        self.openai_api_key = (os.getenv("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY") or "").strip()
        if not self.openai_api_key:
            raise ValueError(f"OPENAI_API_KEY no encontrada o vacía. Revisa {env_path}.")

        openai.api_key = self.openai_api_key

        # ---------------------------
        # LLM para resúmenes de memoria
        # ---------------------------
        # Podés parametrizarlo por env si querés
        summary_model = os.getenv("OPENAI_SUMMARY_MODEL", "gpt-3.5-turbo")

        self.summary_llm = ChatOpenAI(
            model=summary_model,
            temperature=0,
            max_tokens=200
        )

        # ---------------------------
        # Persistencia de memoria
        # ---------------------------
        self.memory_dir = Path("./conversation_memories_finance")
        self.memory_dir.mkdir(exist_ok=True)

        self.conversation_memories = {}

        # ---------------------------
        # Agente Finance
        # ---------------------------
        self.finance_agent = FinanceAgent()

        print("✓ ChatbotServiceV2Finance inicializado (RAG + Memoria persistente).")

    def _get_or_create_memory(self, chat_id: str) -> ConversationSummaryBufferMemory:
        if chat_id not in self.conversation_memories:
            safe_chat_id = "".join(c for c in chat_id if c.isalnum() or c in ("-", "_"))
            memory_file = self.memory_dir / f"{safe_chat_id}_memory.json"

            chat_history = FileChatMessageHistory(str(memory_file))

            memory = ConversationSummaryBufferMemory(
                llm=self.summary_llm,
                chat_memory=chat_history,
                max_token_limit=1000,
                return_messages=True,
                memory_key="chat_history",
                output_key="answer",
            )

            self.conversation_memories[chat_id] = memory

            existing = len(chat_history.messages) if chat_history.messages else 0
            print(f"📂 Memoria FINANCE: {memory_file} (mensajes existentes: {existing})")

        return self.conversation_memories[chat_id]

    async def get_response(self, request: ChatRequest) -> ChatResponse:
        try:
            memory = self._get_or_create_memory(request.chat_id)

            # Generación con RAG + memoria
            response_text, source_docs = await self.finance_agent.generateResponse(
                input_text=request.message,
                memory=memory
            )

            # Persistencia: en general ConversationalRetrievalChain guarda en memoria,
            # pero forzamos guardado para asegurar archivo actualizado.
            try:
                if hasattr(memory.chat_memory, "save_messages"):
                    memory.chat_memory.save_messages()
            except Exception as e:
                print(f"⚠ No se pudo forzar persistencia del historial: {e}")

            # (Opcional) podrías devolver también sources en otro modelo de respuesta
            return ChatResponse(chat_id=request.chat_id, response=response_text)

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error procesando la pregunta (Finance V2): {str(e)}")
