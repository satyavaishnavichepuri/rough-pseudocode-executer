"""
Robust Natural Pseudocode → Python Translator
=============================================
Usage:
  python main.py <file.txt> [--debug] [--ast] [--no-run] [--output out.py]
"""
import sys, argparse, traceback
from pathlib import Path

from src.preprocessor.normalizer import Normalizer
from src.lexer.lexer import Lexer
from src.parser.parser import Parser
from src.semantic.analyzer import SemanticAnalyzer
from src.codegen.generator import CodeGenerator
from src.utils.error_handler import ErrorHandler, TranslatorError
from src.utils.ast_visualizer import ASTVisualizer

W = 65

def banner():
    print("=" * W)
    print("  Robust Natural Pseudocode → Python Translator")
    print("  Compiler Construction · Academic Project")
    print("=" * W)

def section(title):
    print(f"\n┌{'─'*(W-2)}┐")
    print(f"│  {title:<{W-4}}│")
    print(f"└{'─'*(W-2)}┘")

def run(source, args, eh):
    lines_src = source.strip().splitlines()

    # ── 1. Normalize ───────────────────────────────────────────────
    if args.debug: section("Stage 1 · Normalization")
    norm = Normalizer(error_handler=eh)
    norm_lines = norm.normalize(source)
    if args.debug:
        for i,(o,n) in enumerate(zip(lines_src, norm_lines),1):
            arrow = "→" if o.strip() != n else " "
            print(f"  L{i:02d} {arrow} {o.strip()!r:35s}  ➜  {n!r}")

    # ── 2. Lex ────────────────────────────────────────────────────
    if args.debug: section("Stage 2 · Lexer")
    lexer  = Lexer(error_handler=eh)
    tokens = lexer.tokenize("\n".join(norm_lines))
    if args.debug:
        for t in tokens: print(f"    {t}")

    # ── 3. Parse ──────────────────────────────────────────────────
    if args.debug: section("Stage 3 · Parser → AST")
    parser = Parser(tokens, error_handler=eh)
    ast    = parser.parse()

    if args.ast or args.debug:
        section("AST Visualization")
        ASTVisualizer().render(ast)

    # ── 4. Semantic ────────────────────────────────────────────────
    if args.debug: section("Stage 4 · Semantic Analysis")
    analyzer = SemanticAnalyzer(error_handler=eh)
    analyzer.analyze(ast)
    if args.debug:
        print(f"  Symbol table: {analyzer.symbol_table}")

    # ── 5. Code Generation ─────────────────────────────────────────
    if args.debug: section("Stage 5 · Code Generation")
    gen  = CodeGenerator()
    code = gen.generate(ast)

    section("Generated Python Code")
    for i, ln in enumerate(code.splitlines(), 1):
        print(f"  {i:3d} │ {ln}")

    if args.output:
        Path(args.output).write_text(code)
        print(f"\n  ✓ Saved to: {args.output}")

    # ── 6. Execute ─────────────────────────────────────────────────
    if not args.no_run:
        section("Program Output")
        try:
            exec(compile(code, "<generated>", "exec"), {})
        except SystemExit:
            pass
        except Exception as exc:
            eh.runtime_error(str(exc))
            if args.debug: traceback.print_exc()

    return code

def main():
    banner()
    ap = argparse.ArgumentParser(description="Pseudocode → Python Translator")
    ap.add_argument("input_file")
    ap.add_argument("--debug",   action="store_true", help="Show pipeline stages")
    ap.add_argument("--ast",     action="store_true", help="Print AST tree")
    ap.add_argument("--no-run",  action="store_true", help="Skip execution")
    ap.add_argument("--output",  default=None,        help="Save generated Python to file")
    args = ap.parse_args()

    p = Path(args.input_file)
    if not p.exists():
        print(f"\n  ✗ File not found: {p}"); sys.exit(1)

    source = p.read_text(encoding="utf-8")
    print(f"\n  File  : {p}")
    print(f"  Lines : {len(source.strip().splitlines())}")

    eh = ErrorHandler(source_lines=source.strip().splitlines())
    try:
        run(source, args, eh)
    except TranslatorError as e:
        print(f"\n  ✗ {e}")
        if args.debug: traceback.print_exc()
        sys.exit(1)

    # ── Summary ────────────────────────────────────────────────────
    if eh.warnings:
        section("Warnings")
        for w in eh.warnings: print(w)
    if eh.errors:
        section("Errors")
        for e in eh.errors: print(e)

    print("\n" + "=" * W)
    ok = not eh.has_errors()
    print(f"  {'✓ Success' if ok else f'✗ Completed with errors ({len(eh.errors)})'}")
    print("=" * W + "\n")

if __name__ == "__main__":
    main()
