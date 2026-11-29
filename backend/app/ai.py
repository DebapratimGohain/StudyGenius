import json
from google import genai
from google.genai import types
from .config import GEMINI_API_KEY, GEMINI_MODEL
from .extract import split_text

SYSTEM_INSTRUCTION = (
    "You are StudyGenius, a careful educational assistant. "
    "For source-based claims, use only the supplied study material. "
    "If information is absent, say so. Be clear, student-friendly, and accurate. "
    "Never fabricate facts, quotations, page references, or formulas."
)

_client = None

def get_client():
    global _client
    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add your Google AI Studio API key to backend/.env."
        )
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client

def ask(prompt, max_tokens=1400, json_mode=False):
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        temperature=0.3,
        max_output_tokens=max_tokens,
        response_mime_type="application/json" if json_mode else "text/plain",
    )
    response = get_client().models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=config,
    )
    result = response.text
    if not result:
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return result

def context(text, max_chunks=5):
    return "\n\n".join(split_text(text)[:max_chunks])

def notes(text):
    return ask(
        "Create structured notes with a title, topic headings, definitions, key concepts, "
        "formulas only if present, and quick revision points. Preserve source terminology; "
        "do not invent facts.\n\nSOURCE:\n" + context(text), 1800
    )

def summary(text):
    return ask(
        "Summarize this lecture material. Include overview, key concepts, important details, "
        "revision points, and any missing/unclear information. Stay faithful to the source. "
        "\n\nSOURCE:\n" + context(text), 1400
    )


def quiz(text, count, difficulty):
    prompt = (
        f"Create exactly {count} {difficulty} multiple-choice questions "
        "using only the supplied study material. "
        "Each question must have exactly four options. "
        "answer_index must be an integer from 0 to 3. "
        "Provide one clearly correct answer and a short explanation. "
        "Do not invent facts.\n\nSOURCE:\n"
        + context(text, max_chunks=3)
    )

    schema = {
        "type": "OBJECT",
        "properties": {
            "questions": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "question": {"type": "STRING"},
                        "options": {
                            "type": "ARRAY",
                            "items": {"type": "STRING"}
                        },
                        "answer_index": {"type": "INTEGER"},
                        "explanation": {"type": "STRING"},
                        "source_hint": {"type": "STRING"}
                    },
                    "required": [
                        "question",
                        "options",
                        "answer_index",
                        "explanation",
                        "source_hint"
                    ]
                }
            }
        },
        "required": ["questions"]
    }

    try:
        response = get_client().models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.2,
                max_output_tokens=4096,
                response_mime_type="application/json",
                response_schema=schema
            )
        )

        raw = response.text

        if not raw:
            raise ValueError("Gemini returned an empty response.")

        data = json.loads(raw)
        questions = data.get("questions", [])

        valid = []

        for q in questions:
            if not isinstance(q, dict):
                continue

            options = q.get("options")
            answer_index = q.get("answer_index")

            if (
                isinstance(q.get("question"), str)
                and isinstance(options, list)
                and len(options) == 4
                and all(isinstance(option, str) for option in options)
                and isinstance(answer_index, int)
                and not isinstance(answer_index, bool)
                and 0 <= answer_index <= 3
                and isinstance(q.get("explanation"), str)
                and isinstance(q.get("source_hint"), str)
            ):
                valid.append(q)

        if len(valid) < count:
            raise ValueError(
                f"Only {len(valid)} valid questions were generated; "
                f"{count} were requested. Please try again."
            )

        return {"questions": valid[:count]}

    except Exception as e:
        raise RuntimeError(
            "Quiz generation failed. Please try again with shorter study material. "
            + str(e)
        )

def flashcards(text):
    prompt = (
        'Create 8-12 revision flashcards. Return a JSON object matching this schema: '
        '{"cards":[{"front":"question or term","back":"concise answer"}]}. '
        "Do not invent facts.\n\nSOURCE:\n" + context(text)
    )
    raw = ask(prompt, 1600, json_mode=True).strip()
    try:
        cards = json.loads(raw).get("cards", [])
        clean = [c for c in cards if c.get("front") and c.get("back")]
        if not clean:
            raise ValueError("No flashcards returned")
        return {"cards": clean[:12]}
    except Exception as e:
        raise RuntimeError("Gemini did not return valid flashcards. Please try again. " + str(e))

def chat(text, question):
    prompt = (
        "Answer the student's question using the material. If the material does not contain "
        "the answer, say so and distinguish general explanation from source-supported content. "
        "Mention page markers when possible.\n\nQUESTION:\n" + question
        + "\n\nSTUDY MATERIAL:\n" + context(text, 8)
    )
    return ask(prompt, 1200)
