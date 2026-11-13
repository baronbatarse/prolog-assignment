import janus_swi as janus

# Load the Prolog knowledge base
janus.consult("family.pl")

# Run basic queries
queries = [
    "parent(john, mary)",
    "grandparent(john, alice)",
    "sibling(alice, bob)",
    "mother(mary, alice)"
]

print("Family Knowledge Base Queries:")

for query in queries:
    result = janus.query_once(query)
    print(query, "->", result["truth"])

# Find all of John's grandchildren
print("\nJohn's grandchildren:")

with janus.query("grandparent(john, X)") as results:
    for answer in results:
        print(answer["X"])

