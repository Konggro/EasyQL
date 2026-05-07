class CoreNode:
    pass


class Pipeline(CoreNode):
    def __init__(self, source, operations):
        self.source = source
        self.operations = operations

    def __repr__(self):
        return f"Pipeline({self.source} |> {self.operations})"


# -----------------------
# Sources / Literals
# -----------------------


class DatasetRef(CoreNode):
    def __init__(self, name: str):
        self.name = name

    def __repr__(self):
        return f"DatasetRef({self.name})"


class ListLit(CoreNode):
    def __init__(self, items):
        self.items = items

    def __repr__(self):
        return f"List({self.items})"


class RecordLit(CoreNode):
    def __init__(self, pairs):
        self.pairs = pairs  # list[(str, CoreNode)]

    def __repr__(self):
        return f"Record({self.pairs})"


class NumberLit(CoreNode):
    def __init__(self, value: int):
        self.value = value

    def __repr__(self):
        return str(self.value)


class StringLit(CoreNode):
    def __init__(self, value: str):
        self.value = value

    def __repr__(self):
        return repr(self.value)


# -----------------------
# Operations
# -----------------------


class Filter(CoreNode):
    def __init__(self, condition):
        self.condition = condition

    def __repr__(self):
        return f"Filter({self.condition})"


class Select(CoreNode):
    def __init__(self, fields):
        self.fields = fields  # list[str]

    def __repr__(self):
        return f"Select({self.fields})"


class Update(CoreNode):
    def __repr__(self):
        return "Update()"


class Map(CoreNode):
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return f"Map({self.expr})"


class FieldAssign(CoreNode):
    def __init__(self, field: str, expr):
        self.field = field
        self.expr = expr

    def __repr__(self):
        return f"FieldAssign({self.field} >> {self.expr})"


# -----------------------
# Expressions
# -----------------------


class FieldRef(CoreNode):
    def __init__(self, name: str):
        self.name = name

    def __repr__(self):
        return self.name


class Access(CoreNode):
    def __init__(self, obj, field: str):
        self.obj = obj
        self.field = field

    def __repr__(self):
        return f"{self.obj}.{self.field}"


class BinOp(CoreNode):
    def __init__(self, left, op: str, right):
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self):
        return f"({self.left} {self.op} {self.right})"
