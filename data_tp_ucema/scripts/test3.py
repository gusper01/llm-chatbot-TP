from pathlib import Path
import chromadb
import traceback

def main():
    base_dir = Path(__file__).resolve().parent
    persist_dir = base_dir / "rag" / "chroma_data"

    print("[INFO] Persist dir:", persist_dir)
    print("[INFO] SQLite exists:", (persist_dir / "chroma.sqlite3").exists())

    client = chromadb.PersistentClient(path=str(persist_dir))

    cols = client.list_collections()
    print("\n[INFO] Collections found:", [c.name for c in cols])

    for c in cols:
        print(f"\n--- Collection: {c.name} ---")
        try:
            col = client.get_collection(name=c.name)
            n = col.count()
            print("count:", n)
            if n > 0:
                sample = col.peek(limit=1)
                print("peek keys:", list(sample.keys()))
                if "documents" in sample and sample["documents"]:
                    print("doc snippet:", sample["documents"][0][:200])
        except Exception as e:
            print("[ERROR] Falló count/peek:", repr(e))
            traceback.print_exc()

if __name__ == "__main__":
    main()
