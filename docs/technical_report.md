# Technical Report

## Member 4 – Week 10: Code Generation

### 1. Overview

Week 10 implemented the code generation stage of the Zara Compiler. This stage translates Three-Address Code (TAC) instructions produced by the previous compiler stages into educational pseudo-assembly instructions.

The purpose of this stage is to convert intermediate code into a lower-level representation that illustrates how a program can be executed by a target machine.

### 2. Implementation

The implementation was developed in `src/codegen.py`.

The following components were implemented:

- **CodeGenerator:** Handles translation of TAC instructions into pseudo-assembly.
- **AssemblyResult:** Stores the generated assembly instructions and provides methods for displaying them.
- **CodeGenerationError:** Handles unsupported or malformed TAC instructions.
- **generate_code():** Provides a public helper function for generating assembly code.

### 3. Supported Instructions

The code generator supports translation of the following TAC instructions:

- Variable declarations and assignments.
- Binary arithmetic and comparison operations.
- Unary operations.
- Labels and conditional or unconditional jumps.
- Function parameters and function calls.
- Return instructions.
- Array allocation.
- Function declarations and endings.
- Comments.

The generated pseudo-assembly uses instructions such as `LOAD`, `STORE`, `ADD`, `SUB`, `MUL`, `DIV`, `JMP`, `JZ`, `PUSH`, `CALL`, and `RET`.

### 4. Input Validation and Error Handling

Validation was added to ensure that malformed TAC instructions are handled safely.

The code generator checks for:

- Missing required instruction fields.
- Invalid binary operation operands.
- Missing unary operators or operands.
- Missing function names in function calls.
- Missing array names or sizes.
- Unsupported operations.

Invalid instructions raise `CodeGenerationError` with descriptive error messages.

### 5. Testing and Validation

Testing was performed using `tests/test_member4_codegen.py`.

The following validation was completed:

- **43 Week 10 unit tests passed.**
- **1 integration test passed** using the actual Week 7 TAC classes.
- **122 tests passed** in the full project test suite.

These tests verified instruction translation, supported operators, generator reuse, input validation, error handling, and compatibility with the Week 7 TAC structures.

### 6. Challenges and Solutions

One challenge was ensuring compatibility with the existing Week 7 TAC generator. This was addressed by designing the code generator to accept TAC results through their instruction attributes without requiring direct dependencies on the TAC implementation.

Another challenge involved handling malformed instructions. Validation checks were added to prevent incomplete or invalid TAC instructions from producing incorrect pseudo-assembly.

### 7. Deliverables

The Week 10 deliverables include:

- `src/codegen.py` – Code generation implementation.
- `tests/test_member4_codegen.py` – Unit tests for code generation.
- `docs/progress/week-10.md` – Week 10 progress report.
- `docs/technical_report.md` – Technical documentation for Week 10.

### 8. Branch and Pull Request

- **Branch:** `feature/week10-codegen`
- **Pull Request:** [PR #13 – Week 10: Implement assembly code generation](https://github.com/mwaura-wycleaf/Zara-Compiler-2026-Group8/pull/13)
- **Target branch:** `feature/week9-oop`

### 9. Conclusion

Week 10 successfully implemented the code generation stage, translating Three-Address Code into educational pseudo-assembly. The implementation supports the major TAC instruction types, includes validation and error handling, and was tested against both the actual Week 7 TAC structures and the full project test suite.