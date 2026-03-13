"""AST Visualizer — renders the AST as a Unicode tree."""

class ASTVisualizer:
    BRANCH = "├── "
    LAST   = "└── "
    PIPE   = "│   "
    SPACE  = "    "

    def render(self, node):
        lines = self._build(node, "", True)
        for line in lines:
            print(f"  {line}")

    def _build(self, node, prefix, is_last):
        if node is None:
            return []
        conn  = self.LAST if is_last else self.BRANCH
        lines = [f"{prefix}{conn}{self._label(node)}"]
        child_pfx = prefix + (self.SPACE if is_last else self.PIPE)
        children  = self._children(node)
        for i, ch in enumerate(children):
            lines.extend(self._build(ch, child_pfx, i == len(children) - 1))
        return lines

    def _label(self, node):
        t = type(node).__name__
        if t == "ProgramNode":    return f"Program [{len(node.statements)} stmts]"
        if t == "AssignmentNode": return f"Assign  {node.target} ="
        if t == "PrintNode":      return "Print"
        if t == "InputNode":      return f"Input → {node.target}"
        if t == "IfNode":         return "If"
        if t == "WhileNode":      return "While"
        if t == "ForNode":        return f"For  {node.variable} ∈ [start..end]"
        if t == "EndProgramNode": return "EndProgram ⏹"
        if t == "BinaryExpressionNode": return f"BinOp '{node.operator}'"
        if t == "UnaryExpressionNode":  return f"UnaryOp '{node.operator}'"
        if t == "IdentifierNode": return f"Identifier '{node.name}'"
        if t == "NumberNode":     return f"Number {node.value}"
        if t == "StringNode":     return f"String {node.value!r}"
        if t == "BooleanNode":    return f"Boolean {node.value}"
        if t == "_Label":         return f"[{node.text}]"
        return t

    def _children(self, node):
        t = type(node).__name__
        if t == "ProgramNode":    return node.statements
        if t == "AssignmentNode": return [node.value]
        if t == "PrintNode":      return [node.expression]
        if t == "BinaryExpressionNode": return [node.left, node.right]
        if t == "UnaryExpressionNode":  return [node.operand]
        if t == "WhileNode":
            return [_Label("cond"), node.condition, _Label("body")] + list(node.body)
        if t == "ForNode":
            ch = [_Label(f"var:{node.variable}"), _Label("start"), node.start,
                  _Label("end"), node.end]
            if node.step: ch += [_Label("step"), node.step]
            return ch + [_Label("body")] + list(node.body)
        if t == "IfNode":
            ch = [_Label("cond"), node.condition, _Label("then")] + list(node.then_body)
            for i, (c, b) in enumerate(node.elif_clauses):
                ch += [_Label(f"elif[{i}]"), c] + list(b)
            if node.else_body is not None:
                ch += [_Label("else")] + list(node.else_body)
            return ch
        return []

class _Label:
    def __init__(self, text): self.text = text
