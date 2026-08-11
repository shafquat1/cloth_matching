import json
import re
import ollama
import config

_client = None

PROMPT = """You are a fashion analyst. Look at the clothing item in the image carefully.

Return ONLY a JSON object — no explanation, no markdown, no extra text. Use this exact structure:

{"type":"top","color":["white"],"material":"cotton","style_tags":["casual"],"gender":"unisex","occasion":["everyday"],"description":"A plain white cotton t-shirt suitable for casual everyday wear."}

Rules:
- "type" must be one of: top, bottom, shoes, accessory, outerwear
- "color" is a list of 1-3 color names
- "material" is the fabric type (e.g. cotton, denim, leather, polyester)
- "style_tags" is a list of 2-5 keywords (e.g. casual, formal, streetwear, boho, athletic)
- "gender" must be one of: male, female, unisex
- "occasion" is a list of 1-3 occasions (e.g. everyday, office, party, sport, beach)
- "description" is 2-3 sentences describing the item for semantic search
- Output ONLY the JSON. Nothing else."""

DEFAULTS = {
    "type": "top",
    "color": ["unknown"],
    "material": "unknown",
    "style_tags": ["casual"],
    "gender": "unisex",
    "occasion": ["everyday"],
    "description": "",
}

VALID_TYPES = {"top", "bottom", "shoes", "accessory", "outerwear"}
VALID_GENDERS = {"male", "female", "unisex"}


def _get_client() -> ollama.Client:
    global _client
    if _client is None:
        _client = ollama.Client(host=config.OLLAMA_BASE_URL)
    return _client


def _extract_json(raw: str) -> dict:
    """Try several strategies to extract a JSON object from LLaVA's response."""
    # Strip markdown fences
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-z]*\n?", "", raw)
        raw = re.sub(r"```$", "", raw).strip()

    # Try direct parse first
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Find first {...} block
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    return {}


def _normalise(data: dict) -> dict:
    """Fill missing fields with defaults and fix invalid enum values."""
    result = {**DEFAULTS, **data}

    # Ensure list fields are actually lists
    for key in ("color", "style_tags", "occasion"):
        if isinstance(result[key], str):
            result[key] = [result[key]]

    # Validate enums
    if result["type"] not in VALID_TYPES:
        result["type"] = DEFAULTS["type"]
    if result["gender"] not in VALID_GENDERS:
        result["gender"] = DEFAULTS["gender"]

    # Build description from other fields if missing or empty
    if not result.get("description"):
        result["description"] = (
            f"A {', '.join(result['color'])} {result['material']} {result['type']} "
            f"with a {', '.join(result['style_tags'])} style, "
            f"suitable for {result['gender']} wear on {', '.join(result['occasion'])} occasions."
        )

    return result


def analyze_clothing(image_bytes: bytes) -> dict:
    """Analyse raw image bytes with LLaVA via Ollama. Returns structured, normalised metadata."""
    response = _get_client().chat(
        model=config.OLLAMA_VISION_MODEL,
        messages=[{"role": "user", "content": PROMPT, "images": [image_bytes]}],
    )

    raw = response["message"]["content"]
    data = _extract_json(raw)
    return _normalise(data)
