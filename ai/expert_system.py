"""A tiny rule-based expert system about common symptoms. A programming example, not medical advice."""

SYMPTOMS = {
    "fever": "Do you have a fever?",
    "cough": "Do you have a cough?",
    "headache": "Do you have a headache?",
    "sore_throat": "Do you have a sore throat?",
    "fatigue": "Do you feel unusually tired?",
    "body_ache": "Do you have body aches?",
}

# A rule applies when every listed symptom has the given answer.
RULES = {
    "Flu": {"fever": True, "cough": True, "headache": True, "body_ache": True},
    "Common cold": {"fever": False, "cough": True, "sore_throat": True, "headache": False},
    "Viral pharyngitis": {"fever": False, "cough": True, "sore_throat": True, "fatigue": True},
    "Migraine": {"fever": False, "cough": False, "headache": True},
    "Throat irritation": {"fever": False, "cough": False, "sore_throat": True, "headache": False},
}


def consult(ask):
    """Asks only what can still matter. Returns (matching rules, answers)."""
    answers = {}

    def possible():
        return [name for name, needs in RULES.items() if all(answers.get(s, value) == value for s, value in needs.items())]

    for symptom, question in SYMPTOMS.items():
        if any(symptom in RULES[name] for name in possible()):
            answers[symptom] = ask(question)
    return possible(), answers


def ask_user(question):
    while True:
        answer = input(f"{question} (yes/no) ").strip().lower()
        if answer in ("yes", "y", "no", "n"):
            return answer.startswith("y")
        print("Please answer yes or no.")


if __name__ == "__main__":
    print("Programming example, not medical advice. See a doctor about real symptoms.")
    names, given = consult(ask_user)
    for name in names:
        reasons = ", ".join(("" if value else "no ") + s.replace("_", " ") for s, value in RULES[name].items())
        print(f"Matches the rule for {name}: {reasons}")
    if not names:
        print("No rule matches these answers.")
