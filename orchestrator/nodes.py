from agents.generator import generate_mcq
from agents.validator import validate_mcq


def generate_node(state):
    """
    Generate one MCQ using the current domain and difficulty.
    """

    state.attempts += 1

    index = len(state.collected_questions)

    domain = state.domain_plan[index]
    difficulty = state.difficulty_plan[index]

    print("\n" + "=" * 80)
    print(f"Attempt : {state.attempts}")
    print(f"Generating Question #{index + 1}")
    print(f"Domain      : {domain}")
    print(f"Difficulty  : {difficulty}")
    print("=" * 80)

    previous_questions = [
        q["question"]
        for q in state.collected_questions
    ]

    mcq = generate_mcq(
        domain=domain,
        difficulty=difficulty,
        level="Fresher",
        avoid_questions=previous_questions,
    )

    print("\nGenerated MCQ")
    print("-" * 80)
    print(mcq)
    print("-" * 80)

    state.current_mcq = mcq

    return state


def validate_node(state):
    """
    Validate generated MCQ.
    """

    print("\nValidating MCQ...")

    mcq = state.current_mcq

    if not mcq:
        print("No MCQ generated.")
        state.is_valid = False
        return state

    result = validate_mcq(mcq)

    print("\nValidator Output")
    print("-" * 80)
    print(result)
    print("-" * 80)

    if result.get("status") == "VALID":
        print("Validation Passed")
        state.is_valid = True
    else:
        print("Validation Failed")
        state.is_valid = False

    return state


def store_node(state):
    """
    Store MCQ if valid and not duplicate.
    """

    print("\nStore Node")

    if not state.is_valid:
        print("Question rejected by validator.")
        return state

    question_text = state.current_mcq["question"]

    existing_questions = {
        q["question"]
        for q in state.collected_questions
    }

    if question_text in existing_questions:
        print("Duplicate question detected.")
        return state

    state.collected_questions.append(state.current_mcq)

    print("Question stored successfully.")
    print(f"Collected Questions : {len(state.collected_questions)} / {state.required_count}")

    return state