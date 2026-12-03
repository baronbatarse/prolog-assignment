
from itertools import count


class KnowledgeBase:
    def __init__(self):
        self.facts = []
        self.rules = []

    def add_fact(self, fact):
        self.facts.append(fact)

    def add_rule(self, conclusion, premises):
        self.rules.append((conclusion, premises))


def is_variable(term):
    return isinstance(term, str) and term.startswith("?")


def walk(term, substitution):
    while is_variable(term) and term in substitution:
        new_term = substitution[term]
        if new_term == term:
            break
        term = new_term
    return term


def substitute(expression, substitution):
    return tuple(walk(term, substitution) for term in expression)


def unify(pattern, fact, substitution=None):
    if substitution is None:
        substitution = {}

    substitution = substitution.copy()

    if len(pattern) != len(fact):
        return None

    for p, f in zip(pattern, fact):
        p = walk(p, substitution)
        f = walk(f, substitution)

        if p == f:
            continue

        if is_variable(p):
            substitution[p] = f
        elif is_variable(f):
            substitution[f] = p
        else:
            return None

    return substitution


def standardize_rule(conclusion, premises, rule_id):
    variables = {}

    def rename(expression):
        renamed = []

        for term in expression:
            if is_variable(term):
                if term not in variables:
                    variables[term] = f"{term}_{rule_id}"
                renamed.append(variables[term])
            else:
                renamed.append(term)

        return tuple(renamed)

    return rename(conclusion), [rename(p) for p in premises]


def prove(kb, goal, substitution=None, depth=0,
          counter=None, trace=None):

    if substitution is None:
        substitution = {}

    if counter is None:
        counter = count()

    if trace is None:
        trace = []

    if depth > 50:
        return

    goal = substitute(goal, substitution)

    # First, check known facts
    for fact in kb.facts:
        result = unify(goal, fact, substitution)

        if result is not None:
            fact_used = substitute(fact, result)

            yield result, trace + [
                f"FACT: {fact_used}"
            ]

    # Next, attempt to prove the goal using rules
    for conclusion, premises in kb.rules:

        rule_id = next(counter)

        fresh_conclusion, fresh_premises = standardize_rule(
            conclusion, premises, rule_id
        )

        result = unify(goal, fresh_conclusion, substitution)

        if result is None:
            continue

        substitutions = [(result, trace)]

        # Prove every premise of the rule
        for premise in fresh_premises:

            new_substitutions = []

            for current, current_trace in substitutions:

                updated_goal = substitute(premise, current)

                for answer, new_trace in prove(
                    kb,
                    updated_goal,
                    current,
                    depth + 1,
                    counter,
                    current_trace
                ):
                    new_substitutions.append(
                        (answer, new_trace)
                    )

            substitutions = new_substitutions

            if not substitutions:
                break

        # Record the successful rule application
        for answer, new_trace in substitutions:

            derived = substitute(fresh_conclusion, answer)

            rule_trace = (
                f"RULE: {derived} derived using "
                f"{conclusion} :- {premises}"
            )

            yield answer, new_trace + [rule_trace]


def backward_chain_with_trace(kb, goal):
    result = next(prove(kb, goal), None)

    if result is None:
        return False, []

    substitution, trace = result

    return True, trace


def backward_chain(kb, goal):
    result, _ = backward_chain_with_trace(kb, goal)
    return result


# --------------------------------
# CREATE KNOWLEDGE BASE
# --------------------------------

kb = KnowledgeBase()

# 13 facts
facts = [
    ("parent", "john", "mary"),
    ("parent", "john", "david"),
    ("parent", "mary", "alice"),
    ("parent", "mary", "bob"),
    ("parent", "david", "charlie"),
    ("parent", "david", "emma"),

    ("male", "john"),
    ("male", "david"),
    ("male", "bob"),
    ("male", "charlie"),

    ("female", "mary"),
    ("female", "alice"),
    ("female", "emma")
]

for fact in facts:
    kb.add_fact(fact)


# 9 rules

# 1. Grandparent
kb.add_rule(
    ("grandparent", "?x", "?y"),
    [
        ("parent", "?x", "?z"),
        ("parent", "?z", "?y")
    ]
)

# 2. Sibling
kb.add_rule(
    ("sibling", "?x", "?y"),
    [
        ("parent", "?z", "?x"),
        ("parent", "?z", "?y")
    ]
)

# 3. Mother
kb.add_rule(
    ("mother", "?x", "?y"),
    [
        ("parent", "?x", "?y"),
        ("female", "?x")
    ]
)

# 4. Father
kb.add_rule(
    ("father", "?x", "?y"),
    [
        ("parent", "?x", "?y"),
        ("male", "?x")
    ]
)

# 5. Direct ancestor
kb.add_rule(
    ("ancestor", "?x", "?y"),
    [
        ("parent", "?x", "?y")
    ]
)

# 6. Recursive ancestor
kb.add_rule(
    ("ancestor", "?x", "?y"),
    [
        ("parent", "?x", "?z"),
        ("ancestor", "?z", "?y")
    ]
)

# 7. Descendant
kb.add_rule(
    ("descendant", "?x", "?y"),
    [
        ("ancestor", "?y", "?x")
    ]
)

# 8. Grandmother
kb.add_rule(
    ("grandmother", "?x", "?y"),
    [
        ("grandparent", "?x", "?y"),
        ("female", "?x")
    ]
)

# 9. Grandfather
kb.add_rule(
    ("grandfather", "?x", "?y"),
    [
        ("grandparent", "?x", "?y"),
        ("male", "?x")
    ]
)


# --------------------------------
# RUN TESTS
# --------------------------------

def run_tests():

    tests = [
        (("parent", "john", "mary"), True),
        (("grandparent", "john", "alice"), True),
        (("ancestor", "john", "charlie"), True),
        (("ancestor", "john", "alice"), True),
        (("mother", "mary", "alice"), True),
        (("father", "john", "david"), True),
        (("sibling", "alice", "bob"), True),
        (("parent", "alice", "john"), False),
        (("grandparent", "mary", "john"), False),
        (("ancestor", "alice", "john"), False)
    ]

    print("\nBACKWARD CHAINING TEST RESULTS\n")

    passed = 0

    for query, expected in tests:

        result = backward_chain(kb, query)

        if result == expected:
            print(f"PASS: {query} -> {result}")
            passed += 1
        else:
            print(
                f"FAIL: {query} -> {result} "
                f"(Expected {expected})"
            )

    print(f"\nResults: {passed}/{len(tests)} tests passed")


def main():

    run_tests()

    query = ("ancestor", "john", "charlie")

    result, trace = backward_chain_with_trace(kb, query)

    print("\nINFERENCE TRACE")
    print("Query:", query)

    for step in trace:
        print(step)

    print("\nFinal Answer:", "TRUE" if result else "FALSE")


if __name__ == "__main__":
    main()
