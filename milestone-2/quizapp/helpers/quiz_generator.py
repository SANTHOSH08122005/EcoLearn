import json
import re
from .gemini_generator import generate_with_gemini

def _extract_json_blocks(text: str):
    """
    Extract JSON array from Gemini output.
    Supports plain JSON or fenced blocks.
    """
    try:
        return json.loads(text)
    except Exception:
        pass

    fence = re.search(r"```(?:json)?\s*(.+?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if fence:
        return json.loads(fence.group(1).strip())

    arr = re.search(r"(\[\s*\{.*\}\s*\])", text, flags=re.DOTALL)
    if arr:
        return json.loads(arr.group(1))

    raise ValueError("Could not parse JSON from Gemini output.")

def generate_questions(category: str, subcategory: str, num_questions: int):
    """
    Wrapper around Gemini quiz generation.
    Returns a list of dicts with keys: question, options, correct_answer, difficulty.
    """
    raw = generate_with_gemini(category, subcategory, num_questions)
    return _extract_json_blocks(raw)

