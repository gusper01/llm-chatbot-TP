# app/routes/chatbotV2_finance.py

from fastapi import APIRouter
#from models.chatbot import ChatRequest, ChatResponse
from data_tp_ucema.app.services.chatbot_serviceV2_finance import ChatbotServiceV2Finance
from data_tp_ucema.models.chatbot import ChatRequest, ChatResponse
router = APIRouter()

# Instancia del servicio FINANCE V2 (RAG + Memoria)
chatbot_service_finance_v2 = ChatbotServiceV2Finance()


@router.post("/chat-finance-v2", response_model=ChatResponse)
async def chat_finance_v2(request: ChatRequest):
    """
    Endpoint FINANCE V2:
    - RAG persistente (Chroma)
    - Memoria conversacional persistente por chat_id
    """
    return await chatbot_service_finance_v2.get_response(request)
