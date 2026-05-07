from lark import Lark, Transformer
from ast_nodes import *
from desugar import desugar_surface_to_core

with open("grammar.lark") as f:
    parser = Lark(f.read(), start="start")


class ASTBuilder(Transformer):

    def start(self, items):
        return items[0]

    def operation(self, items):
        return items[0]

    def pipeline(self, items):
        return PipelineNode(items[0], items[1:])

    def source(self, items):
        return items[0]

    def IDENTIFIER(self, token):
        return IdentifierNode(str(token))

    def NUMBER(self, token):
        return NumberNode(int(token))

    def STRING(self, token):
        # strip surrounding quotes and unescape
        return StringLitNode(str(token)[1:-1].replace('\\"', '"'))


    # ===== OPERATIONS =====
    def shuuh(self, items):
        return FilterNode(items[0])

    def songoh(self, items):
        return SelectNode(items[0])

    def huvirgah(self, items):
        return MapNode(items[0])

    def huvirgah_arg(self, items):
        return items[0]

    def field_assign(self, items):
        field = str(items[0]) if not isinstance(items[0], IdentifierNode) else items[0].name
        return FieldAssignNode(field, items[1])

    def update_op(self, items):
        return UpdateNode()


    def fields(self, items):
        return items


    # ===== CONDITION =====
    def condition(self, items):
        return BinOpNode(items[0], items[1], items[2])

    def comparator(self, items):
        if isinstance(items, list):
            return str(items[0]) if items else ""
        return str(items)


    # ===== EXPRESSIONS =====
    def add(self, items):
        return BinOpNode(items[0], "+", items[1])

    def sub(self, items):
        return BinOpNode(items[0], "-", items[1])

    def mul(self, items):
        return BinOpNode(items[0], "*", items[1])

    def div(self, items):
        return BinOpNode(items[0], "/", items[1])


    def access(self, items):
        return AccessNode(items[0], items[1])


    # ===== DATA =====
    def list(self, items):
        return ListNode(items)

    def record(self, items):
        return RecordNode(items)

    def pair(self, items):
        return (items[0], items[1])

    def value(self, items):
        return items[0]


def parse_code(code):
    tree = parser.parse(code)
    return ASTBuilder().transform(tree)


def parse_core(code):
    """
    Гадар синтакс → surface AST → core AST
    """
    surface = parse_code(code)
    return desugar_surface_to_core(surface)