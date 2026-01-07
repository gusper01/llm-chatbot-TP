from pathlib import Path
from dotenv import load_dotenv

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
# from langchain_community.vectorstores import Chroma
from langchain_chroma import Chroma


#BASE_DIR = Path(__file__).resolve().parent
#RAG_DIR = BASE_DIR / "rag"

DATA_TP_ROOT = Path(__file__).resolve().parents[1]   # .../data_tp_ucema
RAG_DIR = DATA_TP_ROOT / "app" / "rag"


FINANCE_DOCS_DIR = RAG_DIR / "docs"
PERSIST_DIR = RAG_DIR / "chroma_data"
COLLECTION = "finance_collection"


def load_documents(root: Path):
    docs = []
    for fp in root.rglob("*.txt"):
        docs.extend(TextLoader(str(fp), encoding="utf-8").load())
    for fp in root.rglob("*.md"):
        docs.extend(TextLoader(str(fp), encoding="utf-8").load())
    return docs

def main():
    load_dotenv()  # para OPENAI_API_KEY
    FINANCE_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    PERSIST_DIR.mkdir(parents=True, exist_ok=True)
    docs = load_documents(FINANCE_DOCS_DIR)
    if not docs:
        raise RuntimeError(f"No se encontraron docs en: {FINANCE_DOCS_DIR}")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=150
    )
    chunks = splitter.split_documents(docs)
    if not chunks:
        raise RuntimeError("No se generaron chunks (docs vacíos o splitter mal configurado).")

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    # 2) Crear / persistir
    vectordb = Chroma(
        collection_name=COLLECTION,
        persist_directory=str(PERSIST_DIR),
        embedding_function=embeddings,
    )

    # Si querés “recrear” desde cero (opcional):
    # vectordb.delete_collection()
    # vectordb = Chroma(collection_name=COLLECTION, persist_directory=PERSIST_DIR, embedding_function=embeddings)

    vectordb.add_documents(chunks)

    print(f"[OK] Ingesta completa. Chunks: {len(chunks)}")
    print(f"[OK] Persistido en: {PERSIST_DIR} | Collection: {COLLECTION}")

if __name__ == "__main__":
    main()
