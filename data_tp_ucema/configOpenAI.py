from dotenv import load_dotenv
from openai import OpenAI
import os


def get_openai_client() -> OpenAI:
    """
    Inicializa y retorna un cliente OpenAI usando variables de entorno.
    """
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY no está definida en el entorno")

    return OpenAI(api_key=api_key)
try:
    client = get_openai_client()
    print("✅ Cliente OpenAI creado correctamente")
except Exception as e:
    print("❌ Error al crear el cliente OpenAI")
    print(e)