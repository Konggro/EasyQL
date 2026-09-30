# EasyQL

A small pipeline language for filtering and transforming lists of records, with keywords in romanized Mongolian so it's easy to read for people who aren't programmers (for example, someone keeping records for a small shop).

```
jagsaalt(
  bichleg(ner: Bat,   tsalin: 800000),
  bichleg(ner: Saraa, tsalin: 450000),
  bichleg(ner: Damba, tsalin: 720000)
) |> shuuh(tsalin > 500000) |> songoh(ner, tsalin) |> huvirgah(tsalin / 1000)
```

```
[800.0, 720.0]
```

## Keywords

| EasyQL | Meaning |
|---|---|
| `jagsaalt(...)` | list |
| `bichleg(k: v, ...)` | record |
| `shuuh(cond)` | filter |
| `songoh(fields)` | select / project fields |
| `huvirgah(expr)` or `huvirgah(field >> expr)` | map, or assign a field |
| `update` | write the result back to a named dataset |
| `\|>` | pipe |

## How it works

Source code goes through the full language pipeline:

1. **Parsing:** Lark grammar ([grammar.lark](grammar.lark)) into a surface AST ([ast_nodes.py](ast_nodes.py))
2. **Desugaring:** surface AST lowered into a smaller core AST ([desugar.py](desugar.py), [core_ast.py](core_ast.py))
3. **Static checking:** structural errors caught before running ([static_check.py](static_check.py))
4. **Evaluation:** an AST-walking engine with runtime checks such as unknown fields or division by zero ([engine.py](engine.py))

The language design (EBNF grammar, semantics, design decisions) is written up in [SPEC.md](SPEC.md) (in Mongolian).

## Run it

```bash
pip install lark flask

python mylang run example5.ml     # run a program
python mylang check example.ml    # parse + static check only
python app.py                     # web UI at http://localhost:5000
```

## Tests

```bash
python tests.py            # 13 behaviour tests
python negative_tests.py   # 11 tests that invalid programs fail with a clear error
```

Built as a university course project at MUST. Implementation by Khongorzul Bayanjargal.
