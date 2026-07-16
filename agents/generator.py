import re
from pydantic import ValidationError
from schemas.mcq_model import MCQ
from core.llm_client import call_llm

MAX_RETRIES = 5


def parse_mcq(text: str, domain: str, difficulty: str, level: str):
    """
    Parse LLM response into MCQ dictionary.
    Expected format:

    QUESTION:
    ...

    OPTIONS:
    A. ...
    B. ...
    C. ...
    D. ...

    ANSWER:
    A

    EXPLANATION:
    ...
    """

    try:
        question_match = re.search(
            r"QUESTION:\s*(.*?)\n\s*OPTIONS:",
            text,
            re.DOTALL | re.IGNORECASE,
        )

        options_match = re.search(
            r"OPTIONS:\s*(.*?)\n\s*ANSWER:",
            text,
            re.DOTALL | re.IGNORECASE,
        )

        answer_match = re.search(
            r"ANSWER:\s*([A-D])",
            text,
            re.IGNORECASE,
        )

        explanation_match = re.search(
            r"EXPLANATION:\s*(.*)",
            text,
            re.DOTALL | re.IGNORECASE,
        )

        if not (
            question_match
            and options_match
            and answer_match
            and explanation_match
        ):
            print("\n❌ Regex parsing failed.")
            return None

        question = question_match.group(1).strip()
        options_block = options_match.group(1).strip()
        answer = answer_match.group(1).upper().strip()
        explanation = explanation_match.group(1).strip()

        options = {}

        for line in options_block.splitlines():

            line = line.strip()

            m = re.match(r"([A-D])\.\s*(.*)", line)

            if m:
                options[m.group(1)] = m.group(2).strip()

        if len(options) != 4:
            print("❌ Expected 4 options but got", len(options))
            print(options)
            return None

        parsed = {
            "question_id": "auto-generated",
            "domain": domain,
            "difficulty": difficulty,
            "level": level,
            "question": question,
            "options": options,
            "correct_option": answer,
            "explanation": explanation,
            "sample_input": None,
            "sample_output": None,
        }

        return parsed

    except Exception as e:
        print("\n❌ Parse Exception")
        print(e)
        print(text)
        return None


def generate_mcq(
    domain: str,
    difficulty: str,
    level: str,
    avoid_questions=None,
):

    if avoid_questions is None:
        avoid_questions = []

    for attempt in range(MAX_RETRIES):

        messages = [
            {
                "role": "system",
                "content": """
You are a senior technical interviewer.

Generate ONE technically correct MCQ.

Rules:

1. Exactly one question.
2. Exactly four options.
3. Only one correct answer.
4. Explanation must match answer.
5. Do not use Markdown.
6. Output ONLY in requested format.
7. Avoid duplicate questions.
""",
            },
            {
                "role": "user",
                "content": f"""
Generate one interview MCQ.

Domain:
{domain}

Difficulty:
{difficulty}

Candidate Level:
{level}

Avoid these questions:

{avoid_questions}

Return EXACTLY this format:

QUESTION:
<Question>

OPTIONS:
A. ...
B. ...
C. ...
D. ...

ANSWER:
A

EXPLANATION:
<Explanation>
""",
            },
        ]

        try:
            raw = call_llm(messages, temperature=0)

        except Exception as e:
            print("\n❌ LLM Error")
            print(e)
            continue

        print("\n" + "=" * 80)
        print(f"LLM Attempt {attempt + 1}")
        print("=" * 80)
        print(raw)

        parsed = parse_mcq(
            raw,
            domain,
            difficulty,
            level,
        )

        print("\nParsed Output")
        print("-" * 80)
        print(parsed)

        if parsed is None:
            print("❌ Failed to parse MCQ")
            continue

        try:

            mcq = MCQ(**parsed)

            print("\n✅ MCQ Validation Successful")
            print("-" * 80)
            print(mcq)

            return mcq.model_dump()

        except ValidationError as e:

            print("\n❌ Pydantic Validation Error")
            print("-" * 80)
            print(e)

            continue

        except Exception as e:

            print("\n❌ Unknown Error")
            print("-" * 80)
            print(e)

            continue

    print("\n❌ Failed to generate valid MCQ after all retries.")
    return None