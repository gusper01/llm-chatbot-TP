from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

def main():
    load_dotenv()

    BASE_DIR = Path(__file__).resolve().parent
    PERSIST_DIR = BASE_DIR / "rag" / "chroma_data"
    COLLECTION = "finance_collection"

    print("[INFO] Persist dir:", PERSIST_DIR)
    print("[INFO] SQLite exists:", (PERSIST_DIR / "chroma.sqlite3").exists())

    emb = OpenAIEmbeddings(model="text-embedding-3-small")

    db = Chroma(
        collection_name=COLLECTION,
        persist_directory=str(PERSIST_DIR),
        embedding_function=emb
    )

    count = db._collection.count()
    print("[INFO] Collection:", COLLECTION)
    print("[INFO] Document count:", count)

    if count > 0:
        peek = db._collection.peek(limit=1)
        print("[INFO] Peek keys:", peek.keys())
        print("[INFO] Peek metadatas:", peek["metadatas"])
        print("[INFO] Peek doc snippet:", peek["documents"][0][:300])

if __name__ == "__main__":
    main()
