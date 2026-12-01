"""
A small LINC-style adapter for the Task 4 family knowledge base.

Pipeline:
1. An LLM translates a natural-language question into a restricted Prolog goal.
2. The goal is validated against an allowlist.
3. SWI-Prolog (through Janus) performs the actual logical inference.

This is an educational adaptation of LINC, not a reproduction of the paper's
full benchmark/evaluation framework.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

import janus_swi as janus

KB_PATH = Path(__file__).with_name("family.pl")

# Only these predicates from the Task 4 family KB may be queried.
ALLOWED_PREDICATES = {"parent", "grandparent", "sibling", "mother"}
ATOM_OR_VARIABLE = re.compile(r"^(?:[a-z][a-z0-9_]*|[A-Z][A-Za-z0-9_]*)$")


def validate_prolog_goal(goal: str) -> str:
    """Allow exactly one two-argument family predicate; reject all other syntax."""
    match = re.fullmatch(
        r"\s*([a-z][a-z0-9_]*)\s*\(\s*([^(),\s]+)\s*,\s*([^(),\s]+)\s*\)\s*\.?\s*",
        goal,
    )
    if not match:
        raise ValueError(
            "The translated query must be one simple two-argument predicate, "
            "such as grandparent(john, X)."
        )

    predicate, arg1, arg2 = match.groups()
    if predicate not in ALLOWED_PREDICATES:
        raise ValueError(f"Predicate '{predicate}' is not allowed.")

    if not ATOM_OR_VARIABLE.fullmatch(arg1) or not ATOM_OR_VARIABLE.fullmatch(arg2):
        raise ValueError("Arguments must be simple lowercase atoms or Prolog variables.")

    return f"{predicate}({arg1}, {arg2})"


def translate_question(question: str) -> str:
    """Use an LLM as LINC's semantic-parser stage: natural language -> Prolog."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Set it in your terminal, or use --direct "
            "to test the Prolog reasoning stage without an LLM."
        )

    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    prompt = """
Translate the user's family-relationship question into exactly one Prolog goal.
Return JSON only, with this shape: {"query": "predicate(argument, argument)"}.

Allowed predicates and meanings:
- parent(X,Y): X is a parent of Y
- grandparent(X,Y): X is a grandparent of Y
- sibling(X,Y): X and Y are siblings
- mother(X,Y): X is the mother of Y

Use lowercase names for people and uppercase variables for unknown answers.
Examples:
"Is John Mary's parent?" -> {"query":"parent(john, mary)"}
"Who are John's grandchildren?" -> {"query":"grandparent(john, X)"}
"Are Alice and Bob siblings?" -> {"query":"sibling(alice, bob)"}

Do not invent facts. Do not output explanations, multiple goals, conjunctions,
negation, rules, directives, or any predicate not listed above.
"""
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": question},
        ],
        temperature=0,
    )
    payload = json.loads(response.choices[0].message.content)
    if "query" not in payload or not isinstance(payload["query"], str):
        raise ValueError("The language model did not return a valid query field.")
    return validate_prolog_goal(payload["query"])


def run_prolog(goal: str):
    """Execute the validated goal against family.pl and return all solutions."""
    safe_goal = validate_prolog_goal(goal)
    with janus.query(safe_goal) as result_iterator:
        return list(result_iterator)


def display_results(goal: str, answers):
    has_variable = bool(re.search(r"\b[A-Z][A-Za-z0-9_]*\b", goal))
    if not answers:
        print("Result: NOT PROVEN by the knowledge base.")
        print("(This means no proof was found; it does not necessarily prove the opposite.)")
        return

    if not has_variable:
        print("Result: TRUE — the knowledge base proves this statement.")
        return

    print("Result: PROVEN. Solutions:")
    for answer in answers:
        cleaned = {key: value for key, value in answer.items() if key != "truth"}
        print("  " + ", ".join(f"{key} = {value}" for key, value in cleaned.items()))


def self_test():
    """Run the same core checks used with the Task 4 family KB."""
    tests = [
        ("parent(john, mary)", True),
        ("grandparent(john, alice)", True),
        ("sibling(alice, bob)", True),
        ("mother(mary, alice)", True),
    ]

    print("Running Task 4 knowledge-base checks...")
    failures = 0
    for goal, expected in tests:
        answers = run_prolog(goal)
        passed = bool(answers) == expected
        print(f"{'PASS' if passed else 'FAIL'}: {goal}")
        failures += not passed

    grandchildren = run_prolog("grandparent(john, X)")
    names = sorted(str(answer.get("X")) for answer in grandchildren)
    print("John's grandchildren returned by Prolog:", ", ".join(names))

    if failures:
        print(f"{failures} test(s) failed.")
        return 1
    print("All ground-query checks passed.")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="LINC-style natural-language reasoning over family.pl"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--self-test", action="store_true",
                       help="run predefined Task 4 knowledge-base checks")
    group.add_argument("--direct", metavar="PROLOG_GOAL",
                       help="run a Prolog goal directly, without an LLM")
    parser.add_argument("question", nargs="?",
                        help="natural-language family-relationship question")
    args = parser.parse_args()

    if not KB_PATH.exists():
        print(f"Could not find {KB_PATH}. Copy your Task 4 family.pl beside this script.")
        return 2

    janus.consult(str(KB_PATH))

    try:
        if args.self_test:
            return self_test()
        if args.direct:
            goal = validate_prolog_goal(args.direct)
        elif args.question:
            goal = translate_question(args.question)
            print("LLM translation:", goal)
        else:
            parser.print_help()
            return 0

        display_results(goal, run_prolog(goal))
        return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
