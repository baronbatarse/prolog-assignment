from pyDatalog import pyDatalog

# Create Datalog terms
pyDatalog.create_terms('X, Y, Z, parent, ancestor')

# Add family facts
+parent('john', 'mary')
+parent('mary', 'alice')
+parent('john', 'bob')

# Define Datalog rules

# A parent is a direct ancestor
ancestor(X, Y) <= parent(X, Y)

# Recursive rule for indirect ancestors
ancestor(X, Y) <= (parent(X, Z) & ancestor(Z, Y))

# Find all of John's descendants
print("Who are John's descendants?")
print(ancestor('john', Y))

# Check whether Alice is John's descendant
result = ancestor('john', 'alice')

print("\nIs Alice John's descendant?")
print("Yes" if result else "No")
