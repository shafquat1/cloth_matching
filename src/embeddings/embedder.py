import ollama
import config

_client = None


def _get_client() -> ollama.Client:
    global _client
    if _client is None:
        _client = ollama.Client(host=config.OLLAMA_BASE_URL)
    return _client


def embed_text(text: str) -> list[float]:
    """Generate a 768-dim embedding using nomic-embed-text via Ollama."""
    response = _get_client().embeddings(model=config.OLLAMA_EMBED_MODEL, prompt=text)
    return response["embedding"]
