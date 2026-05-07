"""
11-р ДХ: MVP Positive Tests  (≥10)
Interpreter: Engine (tree-walking, environment-based)
"""

from parser import parse_core
from engine import Engine
from environment import get_global_env

engine = Engine()

# env["oyutnuud"] = [
#   {"ner": "Bat",   "nas": 21},
#   {"ner": "Bold",  "nas": 19},
#   {"ner": "Saraa", "nas": 25},
# ]

tests = [

    # ── 1. Зөвхөн шүүлт ────────────────────────────────────────────────
    {
        "name": "shuuh — nas > 20",
        "code": "oyutnuud |> shuuh(nas > 20)",
        "expect": [
            {"ner": "Bat",   "nas": 21},
            {"ner": "Saraa", "nas": 25},
        ],
    },

    # ── 2. Зөвхөн проекц ───────────────────────────────────────────────
    {
        "name": "songoh — ner, nas",
        "code": "oyutnuud |> songoh(ner, nas)",
        "expect": [
            {"ner": "Bat",   "nas": 21},
            {"ner": "Bold",  "nas": 19},
            {"ner": "Saraa", "nas": 25},
        ],
    },

    # ── 3. Зөвхөн хувиргалт ────────────────────────────────────────────
    {
        "name": "huvirgah — nas * 2",
        "code": "oyutnuud |> huvirgah(nas * 2)",
        "expect": [42, 38, 50],
    },

    # ── 4. Шүүлт → проекц ─────────────────────────────────────────────
    {
        "name": "shuuh + songoh",
        "code": "oyutnuud |> shuuh(nas > 18) |> songoh(ner)",
        "expect": [
            {"ner": "Bat"},
            {"ner": "Bold"},
            {"ner": "Saraa"},
        ],
    },

    # ── 5. Шүүлт → хувиргалт ──────────────────────────────────────────
    {
        "name": "shuuh + huvirgah",
        "code": "oyutnuud |> shuuh(nas > 20) |> huvirgah(nas * 2)",
        "expect": [42, 50],
    },

    # ── 6. Бүтэн pipeline (шүүлт → проекц → хувиргалт) ───────────────
    {
        "name": "shuuh + songoh + huvirgah",
        "code": "oyutnuud |> shuuh(nas > 18) |> songoh(ner, nas) |> huvirgah(nas * 2)",
        "expect": [42, 38, 50],
    },

    # ── 7. Inline jagsaalt + шүүлт ────────────────────────────────────
    {
        "name": "jagsaalt |> shuuh",
        "code": """
            jagsaalt(
              bichleg(ner: Bat, nas: 21),
              bichleg(ner: Bold, nas: 19)
            ) |> shuuh(nas > 20)
        """,
        "expect": [{"ner": "Bat", "nas": 21}],
    },

    # ── 8. Inline jagsaalt + проекц ───────────────────────────────────
    {
        "name": "jagsaalt |> songoh",
        "code": """
            jagsaalt(
              bichleg(ner: Bat, nas: 21),
              bichleg(ner: Bold, nas: 19)
            ) |> songoh(ner)
        """,
        "expect": [{"ner": "Bat"}, {"ner": "Bold"}],
    },

    # ── 9. Inline jagsaalt + хувиргалт ────────────────────────────────
    {
        "name": "jagsaalt |> huvirgah",
        "code": """
            jagsaalt(
              bichleg(ner: Bat,   nas: 21),
              bichleg(ner: Saraa, nas: 25)
            ) |> huvirgah(nas * 2)
        """,
        "expect": [42, 50],
    },

    # ── 10. Бүтэн жишээ — inline jagsaalt, бүх операц ────────────────
    {
        "name": "jagsaalt |> shuuh |> songoh |> huvirgah (full)",
        "code": """
            jagsaalt(
              bichleg(ner: Bat,   nas: 21),
              bichleg(ner: Bold,  nas: 19),
              bichleg(ner: Saraa, nas: 25)
            ) |> shuuh(nas > 20) |> songoh(ner, nas) |> huvirgah(nas * 2)
        """,
        "expect": [42, 50],
    },

    # ── 11. nas < 21 шүүлт ────────────────────────────────────────────
    {
        "name": "shuuh — nas < 21",
        "code": "oyutnuud |> shuuh(nas < 21)",
        "expect": [{"ner": "Bold", "nas": 19}],
    },

    # ── 12. Нэмэлт хувиргалт nas + 10 ────────────────────────────────
    {
        "name": "huvirgah — nas + 10",
        "code": "oyutnuud |> huvirgah(nas + 10)",
        "expect": [31, 29, 35],
    },

    # ── 13. update — dataset-ийг хувиргасан утгаар нь overwrite хийх ──
    {
        "name": "update — oyutnuud overwrite",
        "code": "oyutnuud |> huvirgah(nas * 2) |> update",
        "expect": [
            {"ner": "Bat", "nas": 42},
            {"ner": "Bold", "nas": 38},
            {"ner": "Saraa", "nas": 50},
        ],
        "post_env": {
            "oyutnuud": [
                {"ner": "Bat", "nas": 42},
                {"ner": "Bold", "nas": 38},
                {"ner": "Saraa", "nas": 50},
            ]
        },
    },
]


# ── Тест ажиллуулагч ──────────────────────────────────────────────────

passed = 0
failed = 0

for i, t in enumerate(tests, 1):
    try:
        env = get_global_env()  # test бүр дээр тусгаарлаж reset хийнэ
        ast    = parse_core(t["code"])
        result = engine.eval(ast, env)
        ok     = result == t["expect"]

        status = "PASS ✓" if ok else "FAIL ✗"
        print(f"[{status}] Test {i:>2}: {t['name']}")

        if ok and "post_env" in t:
            for k, v in t["post_env"].items():
                ok = ok and (env.get(k) == v)

        if not ok:
            print(f"         Хүлээсэн : {t['expect']}")
            print(f"         Авсан    : {result}")
            failed += 1
        else:
            passed += 1

    except Exception as e:
        print(f"[ERROR]  Test {i:>2}: {t['name']}")
        print(f"         {e}")
        failed += 1

print(f"\n{'─'*50}")
print(f"Нийт: {len(tests)}  |  PASS: {passed}  |  FAIL: {failed}")
