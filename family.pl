% Facts
parent(john, mary).
parent(john, david).
parent(mary, alice).
parent(mary, bob).
parent(david, charlie).
parent(david, emma).

male(john).
male(david).
male(bob).
male(charlie).

female(mary).
female(alice).
female(emma).

% Rules
grandparent(X, Y) :-
    parent(X, Z),
    parent(Z, Y).

sibling(X, Y) :-
    parent(Z, X),
    parent(Z, Y),
    X \= Y.

mother(X, Y) :-
    parent(X, Y),
    female(X).
