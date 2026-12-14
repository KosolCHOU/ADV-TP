# TP-01: Clean Code, PEP 8 and Debugging

**Course:** Advanced Programming for Data Science, AMS, Institute of Technology of Cambodia
**Lecturer:** VANN Visal
**Class:** 13 October 2026
**Student:** CHOU Kosol

## 1. Introduction

Clean code is code that is easy to read, understand, test and change. It matters
because programs are usually maintained by several people, and readable,
well-organized code is easier to fix, extend and review. The key idea of the class:
writing code is one thing; writing good code is another.

**Naming conventions in Python**

| Element | Style | Example |
|---|---|---|
| Function, variable, method | snake_case | `calculate_mean()`, `student_name` |
| Class | PascalCase | `StudentRecord` |
| Constant | UPPER_SNAKE_CASE | `MAX_SCORE` |
| Module, package | lowercase | `statistics.py`, `data_processing` |

A module is one Python file; a package is a folder that groups related modules,
for example `data_processing/cleaning.py` and `data_processing/statistics.py`.

## 2. Clean code, PEP 8 and debugging

**Four clean-code principles**

1. **Meaningful names:** `profit = total_revenue - total_cost` instead of `z = x - y`.
2. **Small functions:** each function does one job, for example `calculate_average()`
   computes and `display_result()` prints.
3. **No hardcoded values:** give them a name as a constant.

   ```python
   TAX_RATE = 0.10
   final_price = price * (1 + TAX_RATE)  # instead of price * 1.1
   ```

4. **Documentation:** comments explain *why*; docstrings describe what a function,
   class or module does.

**PEP 8** (Python Enhancement Proposal 8) is the official style guide for Python code.
Its main rules:

- 4 spaces per indentation level
- lines of at most 79 characters (72 for comments and docstrings)
- imports in three groups: standard library, third-party libraries, local modules
- spaces around operators and after commas: `def calculate(x, y):`, not `def calculate(x,y):`

**Debugging** is finding, analyzing and fixing errors. There are three kinds:

- **syntax errors:** the code is not valid Python
- **runtime errors:** the program stops while running, e.g. `ZeroDivisionError`
- **logical errors:** the program runs but gives wrong results

Ways to debug:

- `print()` the values of variables to follow the program
- use a debugger (VS Code, or `pdb.set_trace()`) to run the code step by step
- read the error message: the error type, the line number, the operation and the
  variables involved, then fix and test again
- test small parts before combining them, e.g. `assert calculate_mean([10, 20, 30]) == 20`
- use the `logging` module, which records messages with levels (DEBUG, INFO, WARNING, ERROR)

## 3. Tools that help code follow PEP 8

| Tool | Linting | Formatting | Command |
|---|---|---|---|
| pycodestyle | Yes | No | `pycodestyle main.py` |
| Flake8 | Yes | No | `flake8 main.py` |
| Black | No | Yes | `black main.py` |
| Ruff | Yes | Yes | `ruff check .` and `ruff format .` |

Linters report style problems and possible errors; autoformatters rewrite the code
in a consistent style. Ruff does both and is fast, so it is the recommended choice.

A simple workflow: write the code, run `ruff check .`, fix the problems, run
`ruff format .`, run `ruff check .` again, then test the program.

## 4. References

- PEP 8 – Style Guide for Python Code: https://peps.python.org/pep-0008/
- Python documentation: https://docs.python.org/3/
- pycodestyle documentation: https://pycodestyle.pycqa.org/
- Black documentation: https://black.readthedocs.io/
- Ruff documentation: https://docs.astral.sh/ruff/
