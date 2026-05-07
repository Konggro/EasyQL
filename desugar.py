"""
Surface AST (ast_nodes.py) → Core AST (core_ast.py)

Гадар синтакс дээр IDENTIFIER нь 3 өөр утгатай байж болно:
  - Pipeline эх үүсвэр дээр: dataset нэр (DatasetRef)
  - Expression дээр: record талбарын нэр (FieldRef)
  - Record value дээр: string literal (StringLit)  (ж: ner: Bat)

Desugar pass нь энэ ялгааг контекстээр нь салгаж core хэл рүү буулгана.
"""

from errors import SemanticError
import ast_nodes as S
import core_ast as C


def desugar_surface_to_core(node):
    return _ds_pipeline(node)


def _ds_pipeline(node):
    if isinstance(node, S.PipelineNode):
        source = _ds_source(node.source)
        ops = [_ds_operation(op) for op in node.operations]
        return C.Pipeline(source, ops)

    # allow passing a source directly for convenience
    return C.Pipeline(_ds_source(node), [])


def _ds_source(node):
    if isinstance(node, S.IdentifierNode):
        return C.DatasetRef(node.name)

    if isinstance(node, S.ListNode):
        return C.ListLit([_ds_value(v) for v in node.items])

    raise SemanticError(
        f"Тодорхойгүй source төрөл: '{type(node).__name__}'",
        where="desugar source",
    )


def _ds_operation(op):
    if isinstance(op, S.FilterNode):
        return C.Filter(_ds_expr(op.condition))
    if isinstance(op, S.SelectNode):
        fields = []
        for f in op.fields:
            if isinstance(f, S.IdentifierNode):
                fields.append(f.name)
            else:
                fields.append(str(f))
        return C.Select(fields)
    if isinstance(op, S.MapNode):
        if isinstance(op.expr, S.FieldAssignNode):
            return C.FieldAssign(op.expr.field, _ds_expr(op.expr.expr))
        return C.Map(_ds_expr(op.expr))
    if isinstance(op, S.UpdateNode):
        return C.Update()
    raise SemanticError(
        f"Тодорхойгүй operation төрөл: '{type(op).__name__}'",
        where="desugar operation",
    )


def _ds_value(node):
    if isinstance(node, S.NumberNode):
        return C.NumberLit(node.value)
    if isinstance(node, S.IdentifierNode):
        # record literal position → string literal
        return C.StringLit(node.name)
    if isinstance(node, S.RecordNode):
        pairs = []
        for k, v in node.pairs:
            key = k.name if isinstance(k, S.IdentifierNode) else str(k)
            pairs.append((key, _ds_value(v)))
        return C.RecordLit(pairs)
    if isinstance(node, S.ListNode):
        return C.ListLit([_ds_value(v) for v in node.items])
    raise SemanticError(
        f"Тодорхойгүй value төрөл: '{type(node).__name__}'",
        where="desugar value",
    )


def _ds_expr(node):
    if isinstance(node, S.NumberNode):
        return C.NumberLit(node.value)
    if isinstance(node, S.StringLitNode):
        return C.StringLit(node.value)
    if isinstance(node, S.IdentifierNode):
        return C.FieldRef(node.name)
    if isinstance(node, S.BinOpNode):
        return C.BinOp(_ds_expr(node.left), node.op, _ds_expr(node.right))
    if isinstance(node, S.AccessNode):
        obj = _ds_expr(node.obj)
        field = node.field.name if isinstance(node.field, S.IdentifierNode) else str(node.field)
        return C.Access(obj, field)
    raise SemanticError(
        f"Тодорхойгүй expression төрөл: '{type(node).__name__}'",
        where="desugar expr",
    )

