from parser import parse_code


examples = [

    # 1. Basic filter (shuuh)
    """
    oyutnuud |> shuuh(nas > 20)
    """,

    # 2. Select fields (songoh)
    """
    oyutnuud |> songoh(ner, nas)
    """,

    # 3. Map / transform (huvirgah)
    """
    oyutnuud |> huvirgah(nas * 2)
    """,

    # 4. Full pipeline (shuuh + songoh + huvirgah)
    """
    oyutnuud |> shuuh(nas > 18) |> songoh(ner) |> huvirgah(nas * 2)
    """,

    # 5. Using jagsaalt + bichleg (REAL DATA)
    """
    jagsaalt(
      bichleg(ner: Bat, nas: 21),
      bichleg(ner: Bold, nas: 19)
    ) |> shuuh(nas > 20)
    """,

    # 6. Full complex example (ALL features)
    """
    jagsaalt(
      bichleg(ner: Bat, nas: 21),
      bichleg(ner: Bold, nas: 19),
      bichleg(ner: Saraa, nas: 25)
    ) |> shuuh(nas > 20) |> songoh(ner, nas) |> huvirgah(nas * 2)
    """
]


for i, code in enumerate(examples, 1):
    print(f"\n===== EXAMPLE {i} =====")
    ast = parse_code(code)
    print(ast)