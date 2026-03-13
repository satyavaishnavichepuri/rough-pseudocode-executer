"""Semantic Analyzer — symbol table, undefined vars, dead code, div-by-zero."""
from src.parser.ast_nodes import *
from src.utils.error_handler import ErrorHandler

class SemanticAnalyzer:
    def __init__(self, error_handler=None):
        self.eh = error_handler or ErrorHandler()
        self.symbol_table = {}   # name → type
        self._end_seen = False

    def analyze(self, node): self._v(node)

    def _v(self, node):
        if node is None: return "unknown"
        m = getattr(self, f"_v_{type(node).__name__}", self._v_default)
        return m(node)

    def _v_default(self, _): return "unknown"

    def _v_ProgramNode(self, n):
        for s in n.statements:
            if self._end_seen:
                self.eh.add_warning(f"Dead code after END at line {getattr(s,'line',0)}")
                break
            self._v(s)

    def _v_AssignmentNode(self, n):
        t = self._v(n.value)
        self.symbol_table[n.target] = t

    def _v_PrintNode(self, n):      self._v(n.expression)
    def _v_InputNode(self, n):      self.symbol_table[n.target] = "string"
    def _v_EndProgramNode(self, n): self._end_seen = True

    def _v_IfNode(self, n):
        self._v(n.condition)
        for s in n.then_body: self._v(s)
        for c, b in n.elif_clauses:
            self._v(c)
            for s in b: self._v(s)
        if n.else_body:
            for s in n.else_body: self._v(s)

    def _v_WhileNode(self, n):
        self._v(n.condition)
        for s in n.body: self._v(s)

    def _v_ForNode(self, n):
        self.symbol_table[n.variable] = "number"
        self._v(n.start); self._v(n.end)
        if n.step: self._v(n.step)
        for s in n.body: self._v(s)

    def _v_BinaryExpressionNode(self, n):
        lt = self._v(n.left)
        rt = self._v(n.right)
        if n.operator == "/" and isinstance(n.right, NumberNode) and n.right.value == 0:
            self.eh.add_error(f"Division by zero at line {n.line}")
        if n.operator in ("+","-","*","/","%","**"): return "number"
        if n.operator in ("==","!=","<",">","<=",">="): return "boolean"
        if n.operator in ("AND","OR","and","or"): return "boolean"
        return "unknown"

    def _v_UnaryExpressionNode(self, n): return self._v(n.operand)
    def _v_NumberNode(self, n):  return "number"
    def _v_StringNode(self, n):  return "string"
    def _v_BooleanNode(self, n): return "boolean"

    def _v_IdentifierNode(self, n):
        if n.name not in self.symbol_table:
            self.eh.add_error(f"Undefined variable '{n.name}' at line {n.line}")
            return "unknown"
        return self.symbol_table.get(n.name, "unknown")
