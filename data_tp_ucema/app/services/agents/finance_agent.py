# app/services/agents/finance_questions/finance_agent.py

from pathlib import Path
from typing import List, Optional, Tuple

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate
from langchain.schema import Document

from langchain_chroma import Chroma


class FinanceAgent:
    """
    Agente de finanzas:
    - Abre un Chroma persistente ya ingestado (finance_collection)
    - Ejecuta ConversationalRetrievalChain con memory
    """

    layer = "finance_questions"
    collection_name = "finance_collection"

    def __init__(self):
        # Ruta al chroma persistente que ya generaste por ingesta
        # Ajustada a tu repo: .../data_tp_ucema/apps/rag/chroma_data
        repo_root = Path(__file__).resolve().parents[5]  # .../repo
        persist_path = repo_root / "data_tp_ucema" / "app" / "rag" / "chroma_data"
        self.persist_directory = str(persist_path)

        self.embeddings = OpenAIEmbeddings()

        # Abrir colección persistente
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            collection_name=self.collection_name,
            embedding_function=self.embeddings
        )

        count = self.vectorstore._collection.count()
        print(f"✓ Finance collection cargada: {count} docs | persist: {self.persist_directory}")

        self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 4})

        chat_model = "gpt-3.5-turbo"
        self.llm = ChatOpenAI(model=chat_model, temperature=0, max_tokens=500)

        self.instruction_template = self._load_instruction_template()

    def _load_instruction_template(self) -> str:
        # Podés versionarlo en instruction.txt como en el ejemplo
        p = Path("./app/services/agents/finance_questions/instruction.txt")
        if p.exists():
            return p.read_text(encoding="utf-8")

        # Fallback
        return (
            "Eres FinanceAgent. Responde usando exclusivamente el CONTEXTO recuperado. "
            "Si el contexto no contiene la respuesta, decilo explícitamente."
        )

    def _create_chain(self, memory) -> Optional[ConversationalRetrievalChain]:
        if not self.retriever:
            return None

        instruction = self.instruction_template.replace("{Context}", "{context}")

        template = f"""{instruction}

HISTORIAL (para referencias del diálogo):
{{chat_history}}

CONTEXTO (documentos recuperados):
{{context}}

PREGUNTA:
{{question}}

RESPUESTA (clara, técnica y concisa):
"""
        prompt = PromptTemplate(
            template=template,
            input_variables=["chat_history", "context", "question"]
        )

        def get_chat_history(msgs) -> str:
            rows = []
            for m in msgs:
                role = "Usuario" if getattr(m, "type", "") == "human" else "Asistente"
                rows.append(f"{role}: {getattr(m, 'content', str(m))}")
            return "\n".join(rows)

        return ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.retriever,
            memory=memory,
            combine_docs_chain_kwargs={"prompt": prompt},
            return_source_documents=True,
            output_key="answer",
            get_chat_history=get_chat_history,
            verbose=False
        )

    async def generateResponse(self, input_text: str, memory=None) -> Tuple[str, List[Document]]:
        chain = self._create_chain(memory)
        if not chain:
            return ("Base RAG no disponible.", [])

        result = chain.invoke({"question": input_text})
        answer = result.get("answer", "No se pudo generar respuesta.")
        source_docs = result.get("source_documents", [])
        return answer, source_docs
