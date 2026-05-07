class PipelineNode:
    def __init__(self, source, operations):
        self.source = source
        self.operations = operations

    def __repr__(self):
        return f"Pipeline(source={self.source}, ops={self.operations})"


class FilterNode:
    def __init__(self, condition):
        self.condition = condition

    def __repr__(self):
        return f"Filter({self.condition})"


class SelectNode:
    def __init__(self, fields):
        self.fields = fields

    def __repr__(self):
        return f"Select({self.fields})"


class MapNode:
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return f"Map({self.expr})"


class UpdateNode:
    def __init__(self):
        pass

    def __repr__(self):
        return "Update()"


class ListNode:
    def __init__(self, items):
        self.items = items

    def __repr__(self):
        return f"List({self.items})"


class RecordNode:
    def __init__(self, pairs):
        self.pairs = pairs

    def __repr__(self):
        return f"Record({self.pairs})"


class BinOpNode:
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self):
        return f"({self.left} {self.op} {self.right})"


class NumberNode:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return str(self.value)


class StringLitNode:
    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return repr(self.value)


class IdentifierNode:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return self.name


class AccessNode:
    def __init__(self, obj, field):
        self.obj = obj
        self.field = field

    def __repr__(self):
        return f"{self.obj}.{self.field}"


class FieldAssignNode:
    def __init__(self, field, expr):
        self.field = field  # str
        self.expr = expr

    def __repr__(self):
        return f"FieldAssign({self.field} >> {self.expr})"