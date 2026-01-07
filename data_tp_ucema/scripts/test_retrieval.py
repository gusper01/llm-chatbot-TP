from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

def main():
    load_dotenv()  # debe encontrar .env en la raíz del repo (o donde lo tengas)
    print("[DEBUG] script path:", Path(__file__).resolve())
    print("[DEBUG] cwd:", Path.cwd())
    # Paths robustos (relativos a este archivo)
    REPO_ROOT = Path(__file__).resolve().parents[2]

    PERSIST_DIR = REPO_ROOT / "data_tp_ucema" / "app" / "rag" / "chroma_data"
    COLLECTION = "finance_collection"
    
    print("[DEBUG] persist dir (raw):", PERSIST_DIR)
    print("[DEBUG] persist dir (resolved):", PERSIST_DIR.resolve())
    print("[DEBUG] listing parent:", list(PERSIST_DIR.parent.iterdir())[:10])
    print("[INFO] Persist dir:", PERSIST_DIR)
    print("[INFO] Exists:", PERSIST_DIR.exists())
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    db = Chroma(
        collection_name=COLLECTION,
        persist_directory=str(PERSIST_DIR),
        embedding_function=embeddings
    )

    query = "¿Qué es el Value at Risk (VaR) y para qué se usa?"
    print("\n[QUERY]", query)

    docs = db.similarity_search(query, k=3)

    print("\n[INFO] Resultados:", len(docs))
    for i, d in enumerate(docs, 1):
        print(f"\n--- Resultado {i} ---")
        # metadata típica: source, etc. (depende de cómo lo cargaste)
        print("metadata:", d.metadata)
        print("content (inicio):")
        print(d.page_content[:500])

if __name__ == "__main__":
    main()
