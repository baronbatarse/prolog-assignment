
from itertools import count


class KnowledgeBase:
    def __init__(self):
        self.facts = []
        self.rules = []

    def add_fact(self, fact):
        self.facts.append(fact)

    def add_rule(self, conclusion, premises):
        self.rules.append((conclusion, premises))


# Check whether a term is a variable
def is_variable(term):
    return isinstance(term, str) and term.startswith("?")


# Follow variable assignments until a final value is found
def walk(term, substitution):
    while is_variable(term) and term in substitution:
        new_term = substitution[term]
        if new_term == term:
            break
        term = new_term
    return term


def substitute(expression, substitution):
    return tuple(walk(term, substitution) for term in expression)


# Unify two expressions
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


# Give every rule application fresh variable names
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


# Generate possible proofs
def prove(kb, goal, substitution=None, depth=0, counter=None):
    if substitution is None:
        substitution = {}

    if counter is None:
        counter = count()

    if depth > 50:
        return

    goal = substitute(goal, substitution)

    # Check known facts
    for fact in kb.facts:
        result = unify(goal, fact, substitution)

        if result is not None:
            yield result

    # Check rules
    for conclusion, premises in kb.rules:
        rule_id = next(counter)

        fresh_conclusion, fresh_premises = standardize_rule(
            conclusion, premises, rule_id
        )

        result = unify(goal, fresh_conclusion, substitution)

        if result is None:
            continue

        substitutions = [result]

        # Every premise must be proven
        for premise in fresh_premises:
            new_substitutions = []

            for current in substitutions:
                updated_goal = substitute(premise, current)

                for answer in prove(
                    kb,
                    updated_goal,
                    current,
                    depth + 1,
                    counter
                ):
                    new_substitutions.append(answer)

            substitutions = new_substitutions

            if not substitutions:
                break

        for answer in substitutions:
            yield answer


# Main backward-chaining function
def backward_chain(kb, goal):
    return next(prove(kb, goal), None) is not None


# --------------------------------
# CREATE KNOWLEDGE BASE
# --------------------------------

kb = KnowledgeBase()

# Facts
kb.add_fact(("parent", "John", "Mary"))
kb.add_fact(("parent", "Mary", "Alice"))
kb.add_fact(("parent", "Mary", "Bob"))
kb.add_fact(("parent", "Alice", "Charlie"))

# Rule 1: Grandparent
kb.add_rule(
    ("grandparent", "?x", "?z"),
    [
        ("parent", "?x", "?y"),
        ("parent", "?y", "?z")
    ]
)

# Rule 2: Direct parent is an ancestor
kb.add_rule(
    ("ancestor", "?x", "?y"),
    [
        ("parent", "?x", "?y")
    ]
)

# Rule 3: Recursive ancestor
kb.add_rule(
    ("ancestor", "?x", "?y"),
    [
        ("parent", "?x", "?z"),
        ("ancestor", "?z", "?y")
    ]
)


# --------------------------------
# RUN TESTS
# --------------------------------

if __name__ == "__main__":

    tests = [
        (("parent", "John", "Mary"), True),
        (("grandparent", "John", "Alice"), True),
        (("ancestor", "John", "Charlie"), True),
        (("ancestor", "John", "Alice"), True),
        (("ancestor", "Mary", "Bob"), True),
        (("parent", "Alice", "John"), False),
        (("grandparent", "Mary", "John"), False),
    ]

    print("\nBACKWARD CHAINING TEST RESULTS\n")

    passed = 0

    for query, expected in tests:
        result = backward_chain(kb, query)

        if result == expected:
            print(f"PASS: {query} -> {result}")
            passed += 1
        else:
            print(f"FAIL: {query} -> {result} (Expected {expected})")

    print(f"\nResults: {passed}/{len(tests)} tests passed")
