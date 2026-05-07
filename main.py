from parser import parse_core
from engine import Engine
from environment import get_global_env

text = """
jagsaalt(
  bichleg(ner: Bat, nas: 21),
  bichleg(ner: Bold, nas: 19),
  bichleg(ner: Saraa, nas: 25)
) |> shuuh(nas > 20) |> songoh(ner, nas) |> huvirgah(nas * 2)
"""

# 1. parse + desugar
ast = parse_core(text)

# 3. env
env = get_global_env()

# 4. engine
engine = Engine()
result = engine.eval(ast, env)

print("FINAL RESULT:")
print(result)