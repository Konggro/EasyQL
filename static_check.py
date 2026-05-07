"""
Static checker — parse/desugar дараа, eval-ийн өмнө pipeline бүтцийг шалгана.

Шалгах зүйлс (compile-time):
  1. Pipeline-ийн эх үүсвэр нь list эсвэл dataset ref байх ёстой.
  2. shuuh / songoh / huvirgah-ийн аргументууд бүтцийн хувьд хүчинтэй байх ёстой.
  3. songoh-д дор хаяж нэг талбар заасан байх ёстой.
  4. Арифметик / харьцуулалт операторууд хүчинтэй байх ёстой.
  5. Дараалсан songoh дараа huvirgah / shuuh хийхэд алдагдсан талбар ашиглаж
     байгааг schema inference-ээр илрүүлнэ (inline list бол).

Schema inference:
  - inline jagsaalt(bichleg(...)) → талбарын нэрсийг мэддэг → schema = set[str]
  - dataset ref → schema = None (runtime-д тодорхойлогдоно)
  - songoh дараа schema зөвхөн сонгосон талбаруудаар хумигдана
"""

from __future__ import annotations
from typing import Optional
import core_ast as C
from errors import SemanticError

VALID_OPS   = {"+", "-", "*", "/", ">", "<", "==", ">=", "<="}


# ─────────────────────────────────────────────
# Нийтлэг тусламж
# ─────────────────────────────────────────────

def _schema_of_source(source: C.CoreNode) -> Optional[set]:
    """Inline list бол talbarуудын нэрийг буцаана. Dataset ref бол None."""
    if isinstance(source, C.DatasetRef):
        return None  # runtime-д мэдэгдэнэ
    if isinstance(source, C.ListLit):
        schema: set[str] = set()
        for item in source.items:
            if isinstance(item, C.RecordLit):
                for k, _ in item.pairs:
                    schema.add(k)
        return schema if schema else None
    return None


def _check_expr(expr: C.CoreNode, schema: Optional[set], ctx: str) -> None:
    """Илэрхийллийн бүтцийн хүчинтэй байдлыг шалгана."""
    if isinstance(expr, (C.NumberLit, C.StringLit)):
        return
    if isinstance(expr, C.FieldRef):
        if schema is not None and expr.name not in schema:
            raise SemanticError(
                f"'{expr.name}' талбар schema-д байхгүй "
                f"(байгаа талбарууд: {sorted(schema)})",
                where=f"static check — {ctx}",
            )
        return
    if isinstance(expr, C.BinOp):
        if expr.op not in VALID_OPS:
            raise SemanticError(
                f"'{expr.op}' оператор хүчингүй байна",
                where=f"static check — {ctx}",
            )
        _check_expr(expr.left,  schema, ctx)
        _check_expr(expr.right, schema, ctx)
        return
    if isinstance(expr, C.Access):
        _check_expr(expr.obj, schema, ctx)
        return
    raise SemanticError(
        f"Тодорхойгүй илэрхийллийн зангилаа: '{type(expr).__name__}'",
        where=f"static check — {ctx}",
    )


# ─────────────────────────────────────────────
# Үндсэн шалгагч
# ─────────────────────────────────────────────

def static_check(pipeline: C.Pipeline) -> None:
    """
    Pipeline AST-г static шалгана.
    Алдаа байвал SemanticError өсгөнө.
    """
    if not isinstance(pipeline, C.Pipeline):
        raise SemanticError(
            "Дээд зангилаа Pipeline байх ёстой",
            where="static check",
        )

    schema: Optional[set] = _schema_of_source(pipeline.source)
    source_is_dataset = isinstance(pipeline.source, C.DatasetRef)

    for i, op in enumerate(pipeline.operations, 1):
        label = f"операц {i} ({type(op).__name__})"

        if isinstance(op, C.Filter):
            _check_expr(op.condition, schema, f"shuuh ({label})")

        elif isinstance(op, C.Select):
            if not op.fields:
                raise SemanticError(
                    "songoh-д дор хаяж нэг талбар заах ёстой",
                    where=f"static check — {label}",
                )
            if schema is not None:
                for f in op.fields:
                    if f not in schema:
                        raise SemanticError(
                            f"songoh: '{f}' талбар schema-д байхгүй "
                            f"(байгаа талбарууд: {sorted(schema)})",
                            where=f"static check — {label}",
                        )
                # songoh дараа schema хумигдана
                schema = set(op.fields)

        elif isinstance(op, C.Map):
            _check_expr(op.expr, schema, f"huvirgah ({label})")
            schema = None

        elif isinstance(op, C.FieldAssign):
            _check_expr(op.expr, schema, f"huvirgah талбар солих ({label})")
            # schema-д тухайн талбарыг нэмнэ (шинэ талбар байж болно)
            if schema is not None:
                schema = schema | {op.field}

        elif isinstance(op, C.Update):
            if not source_is_dataset:
                raise SemanticError(
                    "update нь зөвхөн dataset нэр (identifier) дээр ажиллана. "
                    "Ж: oyutnuud |> huvirgah(...) |> update",
                    where=f"static check — {label}",
                )
            # schema өөрчлөгдөхгүй; update нь side-effect

        else:
            raise SemanticError(
                f"Тодорхойгүй операц: '{type(op).__name__}'",
                where=f"static check — {label}",
            )
