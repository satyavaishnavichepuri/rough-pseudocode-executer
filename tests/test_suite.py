"""
test_suite.py
=============
Automated test suite for the Robust Natural Pseudocode Translator.
Covers all 6 pipeline stages with 50+ test cases.

Run:
    python tests/test_suite.py
    python -m pytest tests/test_suite.py -v     # if pytest is installed
"""

import sys
import os
import io
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.preprocessor.normalizer import Normalizer
from src.lexer.lexer import Lexer
from src.lexer.tokens import TokenType
from src.parser.parser import Parser
from src.parser.ast_nodes import (
    ProgramNode, AssignmentNode, PrintNode, InputNode,
    IfNode, WhileNode, ForNode, EndProgramNode,
    BinaryExpressionNode, NumberNode, IdentifierNode, StringNode,
)
from src.semantic.analyzer import SemanticAnalyzer
from src.codegen.generator import CodeGenerator
from src.utils.error_handler import ErrorHandler


# ── Helpers ────────────────────────────────────────────────────────────────────

def make_eh():
    return ErrorHandler()

def full_pipeline(source: str):
    """Run entire pipeline; return (python_code, error_handler)."""
    eh = make_eh()
    norm   = Normalizer(error_handler=eh)
    tokens = Lexer(error_handler=eh).tokenize("\n".join(norm.normalize(source)))
    ast    = Parser(tokens, error_handler=eh).parse()
    SemanticAnalyzer(error_handler=eh).analyze(ast)
    code   = CodeGenerator().generate(ast)
    return code, eh

def translate(source: str) -> str:
    code, _ = full_pipeline(source)
    return code

def run_code(source: str) -> list[str]:
    """Translate + exec; return captured stdout lines."""
    code, _ = full_pipeline(source)
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            exec(compile(code, "<test>", "exec"), {})
    except SystemExit:
        pass
    return [ln.strip() for ln in buf.getvalue().strip().splitlines() if ln.strip()]

def norm_line(line: str) -> str:
    return Normalizer().normalize(line)[0]

def parse_src(source: str) -> ProgramNode:
    eh     = make_eh()
    norm   = Normalizer(error_handler=eh)
    tokens = Lexer(error_handler=eh).tokenize("\n".join(norm.normalize(source)))
    return Parser(tokens, error_handler=eh).parse()


# ── Test: Normalizer ───────────────────────────────────────────────────────────

class TestNormalizer(unittest.TestCase):

    # Termination synonyms
    def test_stop(self):           self.assertEqual(norm_line("stop"), "END")
    def test_sto(self):            self.assertEqual(norm_line("sto"), "END")
    def test_terminate(self):      self.assertEqual(norm_line("terminate"), "END")
    def test_trminate(self):       self.assertEqual(norm_line("trminate"), "END")
    def test_end_program(self):    self.assertEqual(norm_line("end program"), "END")
    def test_finish(self):         self.assertEqual(norm_line("finish"), "END")
    def test_halt(self):           self.assertEqual(norm_line("halt"), "END")
    def test_bye(self):            self.assertEqual(norm_line("bye"), "END")
    def test_quit(self):           self.assertEqual(norm_line("quit"), "END")

    # Assignment synonyms — phrase-level rewrites
    def test_set_to(self):
        r = norm_line("set x to 5")
        self.assertIn("ASSIGN", r); self.assertIn("x", r); self.assertIn("5", r)

    def test_put_in(self):
        r = norm_line("put 5 in x")
        self.assertIn("ASSIGN", r); self.assertIn("x", r)

    def test_store_in(self):
        r = norm_line("store 10 in y")
        self.assertIn("ASSIGN", r); self.assertIn("y", r)

    def test_let_be(self):
        r = norm_line("let z be 7")
        self.assertIn("ASSIGN", r); self.assertIn("z", r)

    def test_assign_kw(self):
        r = norm_line("assign count 0")
        self.assertIn("ASSIGN", r)

    # Print synonyms
    def test_display(self):  self.assertIn("PRINT", norm_line("display x"))
    def test_show(self):     self.assertIn("PRINT", norm_line("show x"))
    def test_output_kw(self):self.assertIn("PRINT", norm_line("output x"))
    def test_write(self):    self.assertIn("PRINT", norm_line("write x"))
    def test_say(self):      self.assertIn("PRINT", norm_line("say x"))
    def test_echo(self):     self.assertIn("PRINT", norm_line("echo x"))

    # Fuzzy / misspelled print
    def test_prnt(self):     self.assertIn("PRINT", norm_line("prnt x"))
    def test_pritn(self):    self.assertIn("PRINT", norm_line("pritn x"))
    def test_displya(self):  self.assertIn("PRINT", norm_line("displya x"))
    def test_shwo(self):     self.assertIn("PRINT", norm_line("shwo x"))
    def test_prnit(self):    self.assertIn("PRINT", norm_line("prnit x"))

    # Read synonyms
    def test_read(self):     self.assertIn("READ", norm_line("read x"))
    def test_get(self):      self.assertIn("READ", norm_line("get x"))
    def test_input_kw(self): self.assertIn("READ", norm_line("input x"))
    def test_scan(self):     self.assertIn("READ", norm_line("scan x"))
    def test_accept(self):   self.assertIn("READ", norm_line("accept x"))

    # Noise word removal
    def test_noise_in_dropped(self):
        r = norm_line("put 5 in x")
        self.assertNotIn(" in ", r)

    def test_comment_hash(self):
        self.assertNotIn("#", norm_line("display x  # comment"))

    def test_comment_slash(self):
        self.assertNotIn("//", norm_line("display x  // comment"))

    def test_lowercase(self):
        r = norm_line("DISPLAY X")
        self.assertIn("PRINT", r)


# ── Test: Lexer ────────────────────────────────────────────────────────────────

class TestLexer(unittest.TestCase):

    def _lex(self, src):
        eh = make_eh()
        return Lexer(error_handler=eh).tokenize(
            "\n".join(Normalizer(error_handler=eh).normalize(src))
        )

    def _types(self, src):
        return [t.type for t in self._lex(src)]

    def test_assign_tokens(self):
        types = self._types("set x to 5")
        self.assertIn(TokenType.ASSIGN, types)
        self.assertIn(TokenType.IDENTIFIER, types)
        self.assertIn(TokenType.NUMBER, types)

    def test_print_token(self):
        self.assertIn(TokenType.PRINT, self._types("display x"))

    def test_if_token(self):
        types = self._types("IF x > 5 THEN")
        self.assertIn(TokenType.IF, types)
        self.assertIn(TokenType.GT, types)

    def test_while_token(self):
        self.assertIn(TokenType.WHILE, self._types("WHILE x < 10"))

    def test_for_tokens(self):
        types = self._types("FOR i FROM 1 TO 10")
        self.assertIn(TokenType.FOR,  types)
        self.assertIn(TokenType.FROM, types)
        self.assertIn(TokenType.TO,   types)

    def test_end_token(self):
        self.assertIn(TokenType.END, self._types("stop"))

    def test_operators(self):
        types = self._types("set x to 2 + 3 * 4")
        self.assertIn(TokenType.PLUS,     types)
        self.assertIn(TokenType.MULTIPLY, types)

    def test_string_literal(self):
        toks = [t for t in self._lex('display "hello"') if t.type == TokenType.STRING]
        self.assertEqual(toks[0].value, "hello")

    def test_float_number(self):
        toks = [t for t in self._lex("set x to 3.14") if t.type == TokenType.NUMBER]
        self.assertTrue(any("3.14" in t.value for t in toks))

    def test_boolean_token(self):
        types = self._types("set flag to TRUE")
        self.assertIn(TokenType.BOOLEAN, types)

    def test_eof_always_present(self):
        toks = self._lex("")
        self.assertEqual(toks[-1].type, TokenType.EOF)


# ── Test: Parser ───────────────────────────────────────────────────────────────

class TestParser(unittest.TestCase):

    def test_assignment_node(self):
        ast = parse_src("set x to 5")
        assigns = [s for s in ast.statements if isinstance(s, AssignmentNode)]
        self.assertEqual(assigns[0].target, "x")

    def test_print_node(self):
        ast = parse_src("display x")
        self.assertTrue(any(isinstance(s, PrintNode) for s in ast.statements))

    def test_if_node_created(self):
        src = "set x to 5\nIF x > 3 THEN\n  display x\nENDIF"
        ast = parse_src(src)
        self.assertTrue(any(isinstance(s, IfNode) for s in ast.statements))

    def test_if_else(self):
        src = "set x to 5\nIF x > 10 THEN\n  display x\nELSE\n  display 0\nENDIF"
        ast = parse_src(src)
        ifs = [s for s in ast.statements if isinstance(s, IfNode)]
        self.assertIsNotNone(ifs[0].else_body)

    def test_if_elif(self):
        src = "set x to 5\nIF x > 10 THEN\n  display x\nELIF x > 3 THEN\n  display 1\nENDIF"
        ast = parse_src(src)
        ifs = [s for s in ast.statements if isinstance(s, IfNode)]
        self.assertEqual(len(ifs[0].elif_clauses), 1)

    def test_while_node(self):
        src = "set i to 0\nWHILE i < 5\n  set i to i + 1\nENDWHILE"
        ast = parse_src(src)
        self.assertTrue(any(isinstance(s, WhileNode) for s in ast.statements))

    def test_for_node(self):
        src = "FOR i FROM 1 TO 10\n  display i\nENDFOR"
        ast = parse_src(src)
        fors = [s for s in ast.statements if isinstance(s, ForNode)]
        self.assertEqual(len(fors), 1)

    def test_for_step(self):
        src = "FOR i FROM 0 TO 20 STEP 2\n  display i\nENDFOR"
        ast = parse_src(src)
        fors = [s for s in ast.statements if isinstance(s, ForNode)]
        self.assertIsNotNone(fors[0].step)

    def test_end_node(self):
        ast = parse_src("stop")
        self.assertTrue(any(isinstance(s, EndProgramNode) for s in ast.statements))

    def test_binary_expression(self):
        ast = parse_src("set x to 2 + 3 * 4")
        assigns = [s for s in ast.statements if isinstance(s, AssignmentNode)]
        self.assertIsInstance(assigns[0].value, BinaryExpressionNode)

    def test_multiple_statements(self):
        src = "set x to 1\nset y to 2\ndisplay x\ndisplay y"
        ast = parse_src(src)
        self.assertGreaterEqual(len(ast.statements), 4)

    def test_error_recovery(self):
        # Bad token followed by valid statements — should recover
        src = "@@@@\nset x to 5\ndisplay x"
        ast = parse_src(src)
        assigns = [s for s in ast.statements if isinstance(s, AssignmentNode)]
        self.assertGreaterEqual(len(assigns), 1)


# ── Test: Semantic Analyzer ────────────────────────────────────────────────────

class TestSemantic(unittest.TestCase):

    def _analyze(self, source):
        eh   = make_eh()
        norm = Normalizer(error_handler=eh)
        toks = Lexer(error_handler=eh).tokenize("\n".join(norm.normalize(source)))
        ast  = Parser(toks, error_handler=eh).parse()
        sa   = SemanticAnalyzer(error_handler=eh)
        sa.analyze(ast)
        return sa, eh

    def test_defined_var_no_error(self):
        _, eh = self._analyze("set x to 5\ndisplay x")
        self.assertFalse(eh.has_errors())

    def test_undefined_var_error(self):
        _, eh = self._analyze("display z")
        self.assertTrue(eh.has_errors())
        self.assertTrue(any("z" in e for e in eh.errors))

    def test_symbol_table_populated(self):
        sa, _ = self._analyze("set x to 5\nset y to 10")
        self.assertIn("x", sa.symbol_table)
        self.assertIn("y", sa.symbol_table)

    def test_for_var_in_symbol_table(self):
        sa, _ = self._analyze("FOR i FROM 1 TO 5\n  display i\nENDFOR")
        self.assertIn("i", sa.symbol_table)

    def test_dead_code_warning(self):
        _, eh = self._analyze("stop\ndisplay x")
        self.assertTrue(len(eh.warnings) > 0)

    def test_division_by_zero_error(self):
        _, eh = self._analyze("set x to 10 / 0")
        self.assertTrue(eh.has_errors())


# ── Test: Code Generator ───────────────────────────────────────────────────────

class TestCodeGenerator(unittest.TestCase):

    def test_assignment(self):
        self.assertIn("x = 5", translate("set x to 5"))

    def test_print_var(self):
        self.assertIn("print(x)", translate("set x to 5\ndisplay x"))

    def test_print_string(self):
        code = translate('display "hello"')
        self.assertIn("print(", code)
        self.assertIn("hello", code)

    def test_if_else_structure(self):
        src = "set x to 5\nIF x > 3 THEN\n  display x\nELSE\n  display 0\nENDIF"
        code = translate(src)
        self.assertIn("if x > 3:", code)
        self.assertIn("else:", code)

    def test_while_structure(self):
        src = "set i to 0\nWHILE i < 5\n  set i to i + 1\nENDWHILE"
        self.assertIn("while i < 5:", translate(src))

    def test_for_uses_range(self):
        src = "FOR i FROM 1 TO 5\n  display i\nENDFOR"
        self.assertIn("range(", translate(src))

    def test_for_step(self):
        src = "FOR i FROM 0 TO 10 STEP 2\n  display i\nENDFOR"
        code = translate(src)
        self.assertIn("range(", code)
        self.assertIn("2", code)

    def test_end_emits_sys_exit(self):
        self.assertIn("sys.exit", translate("stop"))

    def test_boolean_true(self):
        self.assertIn("True", translate("set flag to TRUE"))

    def test_boolean_false(self):
        self.assertIn("False", translate("set flag to FALSE"))

    def test_put_in_syntax(self):
        self.assertIn("answer = 42", translate("put 42 in answer"))

    def test_arithmetic_plus(self):
        self.assertIn("2 + 3", translate("set x to 2 + 3"))

    def test_arithmetic_power(self):
        code = translate("set x to 2 ** 8")
        self.assertIn("**", code)

    def test_nested_for_indented(self):
        src = "FOR i FROM 1 TO 3\n  FOR j FROM 1 TO 3\n    display i\n  ENDFOR\nENDFOR"
        code = translate(src)
        # Inner for should be indented
        self.assertIn("    for j", code)

    def test_misspelled_full_pipeline(self):
        self.assertIn("print(42)", translate("prnt 42"))


# ── Test: End-to-End Execution ─────────────────────────────────────────────────

class TestEndToEnd(unittest.TestCase):

    def test_hello_string(self):
        out = run_code('display "Hello World"')
        self.assertIn("Hello World", out[0])

    def test_arithmetic_output(self):
        out = run_code("set x to 2 + 3\ndisplay x")
        self.assertEqual(out[0], "5")

    def test_countdown(self):
        src = "set n to 3\nWHILE n > 0\n  display n\n  set n to n - 1\nENDWHILE"
        out = run_code(src)
        self.assertEqual(out, ["3", "2", "1"])

    def test_for_sum(self):
        src = "set s to 0\nFOR i FROM 1 TO 5\n  set s to s + i\nENDFOR\ndisplay s"
        self.assertEqual(run_code(src)[-1], "15")

    def test_if_branch_taken(self):
        src = 'set x to 10\nIF x > 5 THEN\n  display "big"\nELSE\n  display "small"\nENDIF'
        self.assertIn("big", run_code(src)[0])

    def test_if_else_branch(self):
        src = 'set x to 2\nIF x > 5 THEN\n  display "big"\nELSE\n  display "small"\nENDIF'
        self.assertIn("small", run_code(src)[0])

    def test_fibonacci_values(self):
        src = ("set a to 0\nset b to 1\ndisplay a\ndisplay b\n"
               "FOR i FROM 3 TO 7\n  set temp to a + b\n  set a to b\n  set b to temp\n  display b\nENDFOR")
        out = run_code(src)
        self.assertEqual([int(x) for x in out[:5]], [0, 1, 1, 2, 3])

    def test_misspelled_put_show(self):
        out = run_code("put 7 in x\nshwo x")
        self.assertEqual(out[0], "7")

    def test_string_concatenation_style(self):
        out = run_code('set name to "Alice"\ndisplay name')
        self.assertIn("Alice", out[0])

    def test_multiple_assignments(self):
        src = "set a to 10\nset b to 20\nset c to a + b\ndisplay c"
        self.assertEqual(run_code(src)[-1], "30")

    def test_nested_loops_count(self):
        src = ("set count to 0\nFOR i FROM 1 TO 3\n  FOR j FROM 1 TO 3\n"
               "    set count to count + 1\n  ENDFOR\nENDFOR\ndisplay count")
        self.assertEqual(run_code(src)[-1], "9")

    def test_informal_put_in(self):
        out = run_code("put 99 in score\ndisplay score")
        self.assertEqual(out[0], "99")

    def test_synonym_store_in(self):
        out = run_code("store 42 in answer\ndisplay answer")
        self.assertEqual(out[0], "42")

    def test_misspelled_terminate(self):
        # trminate should end program without crashing
        code, eh = full_pipeline("set x to 1\ntrminate")
        self.assertFalse(eh.has_errors())
        self.assertIn("sys.exit", code)


# ── Runner ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 65)
    print("  Pseudocode Translator — Full Test Suite")
    print("=" * 65 + "\n")

    loader = unittest.TestLoader()
    suite  = unittest.TestSuite()
    for cls in [TestNormalizer, TestLexer, TestParser,
                TestSemantic, TestCodeGenerator, TestEndToEnd]:
        suite.addTests(loader.loadTestsFromTestCase(cls))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    total  = result.testsRun
    passed = total - len(result.failures) - len(result.errors)
    failed = len(result.failures) + len(result.errors)

    print("\n" + "=" * 65)
    print(f"  Results: {passed}/{total} passed  |  {failed} failed")
    print("=" * 65)
    sys.exit(0 if result.wasSuccessful() else 1)
