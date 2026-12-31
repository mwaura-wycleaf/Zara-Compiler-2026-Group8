# Week 1 Progress (Group 8)

**Topic:** Overview of Compilers and Symbol Table

## Summary

The group set up the repository and project structure, agreed the basic
syntax of Zara (declarations and expressions), and worked on the symbol table
and its sample program.

## Work by member

### Member 1: (Name)
- (symbol table work: to be filled in by Member 1)

### Member 2: Masaku John Wambua
- Drafted `docs/grammar.md`: notation, token definitions, declaration rules
  (including Array and Stack syntax) and the expression grammar with
  precedence and associativity.
- Recorded the design decisions made so far (section 6 of the grammar).
- Listed what is still missing from the grammar (statements, functions,
  classes, calls, indexing, stack operations).
- Branch: `feature/week1-grammar` | PR: (link)

### Member 3: (Name)
- (to be filled in by Member 3)

### Member 4: (Name)
- (to be filled in by Member 4)

### Member 5: (Name)
- (to be filled in by Member 5)

## Decisions made

- Array and Stack declarations use `array int nums[10];` and `stack float s;`
  because `<` and `>` are also operators, so generic syntax would clash.
- Symbol table stores type information only, not values.
- Extensions to the brief: `+`, `<` and unary `-`.

## Problems and open questions

- Syntax for stack operations (`push`, `pop`) is not yet decided.
- Function calls, array indexing and member access are not yet in the grammar.

## Plan for next week

- Lexer built from section 3 of `docs/grammar.md` (Member 2).
- Statements and blocks added to the grammar.