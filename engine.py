"""
Engine — core AST interpreter (tree-walking).
Surface AST-г desugar хийсний дараа зөвхөн core хэл ажиллуулна.
"""

import core_ast as C
from errors import SemanticError

NUMERIC_OPS = {"-", "*", "/"}
STRING_OPS  = {"+"}
COMPARE_OPS = {">", "<", "==", ">=", "<="}


class Engine:

    # -------------------------------------------------------
    # ҮНДСЭН DISPATCH
    # eval(node, env) → node-ийн төрлөөр eval_<ClassName> дуудна
    # -------------------------------------------------------
    def eval(self, node, env=None):
        if env is None:
            env = {}
        return self._eval(node, env)

    def _eval(self, node, env):
        if isinstance(node, C.Pipeline):
            return self.eval_Pipeline(node, env)
        if isinstance(node, C.DatasetRef):
            return self.eval_DatasetRef(node, env)
        if isinstance(node, C.ListLit):
            return [self._eval(v, env) for v in node.items]
        if isinstance(node, C.RecordLit):
            return {k: self._eval(v, env) for k, v in node.pairs}
        if isinstance(node, C.NumberLit):
            return node.value
        if isinstance(node, C.StringLit):
            return node.value

        raise SemanticError(
            f"'{type(node).__name__}' зангилааны eval тодорхойлогдоогүй",
            where="eval dispatch",
        )

    # -------------------------------------------------------
    # PIPELINE
    # -------------------------------------------------------
    def eval_Pipeline(self, node: C.Pipeline, env):
        source_name = node.source.name if isinstance(node.source, C.DatasetRef) else None
        original_source_data = None
        if source_name:
            # keep reference to the dataset as it was at pipeline start
            original_source_data = env.get(source_name)
        data = self._eval(node.source, env)

        if not isinstance(data, list):
            raise SemanticError(
                f"Pipeline-ийн эх үүсвэр нь жагсаалт байх ёстой, "
                f"харин '{type(data).__name__}' өгөгдсөн байна",
                where="pipeline эх үүсвэр",
            )

        for op in node.operations:
            data = self.eval_operation(
                op,
                data,
                env=env,
                source_name=source_name,
                original_source_data=original_source_data,
            )
        return data

    def eval_DatasetRef(self, node: C.DatasetRef, env):
        if node.name not in env:
            raise SemanticError(
                f"'{node.name}' гэсэн өгөгдлийн эх үүсвэр тодорхойлогдоогүй байна",
                where="pipeline эх үүсвэр",
            )
        return env[node.name]

    # -------------------------------------------------------
    # ЭХ ҮҮСВЭР
    # -------------------------------------------------------

    # (source/value evaluation is handled in _eval)

    # -------------------------------------------------------
    # ОПЕРАЦИЙН DISPATCH
    # -------------------------------------------------------
    def eval_operation(self, op, data, *, env, source_name, original_source_data):
        if isinstance(op, C.Filter):
            return self.apply_filter(op, data)
        elif isinstance(op, C.Select):
            return self.apply_select(op, data)
        elif isinstance(op, C.Map):
            return self.apply_map(op, data)
        elif isinstance(op, C.FieldAssign):
            return self.apply_field_assign(op, data)
        elif isinstance(op, C.Update):
            return self.apply_update(
                data,
                env=env,
                source_name=source_name,
                original_source_data=original_source_data,
            )
        else:
            raise SemanticError(
                f"Тодорхойгүй операц: '{type(op).__name__}'",
                where="pipeline операц",
            )

    # -------------------------------------------------------
    # shuuh(нөхцөл) — шүүлт
    # -------------------------------------------------------
    def apply_filter(self, op, data):
        result = []
        for i, record in enumerate(data):
            if not isinstance(record, dict):
                raise SemanticError(
                    "shuuh нь бичлэгүүдийн жагсаалт (table) дээр ажиллана. "
                    f"Харин {i+1}-р мөр '{type(record).__name__}' байна.",
                    where="shuuh",
                )
            value = self.eval_expr(op.condition, record)
            if not isinstance(value, bool):
                raise SemanticError(
                    f"shuuh-ийн нөхцөл boolean утга буцаах ёстой, "
                    f"харин '{type(value).__name__}' ({value!r}) буцаасан байна "
                    f"({i+1}-р бичлэгт)",
                    where="shuuh нөхцөл",
                )
            if value:
                result.append(record)
        return result

    # -------------------------------------------------------
    # songoh(f1, f2, ...) — проекц
    # -------------------------------------------------------
    def apply_select(self, op, data):
        if not op.fields:
            raise SemanticError(
                "songoh-д дор хаяж нэг талбарын нэр заах ёстой",
                where="songoh талбарууд",
            )
        keys = [str(k) for k in op.fields]

        result = []
        for i, record in enumerate(data):
            if not isinstance(record, dict):
                raise SemanticError(
                    "songoh нь бичлэгүүдийн жагсаалт (table) дээр ажиллана. "
                    f"Харин {i+1}-р мөр '{type(record).__name__}' байна.",
                    where="songoh",
                )
            for k in keys:
                if k not in record:
                    raise SemanticError(
                        f"'{k}' талбар {i+1}-р бичлэгт байхгүй байна "
                        f"(байгаа талбарууд: {list(record.keys())})",
                        where="songoh проекц",
                    )
            result.append({k: record[k] for k in keys})
        return result

    # -------------------------------------------------------
    # huvirgah(expr) — хувиргалт
    # -------------------------------------------------------
    def apply_map(self, op, data):
        result = []
        for i, record in enumerate(data):
            if not isinstance(record, dict):
                raise SemanticError(
                    "huvirgah нь бичлэгүүдийн жагсаалт (table) дээр ажиллана. "
                    f"Харин {i+1}-р мөр '{type(record).__name__}' байна.",
                    where="huvirgah",
                )
            result.append(self.eval_expr(op.expr, record))
        return result

    # -------------------------------------------------------
    # huvirgah(field >> expr) — талбарын утга солих
    # -------------------------------------------------------
    def apply_field_assign(self, op, data):
        result = []
        for i, record in enumerate(data):
            if not isinstance(record, dict):
                raise SemanticError(
                    "huvirgah нь бичлэгүүдийн жагсаалт (table) дээр ажиллана. "
                    f"Харин {i+1}-р мөр '{type(record).__name__}' байна.",
                    where="huvirgah талбар солих",
                )
            new_val = self.eval_expr(op.expr, record)
            new_record = dict(record)
            new_record[op.field] = new_val
            result.append(new_record)
        return result

    def apply_update(self, data, *, env, source_name, original_source_data):
        if not source_name:
            raise SemanticError(
                "update нь зөвхөн dataset нэр (identifier) дээр ажиллана. "
                "Ж: oyutnuud |> huvirgah(...) |> update",
                where="update",
            )

        # Case A: data is already records → overwrite dataset
        if isinstance(data, list) and (not data or isinstance(data[0], dict)):
            env[source_name] = data
            return data

        # Case B: data is scalar list, but original dataset is list[record]
        if not (isinstance(original_source_data, list) and original_source_data and isinstance(original_source_data[0], dict)):
            raise SemanticError(
                "update хийхэд эх dataset нь бичлэгүүдийн жагсаалт (table) байх ёстой",
                where="update",
            )
        if not isinstance(data, list):
            raise SemanticError(
                "update хийхэд pipeline-ийн одоогийн утга list байх ёстой",
                where="update",
            )
        if len(data) != len(original_source_data):
            raise SemanticError(
                f"update хийхэд мөрийн тоо таарах ёстой "
                f"(эх: {len(original_source_data)}, одоо: {len(data)})",
                where="update",
            )

        target_field = self._guess_update_field(original_source_data)
        new_rows = []
        for i, (row, val) in enumerate(zip(original_source_data, data), 1):
            if not isinstance(val, (int, float, str, bool)) and val is not None:
                raise SemanticError(
                    f"update: {i}-р мөр дээр хадгалах боломжгүй утга: {type(val).__name__}",
                    where="update",
                )
            new_row = dict(row)
            new_row[target_field] = val
            new_rows.append(new_row)

        env[source_name] = new_rows
        return new_rows

    def _guess_update_field(self, rows):
        # Preference: 'nas' field (common case in your examples/UI)
        keys = set(rows[0].keys()) if rows else set()
        if "nas" in keys:
            return "nas"

        # Otherwise: if there is exactly one numeric field across all rows, use it
        numeric_keys = None
        for r in rows:
            rk = {k for k, v in r.items() if isinstance(v, (int, float))}
            numeric_keys = rk if numeric_keys is None else (numeric_keys & rk)
        numeric_keys = numeric_keys or set()
        if len(numeric_keys) == 1:
            return next(iter(numeric_keys))

        raise SemanticError(
            "update хийх талбар тодорхойгүй байна. "
            "Dataset-д олон тоон талбар байна (эсвэл 'nas' байхгүй).",
            where="update",
        )

    # -------------------------------------------------------
    # ИЛЭРХИЙЛЭЛ ТООЦООЛОЛ
    # -------------------------------------------------------
    def eval_expr(self, expr, env):
        if isinstance(expr, C.NumberLit):
            return expr.value

        elif isinstance(expr, C.StringLit):
            return expr.value

        elif isinstance(expr, C.FieldRef):
            name = expr.name
            if not isinstance(env, dict):
                raise SemanticError(
                    f"Талбар ({name}) уншихад бичлэг (object) хэрэгтэй, "
                    f"харин '{type(env).__name__}' өгөгдсөн байна. "
                    "Dataset чинь table биш болж эвдэрсэн байж магадгүй (update-ийн өмнөх үр дагавар).",
                    where="илэрхийлэл — талбарын нэр",
                )
            if name not in env:
                raise SemanticError(
                    f"'{name}' талбар бичлэгт байхгүй байна "
                    f"(байгаа талбарууд: {list(env.keys())})",
                    where="илэрхийлэл — талбарын нэр",
                )
            return env[name]

        elif isinstance(expr, C.BinOp):
            left  = self.eval_expr(expr.left,  env)
            right = self.eval_expr(expr.right, env)
            op    = expr.op

            # Тэгд хуваах
            if op == "/" and right == 0:
                raise SemanticError(
                    "Тэгд хуваах боломжгүй (right operand = 0)",
                    where=f"илэрхийлэл — '/' үйлдэл",
                )

            # '+' — тоо эсвэл мөр хоёуланд ажиллана
            if op in STRING_OPS:
                if type(left) != type(right) or not isinstance(left, (int, float, str)):
                    raise SemanticError(
                        f"'+' үйлдэлд хоёр тал ижил төрлийн тоо эсвэл мөр байх ёстой, "
                        f"харин '{type(left).__name__}' + '{type(right).__name__}' өгөгдсөн",
                        where="илэрхийлэл — '+' үйлдэл",
                    )

            # Арифметик: хоёр тал тоо байх ёстой
            if op in NUMERIC_OPS:
                if not isinstance(left, (int, float)):
                    raise SemanticError(
                        f"'{op}' үйлдэлд зүүн тал тоо байх ёстой, "
                        f"харин '{type(left).__name__}' ({left!r}) өгөгдсөн байна",
                        where=f"илэрхийлэл — '{op}' үйлдэл",
                    )
                if not isinstance(right, (int, float)):
                    raise SemanticError(
                        f"'{op}' үйлдэлд баруун тал тоо байх ёстой, "
                        f"харин '{type(right).__name__}' ({right!r}) өгөгдсөн байна",
                        where=f"илэрхийлэл — '{op}' үйлдэл",
                    )

            # Харьцуулалт: ижил төрлийн утгууд байх ёстой
            if op in COMPARE_OPS and op != "==":
                if type(left) != type(right):
                    raise SemanticError(
                        f"'{op}' харьцуулалтад ижил төрлийн утгууд хэрэгтэй, "
                        f"харин '{type(left).__name__}' vs '{type(right).__name__}' өгөгдсөн",
                        where=f"илэрхийлэл — '{op}' харьцуулалт",
                    )

            ops = {
                "+":  lambda a, b: a + b,
                "-":  lambda a, b: a - b,
                "*":  lambda a, b: a * b,
                "/":  lambda a, b: a / b,
                ">":  lambda a, b: a > b,
                "<":  lambda a, b: a < b,
                "==": lambda a, b: a == b,
                ">=": lambda a, b: a >= b,
                "<=": lambda a, b: a <= b,
            }
            return ops[op](left, right)

        elif isinstance(expr, C.Access):
            obj = self.eval_expr(expr.obj, env)
            if not isinstance(obj, dict):
                raise SemanticError(
                    f"'.' хандалт хийхэд объект байх ёстой, "
                    f"харин '{type(obj).__name__}' өгөгдсөн",
                    where="илэрхийлэл — талбарт хандалт",
                )
            field = str(expr.field)
            if field not in obj:
                raise SemanticError(
                    f"'{field}' талбар объектод байхгүй "
                    f"(байгаа талбарууд: {list(obj.keys())})",
                    where="илэрхийлэл — талбарт хандалт",
                )
            return obj[field]

        else:
            raise SemanticError(
                f"Тодорхойгүй илэрхийллийн төрөл: '{type(expr).__name__}'",
                where="eval_expr",
            )
