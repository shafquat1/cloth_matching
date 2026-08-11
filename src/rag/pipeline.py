import json
import itertools
import ollama
import config
from src.embeddings.embedder import embed_text
from src.firebase.firestore import vector_search

_client = None

RANK_SYSTEM_PROMPT = """You are a professional fashion stylist. You will be given a list of outfit combinations and a style goal.
Evaluate each combination and return ONLY a valid JSON array ranked from best to worst match.

Each element in the array must have:
{
  "outfit_indices": [<index of article 1>, <index of article 2>, ...],
  "score": <float 0.0-1.0>,
  "explanation": "<1-2 sentence explanation of why this combination works or doesn't>"
}

Return ONLY the JSON array, no other text."""


def _get_client() -> ollama.Client:
    global _client
    if _client is None:
        _client = ollama.Client(host=config.OLLAMA_BASE_URL)
    return _client


def _build_combinations(articles: list[dict]) -> list[list[dict]]:
    groups: dict[str, list[dict]] = {}
    for article in articles:
        t = article.get("type", "accessory")
        groups.setdefault(t, []).append(article)

    tops = groups.get("top", [])
    bottoms = groups.get("bottom", [])
    shoes = groups.get("shoes", [None])

    combos = []
    for top, bottom in itertools.product(tops[:5], bottoms[:5]):
        base = [top, bottom]
        if shoes[0] is not None:
            base.append(shoes[0])
        combos.append(base)

    if not combos and articles:
        combos = [articles[:4]]

    return combos[:10]


def find_outfits(style: str, gender: str, top_n: int = 3) -> list[dict]:
    query_embedding = embed_text(style)
    articles = vector_search(query_embedding, gender=gender, limit=20)

    if not articles:
        return []

    combos = _build_combinations(articles)
    if not combos:
        return []

    combos_text = []
    for i, combo in enumerate(combos):
        items = [
            f"{a.get('type','?').upper()}: {a.get('description', 'No description')[:120]}"
            for a in combo
        ]
        combos_text.append(f"Combo {i}: " + " | ".join(items))

    prompt = (
        f"Style goal: {style}\n"
        f"Gender: {gender}\n\n"
        f"Outfit combinations to evaluate:\n"
        + "\n".join(combos_text)
        + f"\n\nRank the top {min(top_n, len(combos))} combinations. Return JSON array."
    )

    response = _get_client().chat(
        model=config.OLLAMA_TEXT_MODEL,
        messages=[
            {"role": "system", "content": RANK_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    raw = response["message"]["content"].strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    rankings = json.loads(raw)

    results = []
    for rank in rankings[:top_n]:
        indices = rank.get("outfit_indices", [])
        outfit_articles = combos[indices[0]] if indices and indices[0] < len(combos) else []
        results.append({
            "articles": outfit_articles,
            "score": rank.get("score", 0.0),
            "explanation": rank.get("explanation", ""),
        })

    return results
