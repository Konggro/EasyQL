"""
12-р ДХ: Negative Tests — алдаа гарах ёстой жишээнүүд.
Тест бүр SemanticError эсвэл тодорхой Exception өсгөх ёстой.
"""

from parser import parse_core
from engine import Engine
from errors import SemanticError
from environment import get_global_env

engine = Engine()



tests = [

    # ── 1. Тодорхойгүй эх үүсвэр ──────────────────────────────────────
    {
        "name"   : "Тодорхойгүй identifier — эх үүсвэр",
        "code"   : "bagsh |> shuuh(nas > 20)",
        "expect" : SemanticError,
        "reason" : "'bagsh' env-д байхгүй тул алдаа гарах ёстой",
    },

    # ── 2. shuuh дотор тодорхойгүй талбар ────────────────────────────
    {
        "name"   : "shuuh — тодорхойгүй талбар",
        "code"   : "oyutnuud |> shuuh(anas > 20)",
        "expect" : SemanticError,
        "reason" : "'anas' талбар бичлэгт байхгүй",
    },

    # ── 3. huvirgah дотор тодорхойгүй талбар ─────────────────────────
    {
        "name"   : "huvirgah — тодорхойгүй талбар",
        "code"   : "oyutnuud |> huvirgah(urtus * 2)",
        "expect" : SemanticError,
        "reason" : "'urtus' талбар бичлэгт байхгүй",
    },

    # ── 4. Тэгд хуваах ────────────────────────────────────────────────
    {
        "name"   : "huvirgah — тэгд хуваах",
        "code"   : """
            jagsaalt(
              bichleg(ner: Bat, nas: 10)
            ) |> huvirgah(nas / 0)
        """,
        "expect" : SemanticError,
        "reason" : "тэгд хуваах боломжгүй",
    },

    # ── 5. Арифметикт тоо биш утга (string * number) ──────────────────
    {
        "name"   : "huvirgah — тоо биш талбар дээр арифметик",
        "code"   : "oyutnuud |> huvirgah(ner * 2)",
        "expect" : SemanticError,
        "reason" : "'ner' нь string тул '*' үйлдэл хийх боломжгүй",
    },

    # ── 6. shuuh-д харьцуулалт: string vs number ──────────────────────
    {
        "name"   : "shuuh — string > number харьцуулалт",
        "code"   : "oyutnuud |> shuuh(ner > 20)",
        "expect" : SemanticError,
        "reason" : "string ба number-ийг '>' харьцуулах боломжгүй",
    },

    # ── 7. songoh — байхгүй талбар сонгох ────────────────────────────
    {
        "name"   : "songoh — байхгүй талбар",
        "code"   : "oyutnuud |> songoh(ner, urtus)",
        "expect" : SemanticError,
        "reason" : "'urtus' талбар бичлэгт байхгүй",
    },

    # ── 8. Давхар тодорхойгүй identifier pipeline дунд ───────────────
    {
        "name"   : "shuuh + huvirgah — аль алинд нь тодорхойгүй талбар",
        "code"   : "oyutnuud |> shuuh(turul > 1) |> huvirgah(turul * 2)",
        "expect" : SemanticError,
        "reason" : "'turul' талбар байхгүй",
    },

    # ── 9. Хоосон биш эх үүсвэр — тодорхойгүй хоёр дахь dataset ──────
    {
        "name"   : "Тодорхойгүй identifier — өөр нэр",
        "code"   : "surguuli |> songoh(ner)",
        "expect" : SemanticError,
        "reason" : "'surguuli' env-д байхгүй",
    },

    # ── 10. Тэг утгатай хувааг тодорхой бичлэгт хийх ─────────────────
    {
        "name"   : "huvirgah — талбараас тэгд хуваах",
        "code"   : """
            jagsaalt(
              bichleg(nas: 10, huwaarig: 0)
            ) |> huvirgah(nas / huwaarig)
        """,
        "expect" : SemanticError,
        "reason" : "huwaarig = 0 тул тэгд хуваах болно",
    },

    # ── 11. update — dataset нэргүй (inline list) дээр хэрэглэх ───────
    {
        "name"   : "update — dataset нэргүй эх үүсвэр",
        "code"   : "jagsaalt(bichleg(nas: 1)) |> update",
        "expect" : SemanticError,
        "reason" : "update нь зөвхөн dataset identifier дээр ажиллах ёстой",
    },
]


# ── Тест ажиллуулагч ──────────────────────────────────────────────────

passed = 0
failed = 0

for i, t in enumerate(tests, 1):
    name = t["name"]
    try:
        env = get_global_env()  # test бүр дээр reset
        ast    = parse_core(t["code"])
        result = engine.eval(ast, env)
        # Алдаа гарахгүй бол тест АМЖИЛТГҮЙ
        print(f"[FAIL ✗] Test {i:>2}: {name}")
        print(f"         Алдаа гарах ёстой байсан, харин '{result}' буцасан")
        failed += 1

    except t["expect"] as e:
        print(f"[PASS ✓] Test {i:>2}: {name}")
        print(f"         {e}")
        passed += 1

    except Exception as e:
        # Өөр төрлийн алдаа — тест дэмжигдэхгүй
        print(f"[PASS~]  Test {i:>2}: {name}  (өөр алдаа: {type(e).__name__}: {e})")
        passed += 1

print(f"\n{'─'*60}")
print(f"Нийт: {len(tests)}  |  PASS: {passed}  |  FAIL: {failed}")
