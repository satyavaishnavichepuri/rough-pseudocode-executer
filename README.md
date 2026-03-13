# Robust Natural Pseudocode to Executable Code Translator

**Academic Project — Compiler Construction & Natural Language Processing**

A full compiler pipeline that translates loosely written, misspelled, and informal pseudocode into executable Python 3 code. The system tolerates spelling mistakes, synonyms, informal language, and multiple command variations.

---

## Architecture

```
Input File
    │
    ▼ ─────────────────────────────────────────────────────
  [1] Normalizer          src/preprocessor/normalizer.py
      • Strip comments (#, //)
      • Protect string literals
      • Lowercase
      • Multi-word operator replacement  (greater than → >)
      • Structural phrase rewrite        (put X in Y → ASSIGN Y X)
      • Word-level synonym lookup        (display → PRINT)
      • Fuzzy spell correction           (prnt → PRINT via difflib)
    │
    ▼ ─────────────────────────────────────────────────────
  [2] Lexer               src/lexer/lexer.py
      • Character-level scanner
      • Produces typed Token objects with line + column info
      • Token types: KEYWORD | IDENTIFIER | NUMBER | STRING
                     OPERATOR | BOOLEAN | NEWLINE | EOF
    │
    ▼ ─────────────────────────────────────────────────────
  [3] Parser              src/parser/parser.py
      • Recursive descent, 10-rule grammar
      • Builds Abstract Syntax Tree (AST)
      • Error recovery: synchronises on safe restart tokens
    │
    ▼ ─────────────────────────────────────────────────────
  [4] Semantic Analyzer   src/semantic/analyzer.py
      • Symbol table construction
      • Undefined variable detection
      • Dead-code detection (statements after END)
      • Division-by-zero detection
    │
    ▼ ─────────────────────────────────────────────────────
  [5] Code Generator      src/codegen/generator.py
      • Visitor-based Python 3 emitter
      • Correct indentation for all block structures
      • FOR loops → range()
      • END → sys.exit(0)
    │
    ▼ ─────────────────────────────────────────────────────
  [6] Execution
      • exec() with compile() for clean tracebacks
      • Runtime errors reported with line context
```

---

## Supported Language Features

| Feature | Canonical | Accepted variants |
|---|---|---|
| **Assignment** | `ASSIGN x 5` | `set x to 5`, `put 5 in x`, `store 5 in x`, `let x be 5`, `assign x 5` |
| **Output** | `PRINT x` | `display`, `show`, `output`, `write`, `say`, `echo`, `prnt`, `shwo`, `displya` |
| **Input** | `READ x` | `read`, `get`, `input`, `scan`, `accept`, `ask`, `prompt` |
| **If** | `IF … THEN … ENDIF` | `when … then … fi`, `check … do … endif` |
| **Elif** | `ELIF … THEN` | `elseif`, `else_if` |
| **Else** | `ELSE` | `otherwise`, `othrwise` |
| **While** | `WHILE … ENDWHILE` | `wile`, `whle`, `whilst`, `wend`, `endloop` |
| **For** | `FOR i FROM 1 TO 10` | `fro i frm 1 to 10`, `for i 1 to 10` |
| **Step** | `STEP 2` | `by 2` |
| **End** | `END` | `stop`, `sto`, `terminate`, `trminate`, `finish`, `halt`, `quit`, `bye` |

---

## Fuzzy Spell Correction

Uses `difflib.get_close_matches` (76% similarity threshold) as the primary engine, with automatic upgrade to `rapidfuzz` if installed.

| Input | Corrected to |
|---|---|
| `prnt` | `PRINT` |
| `pritn` | `PRINT` |
| `displya` | `PRINT` |
| `shwo` | `PRINT` |
| `trminate` | `END` |
| `wile` | `WHILE` |
| `asign` | `ASSIGN` |
| `fro` | `FOR` |
| `frm` | `FROM` |

---

## Project Structure

```
pseudocode_translator/
├── main.py                          CLI entry point
├── requirements.txt
├── README.md
│
├── src/
│   ├── preprocessor/
│   │   ├── normalizer.py            NL normalization pipeline
│   │   └── synonym_dict.py          100+ synonym & misspelling mappings
│   ├── lexer/
│   │   ├── lexer.py                 Character-level tokenizer
│   │   └── tokens.py                Token type enum + Token dataclass
│   ├── parser/
│   │   ├── parser.py                Recursive descent parser
│   │   └── ast_nodes.py             AST node dataclasses (10 types)
│   ├── semantic/
│   │   └── analyzer.py              Semantic analysis + symbol table
│   ├── codegen/
│   │   └── generator.py             Python 3 code emitter
│   └── utils/
│       ├── error_handler.py         Diagnostics with line reporting
│       └── ast_visualizer.py        Unicode tree renderer
│
├── examples/
│   ├── hello_world.txt
│   ├── fibonacci.txt
│   ├── grade_classifier.txt
│   ├── synonyms_demo.txt
│   ├── while_loop.txt
│   ├── nested_loops.txt
│   └── informal_style.txt
│
└── tests/
    └── test_suite.py                50+ automated tests
```

---

## Installation

```bash
# Clone / unzip the project
cd pseudocode_translator

# Optional: faster fuzzy matching
pip install rapidfuzz

# No other dependencies needed — uses Python 3 stdlib only
```

---

## Usage

```bash
# Basic translation + execution
python main.py examples/hello_world.txt

# Show all pipeline stages (debug mode)
python main.py examples/fibonacci.txt --debug

# Print AST visualization only
python main.py examples/grade_classifier.txt --ast --no-run

# Translate but do not run
python main.py examples/informal_style.txt --no-run

# Save generated Python to a file
python main.py examples/nested_loops.txt --output generated.py

# Run the full test suite
python tests/test_suite.py
```

---

## Example Translation

**Input** (`examples/informal_style.txt`):
```
put 5 in x
put 10 in y
show x
when x < y then
    say "x is smaller"
otherwise
    say "y is smaller or equal"
fi
fro i frm 1 to 5
    output i
next
finish
```

**Generated Python**:
```python
x = 5
y = 10
print(x)
if x < y:
    print('x is smaller')
else:
    print('y is smaller or equal')
for i in range(1, 5 + 1):
    print(i)
import sys; sys.exit(0)
```

**Output**:
```
5
10
x is smaller
1
2
3
4
5
```

---

## AST Example

Running `python main.py examples/fibonacci.txt --ast --no-run` produces:

```
  └── Program [10 statements]
      ├── Assign  a =
      │   └── Number 0
      ├── Assign  b =
      │   └── Number 1
      ├── Assign  n =
      │   └── Number 8
      ├── Print
      │   └── String 'Fibonacci sequence:'
      ├── For  i ∈ [start..end]
      │   ├── [var:i]
      │   ├── [start]
      │   │   └── Number 3
      │   ├── [end]
      │   │   └── Identifier 'n'
      │   └── [body]
      │       ├── Assign  temp =
      │       │   └── BinOp '+'
      │       │       ├── Identifier 'a'
      │       │       └── Identifier 'b'
      │       ...
      └── EndProgram ⏹
```

---

## Error Reporting

```
  ✗ [semantic] L6: Undefined variable 'z'
     ╰─ display z

  ⚠ [semantic] L8: Dead code after END at line 8
     ╰─ display x
```

---

## Academic Notes

### Compiler Phases Demonstrated
1. **Scanning (Lexical Analysis)** — tokenization with full position tracking
2. **Parsing (Syntax Analysis)** — recursive descent with LL(1)-style grammar
3. **Semantic Analysis** — symbol table, type inference, error detection
4. **Intermediate Representation** — typed AST with visitor pattern
5. **Code Generation** — target language emission (Python 3)

### NLP Techniques Used
- **Fuzzy string matching** — Levenshtein-distance via `difflib` / `rapidfuzz`
- **Synonym normalization** — dictionary-based canonical form mapping
- **Phrase pattern rewriting** — regex-based structural transformation
- **Noise word removal** — drop filler words (the, a, in, into, …)
- **Case normalization** — uniform lowercase before analysis

### Error Recovery Strategy
The parser uses **panic-mode recovery**: on encountering an unexpected token, it records the error and advances the token stream until it finds a known-good restart point (`ASSIGN`, `PRINT`, `READ`, `IF`, `WHILE`, `FOR`, `ENDIF`, `ENDWHILE`, `ENDFOR`, `NEWLINE`). This allows reporting multiple errors per run rather than stopping at the first.
