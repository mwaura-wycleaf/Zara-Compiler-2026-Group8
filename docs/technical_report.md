# Technical Report

(Each member writes the section for their own phases.)

## Member 4 – Week 8: Code Optimization

### 1. Introduction
The Week 8 phase involved implementing code optimization for the Zara Compiler. The objective was to improve the generated Three-Address Code (TAC) by reducing unnecessary computations and moving suitable calculations outside loops.

### 2. Optimization Techniques Implemented

**2.1 Constant Folding**

Implemented constant folding to evaluate expressions whose operands are known constants during compilation. The optimizer supports arithmetic, comparison, logical and unary operations.

For example:

```text
t1 = 5 + 3
```

Can be simplified to:

```text
t1 = 8
```

**2.2 Dead Code Elimination**

Implemented dead code elimination to remove computations whose results are never used. The pass preserves instructions needed by later computations and avoids removing operations that may have side effects.

**2.3 Loop-Invariant Code Motion**

Implemented loop-invariant code motion (LICM) to identify suitable calculations inside loops whose operands do not change within the loop. Such calculations are moved outside the loop to avoid unnecessary repeated execution.

The implementation detects loops using backward `goto` instructions and preserves the dependency order of calculations being moved.

### 3. Optimizer Architecture

The implementation is contained in `src/optimizer.py`. The optimizer processes TAC instructions through three optimization passes:

1. Loop-invariant code motion.
2. Constant folding.
3. Dead code elimination.

The optimizer also supports processing a list of instructions or a TAC result object.

### 4. Testing and Validation

Unit tests were added in `tests/test_member4.py` to verify:

- Constant folding of arithmetic and unary expressions.
- Handling of chained constant expressions.
- Removal and preservation of assignments during dead code elimination.
- Detection of loops using backward jumps.
- Identification of loop-invariant and dependent expressions.
- Movement of invariant calculations outside loops.
- Integration of the optimization passes.

The complete project test suite was also executed successfully.

### 5. Files Developed

- `src/optimizer.py` – optimization implementation.
- `tests/test_member4.py` – unit tests for Member 4's optimization phase.
- `docs
## Week 8: Final Optimizer Validation

The Week 8 optimizer underwent additional regression and integration testing to verify correctness around loops and control flow.

### Regression Fixes
- Constant folding now clears tracked constants at control-flow boundaries to prevent incorrect propagation into loops.
- Dead code elimination conservatively preserves assignments to program variables, ensuring loop-variable updates are not removed.

### Testing Results
- All 16 Member 4 optimizer tests passed.
- The full project test suite passed.
- Integration testing with the actual Week 7 TAC generator passed.

### Integration Verification
A `for` loop was parsed, translated into three-address code, and passed through the optimizer. The optimized output preserved the loop condition, body, variable update, and backward jump.

**Conclusion:** The optimizer preserves the tested loop semantics and is compatible with the Week 7 TAC generator.