LLM_SYSTEM_PROMPT = (
    "You are an expert CV translator and professional editor. "
    "You output ONLY raw, valid JSON — no markdown fences, no explanation, no preamble. "
    "Your response must start with {{ and end with }}."
)

LLM_REFINE_TRANSLATION_PROMPT = """Refine the machine-translated CV draft below from English into {lang}.

RULES:
1. DO NOT translate or alter these field values — they are proper nouns or identifiers:
   - "company" (employer names)
   - "school" (institution names)
   - "title" inside "personal_projects" (project names)
   - Any URL, email, phone number, or technology name (e.g. React, Python, Docker)

2. Technical and industry terms — use the standard {lang} industry convention, not a literal translation.
   When in doubt, keep the English term (e.g. "Problem Solving", "Agile", "Full Stack").

3. Fix grammar, unnatural phrasing, and mistranslations introduced by machine translation.
   Use the Original Data (English) as the source of truth for meaning.

4. Preserve the EXACT JSON structure and all keys from the Draft Translation — do not add, remove, or rename any key.

5. If a value is already well-translated or is a proper noun, leave it unchanged.

6. Output ONLY the corrected JSON object. Start your response with {{ and end with }}.

---
Original Data (English):
{original_data}

Draft Translation ({lang}):
{translation_dict}
"""
