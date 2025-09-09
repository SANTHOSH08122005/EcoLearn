import subprocess
import json
import re

def generate_with_llama(category, subcategory, num_questions=10):
    """Generate quiz questions using local Ollama (Llama 3)"""
    prompt = f"""
You are a Quiz Generator AI.

Generate exactly {num_questions} multiple-choice questions for:
Category: {category}
Subcategory: {subcategory}

### Requirements:
- Provide exactly 4 options per question (A, B, C, D).
- Exactly one correct answer (must be "A", "B", "C", or "D").
- Include difficulty: Easy, Medium, or Hard.
- ✅ Output must be ONLY valid JSON. No explanations, no text outside JSON.
- JSON format:
[
  {{
    "question": "...",
    "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}},
    "correct_answer": "A",
    "difficulty": "Easy"
  }}
]
"""



    result = subprocess.run(
        ["ollama", "run", "llama3", prompt],
        capture_output=True,
        text=True,
        encoding="utf-8",   # <-- force UTF-8 decode to avoid cp1252 error
        errors="ignore"
    )

    raw = result.stdout.strip()

    # 🔑 Try to extract JSON block
    match = re.search(r"\[.*\]", raw, re.DOTALL)
    if match:
        cleaned = match.group(0)
    else:
        cleaned = raw  # fallback if nothing found

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"❌ Failed to parse Ollama JSON: {e}\nRAW:\n{raw[:500]}")
