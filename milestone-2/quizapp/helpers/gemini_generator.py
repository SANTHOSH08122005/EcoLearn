# quizapp/helpers/gemini_generator.py
import os
import re
import json
from dotenv import load_dotenv
from google import genai   # this worked for you before
load_dotenv()

def _clean_json_text(text: str) -> str:
    text = text.strip()
    # remove triple backticks fences if present
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"```$", "", text)
        text = text.strip()
    # try to extract the first JSON array/object
    arr = re.search(r"(\[\s*\{.*\}\s*\])", text, flags=re.DOTALL)
    if arr:
        return arr.group(1)
    # else try to find first object
    obj = re.search(r"(\{\s*\".*\}\s*)", text, flags=re.DOTALL)
    if obj:
        return obj.group(1)
    return text

def generate_with_gemini(category: str, subcategory: str, num_questions: int = 10) -> list:
    """Call Gemini and return a Python list of question dicts.
       Each dict must have: question, options (list of 4), correct_answer (A-D), difficulty."""
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY not found in environment")

    # instantiate client the way you've used successfully
    client = genai.Client(api_key=gemini_api_key)

    prompt = f"""
You are a Quiz Generator AI.

Generate exactly {num_questions} multiple-choice questions for:

Category: {category}
Subcategory: {subcategory}

### Rules
- Each question object must have:
  - "question": string
  - "options": array of 4 strings, order must be [A, B, C, D]
  - "correct_answer": one of "A","B","C","D"
  - "difficulty": "Easy", "Medium", or "Hard"
- Do NOT add any explanations, notes, or commentary.
- Do NOT include markdown formatting (no ```json, no backticks).
- Return **only** a valid JSON array of objects.

### Example Output
[
  {{
    "question": "What is 2+2?",
    "options": ["1", "2", "3", "4"],
    "correct_answer": "D",
    "difficulty": "Easy"
  }},
  {{
    "question": "Which planet is closest to the Sun?",
    "options": ["Venus", "Mars", "Mercury", "Earth"],
    "correct_answer": "C",
    "difficulty": "Easy"
  }}
]
"""

             
 


    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    raw_text = getattr(response, "text", str(response)).strip()

    # DEBUG: optionally log raw_text to console when testing
    print("RAW DATA FROM GEMINI:", raw_text[:1000])  # first 1000 chars

    cleaned = _clean_json_text(raw_text)
    try:
        payload = json.loads(cleaned)
    except Exception as e:
        # try more heuristics: sometimes API returns an object with a top level key
        try:
            obj = json.loads(raw_text)
            # normalize known keys:
            if isinstance(obj, dict) and "quiz" in obj:
                payload = obj["quiz"]
            elif isinstance(obj, dict) and "quiz_questions" in obj:
                payload = obj["quiz_questions"]
            else:
                raise
        except Exception as ex:
            raise ValueError(f"Failed to parse JSON from Gemini output: {e}\nRAW:\n{raw_text[:1000]}") from ex

    # Normalize: if payload is dict with quiz key -> list, otherwise must be list
    if isinstance(payload, dict):
        # try keys we know
        for k in ("quiz", "quiz_questions", "questions"):
            if k in payload and isinstance(payload[k], list):
                payload = payload[k]
                break

    if not isinstance(payload, list):
        raise ValueError("Gemini returned JSON but not a list of questions")

    # Normalize each item: ensure keys present and options as list
    normalized = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        q = item.get("question") or item.get("question_text") or item.get("q") or ""
        options = item.get("options") or item.get("choices") or item.get("answers")
        # if options is dict { "A": "...", "B": "..."} convert to list order A-D
        if isinstance(options, dict):
            options = [options.get("A"), options.get("B"), options.get("C"), options.get("D")]
        # ensure list of strings
        if not isinstance(options, list) or len(options) < 4:
            continue
        options = [str(options[i]) if options[i] is not None else "" for i in range(4)]
        correct = str(item.get("correct_answer") or item.get("answer") or "A").strip().upper()[:1]
        if correct not in ("A","B","C","D"):
            correct = "A"
        difficulty = item.get("difficulty") or "Medium"
        normalized.append({
            "question": q.strip(),
            "options": options,
            "correct_answer": correct,
            "difficulty": difficulty
        })

    return normalized
