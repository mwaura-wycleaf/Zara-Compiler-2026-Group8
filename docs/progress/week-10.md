# Week 10 Progress Report – Code Generation

**Project:** Zara Compiler  
**Group:** 8  
**Contributor:** Member 4  
**Week:** 10  
**Date:** 2 January 2027  
**Branch:** `feature/week10-codegen`  
**Pull Request:** [PR #13](https://github.com/mwaura-wycleaf/Zara-Compiler-2026-Group8/pull/13)

## 1. Overview

Week 10 focused on implementing the code-generation stage of the Zara Compiler. The objective was to translate Three-Address Code (TAC) instructions into educational pseudo-assembly instructions.

## 2. Work Completed

Implemented `src/codegen.py`, including:

- A code-generation framework through the `CodeGenerator` class.
- An `AssemblyResult` class for storing and presenting generated instructions.
- Translation of variable declarations and assignments.
- Translation of binary and unary operations.
- Generation of labels and conditional and unconditional jumps.
- Translation of function calls, parameters and return instructions.
- Support for arrays and function boundaries.
- Validation of malformed TAC instructions and missing operands.
- A public `generate_code()` helper function.

## 3. Testing and Validation

Created `tests/test_member4_codegen.py` to verify the implementation.

Testing results:

| Test category | Result |
|---|---|
| Week 10 code-generation tests | 43 passed |
| Integration test using actual Week 7 TAC classes | 1 passed |
| Full project test suite | 122 passed |

The integration test confirmed that the code generator can accept the actual Week 7 `TACInstruction` and `TACResult` structures.

## 4. Challenges and Solutions

One important consideration was ensuring compatibility with the actual Week 7 TAC structures. This was addressed through integration testing.

Additional validation was implemented to handle malformed instructions, missing operands, invalid function names and incomplete array instructions.

## 5. Deliverables

- `src/codegen.py`
- `tests/test_member4_codegen.py`
- Week 10 implementation commits on `feature/week10-codegen`
- Pull Request #13 submitted for review.

## 6. Conclusion

The Week 10 code-generation implementation and its tests have been completed. The implementation successfully translates supported TAC instructions into pseudo-assembly and has passed the recorded unit, integration and full-project tests.

The work has been submitted through Pull Request #13 for project-owner review.