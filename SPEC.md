# EasyQL — Монгол Өгөгдлийн Pipeline Хэлний Тодорхойлолт

**Хэлний нэр:** EasyQL  
**Хувилбар:** 1.2  
**Баг 1 — Өгөгдлид суурилсан хэл (Data-centric language)**

---

## 1. Хэлний зорилго ба хэрэглээний хүрээ

EasyQL нь бүртгэл (record)-үүдийн жагсаалт дээр дараалсан хувиргалт хийхэд зориулагдсан **pipeline-д суурилсан хэл** юм.

**Зорилго:** Өгөгдлийг шүүх, сонгох, хувиргах, шинэчлэх үйлдлийг pipeline хэлбэрээр хэлхэж, уншихад хялбар, тодорхой синтакстай байх.

**Хэрэглээний хүрээ:**
- Оюутны бүртгэл, ажилчдын жагсаалт гэх мэт жижиг өгөгдлийн багцыг боловсруулах
- Шүүлт (`shuuh`), проекц (`songoh`), хувиргалт (`huvirgah`), шинэчлэлт (`update`) дараалсан хийх
- Web UI-аар дамжуулан интерактив байдлаар ашиглах

---

## 2. Дизайн сонголтууд ба үндэслэл

| Асуулт | Шийдэл | Шалтгаан |
|--------|--------|----------|
| State ашиглах эсэх? | **Зөвхөн `update`-ээр** | Pipeline нь stateless боловч `update` нь dataset-ийг шинэчилдэг side-effect |
| Control flow байх эсэх? | **Үгүй** | Шүүлт нь `shuuh` операцаар хийгддэг тул `if/else` хэрэггүй |
| Static typing байх эсэх? | **Байхгүй** | Динамик шалгалттай — record-ийн талбарын төрлийг ажиллах үед шалгана |
| Recursion/давталт байх эсэх? | **Үгүй** | Pipeline операцууд нь бүх мөрөнд автоматаар хэрэглэгддэг |

---

## 3. Синтакс ба Грамматик

### 3.1 EBNF тодорхойлолт

```
pipeline      ::= source ("|>" operation)*
source        ::= IDENTIFIER | list
operation     ::= shuuh | songoh | huvirgah | update

shuuh         ::= "shuuh"    "(" condition ")"
songoh        ::= "songoh"   "(" fields ")"
huvirgah      ::= "huvirgah" "(" huvirgah_arg ")"
update        ::= "update"

huvirgah_arg  ::= IDENTIFIER ">>" expression   -- талбарын утга солих
               |  expression                    -- бүх мөрийг хувиргах

fields        ::= IDENTIFIER ("," IDENTIFIER)*
condition     ::= expression comparator expression
comparator    ::= ">" | "<" | "==" | ">=" | "<="

expression    ::= term
               | expression "+" term
               | expression "-" term
term          ::= factor
               | term "*" factor
               | term "/" factor
factor        ::= IDENTIFIER | NUMBER | STRING | record_access | "(" expression ")"
record_access ::= IDENTIFIER "." IDENTIFIER

list          ::= "jagsaalt" "(" (value ("," value)*)? ")"
record        ::= "bichleg"  "(" (pair  ("," pair)* )? ")"
pair          ::= IDENTIFIER ":" value
value         ::= NUMBER | IDENTIFIER | record | list
```

### 3.2 Precedence (давуу эрх)

| Давхарга | Операторууд | Холбоо |
|----------|-------------|--------|
| 1 (хамгийн бага) | `+`, `-` | Зүүн |
| 2 | `*`, `/` | Зүүн |
| 3 (хамгийн их) | `(...)`, утга | — |

`+` оператор тоон нэмэлт болон мөрийн залгалт (string concatenation) хоёуланд ажиллана.

### 3.3 Жишээ программ

```
-- Оюутны насаар шүүж нэрийг гаргах
oyutnuud |> shuuh(nas > 20) |> songoh(ner)

-- Нэрийг шинэ утгаар солиод dataset-т буцаан хадгалах
oyutnuud |> shuuh(ner == "Bat") |> huvirgah(ner >> "Baatar") |> update

-- Нэр овгийг нийлүүлэх
oyutnuud |> huvirgah(ner + " " + ovog)

-- Насыг 10-аар нэмэх (талбар хэвээр үлдэнэ)
oyutnuud |> huvirgah(nas >> nas + 10) |> update

-- Inline жагсаалтаас хувиргалт
jagsaalt(
  bichleg(ner: Bat, nas: 21),
  bichleg(ner: Bold, nas: 19)
) |> shuuh(nas > 20) |> huvirgah(nas * 2)
```

---

## 4. AST (Abstract Syntax Tree)

### 4.1 Хоёр давхаргат AST

EasyQL нь **Surface AST** ба **Core AST** гэсэн хоёр давхаргатай:

| Давхарга | Файл | Үүрэг |
|----------|------|-------|
| Surface AST | `ast_nodes.py` | Parser үүсгэдэг, гадар синтаксийг тусгана |
| Core AST | `core_ast.py` | Desugar хийсний дараах цөм хэл |
| Desugar pass | `desugar.py` | Surface → Core хувиргалт |

### 4.2 Surface AST зангилаанууд

```
PipelineNode(source, operations: list)
│
├── Source nodes:
│   ├── IdentifierNode(name: str)         -- dataset нэр
│   └── ListNode(items: list)             -- jagsaalt(...)
│
├── Operation nodes:
│   ├── FilterNode(condition)             -- shuuh(...)
│   ├── SelectNode(fields: list)          -- songoh(...)
│   ├── MapNode(expr)                     -- huvirgah(...)
│   │   └── expr нь FieldAssignNode эсвэл expression байна
│   ├── FieldAssignNode(field: str, expr) -- huvirgah(f >> expr)
│   └── UpdateNode()                      -- update
│
├── Expression nodes:
│   ├── BinOpNode(left, op: str, right)   -- арифметик / харьцуулалт
│   ├── IdentifierNode(name: str)         -- талбарын нэр
│   ├── NumberNode(value: int)
│   ├── StringLitNode(value: str)
│   └── AccessNode(obj, field)            -- obj.field
│
└── Data nodes:
    ├── RecordNode(pairs: list[(k,v)])    -- bichleg(...)
    └── ListNode(items: list)             -- jagsaalt(...)
```

### 4.3 Core AST зангилаанууд

```
Pipeline(source, operations: list)
│
├── Source / Literal nodes:
│   ├── DatasetRef(name: str)             -- dataset нэрлэх эх үүсвэр
│   ├── ListLit(items: list)              -- inline жагсаалт
│   ├── RecordLit(pairs: list[(str,node)])-- inline бичлэг
│   ├── NumberLit(value: int)
│   └── StringLit(value: str)
│
├── Operation nodes:
│   ├── Filter(condition)                 -- shuuh
│   ├── Select(fields: list[str])         -- songoh
│   ├── Map(expr)                         -- huvirgah(expr)
│   ├── FieldAssign(field: str, expr)     -- huvirgah(f >> expr)
│   └── Update()                          -- update
│
└── Expression nodes:
    ├── FieldRef(name: str)               -- record талбарын нэр
    ├── BinOp(left, op: str, right)       -- арифметик / харьцуулалт
    ├── NumberLit(value: int)
    ├── StringLit(value: str)
    └── Access(obj, field: str)           -- obj.field хандалт
```

### 4.4 Surface AST дүрслэл — жишээ

Оролт:
```
oyutnuud |> shuuh(nas > 20) |> huvirgah(ner >> "Baatar") |> update
```

```
PipelineNode
├── source: IdentifierNode("oyutnuud")
└── operations:
    ├── [0] FilterNode
    │       └── condition: BinOpNode
    │               ├── left:  IdentifierNode("nas")
    │               ├── op:    ">"
    │               └── right: NumberNode(20)
    ├── [1] MapNode
    │       └── expr: FieldAssignNode
    │               ├── field: "ner"
    │               └── expr:  StringLitNode("Baatar")
    └── [2] UpdateNode
```

### 4.5 Core AST дүрслэл — ижил жишээ

Desugar хийсний дараа:

```
Pipeline
├── source: DatasetRef("oyutnuud")
└── operations:
    ├── [0] Filter
    │       └── condition: BinOp
    │               ├── left:  FieldRef("nas")
    │               ├── op:    ">"
    │               └── right: NumberLit(20)
    ├── [1] FieldAssign
    │       ├── field: "ner"
    │       └── expr:  StringLit("Baatar")
    └── [2] Update
```

### 4.6 huvirgah-ийн хоёр хэлбэр

**Хэлбэр 1:** `huvirgah(expr)` — бүх мөрийг илэрхийллийн утгаар орлуулна

```
-- Оролт: oyutnuud |> huvirgah(nas + 3)
Pipeline
└── Map
    └── BinOp(FieldRef("nas"), "+", NumberLit(3))
-- Гаралт: [24, 22, 28]   ← record биш, скаляр жагсаалт
```

**Хэлбэр 2:** `huvirgah(field >> expr)` — зөвхөн тухайн талбарыг солино, бусад талбар хэвээр үлдэнэ

```
-- Оролт: oyutnuud |> huvirgah(nas >> nas + 3)
Pipeline
└── FieldAssign(field="nas", expr=BinOp(FieldRef("nas"), "+", NumberLit(3)))
-- Гаралт: [{ner:"Bat", nas:24}, {ner:"Bold", nas:22}, ...]
```

---

## 5. Desugar: Surface → Core

`desugar.py` нь Surface AST-г Core AST болгох хувиргалтыг хийнэ. Энэ нь зөвхөн синтактик хувиргалт биш — **семантик ялгааг тодорхой болгодог** pass юм.

Surface AST дахь `IdentifierNode` нь гурван өөр семантик утгатай байж болно:

| Байрлал | Семантик утга | Core AST болгох |
|---------|---------------|-----------------|
| Pipeline-ийн эх үүсвэр | Dataset нэр (GlobalEnv дотор хайна) | `DatasetRef` |
| Expression дотор | Record-ийн талбарын нэр (мөрийн context дотор хайна) | `FieldRef` |
| Record value (`bichleg(ner: Bat)`) | String утга (identifier биш) | `StringLit` |

Энэ ялгааг **контекстийн дагуу** desugar pass салгадаг тул Core AST дахь зангилаа бүр өөрийн семантик утгыг тодорхой илэрхийлдэг. Engine нь Core AST-г гүйцэтгэхдээ энэ ялгааг мэддэг болж хялбар ажилладаг.

---

## 6. Семантик

### 6.1 Семантикийн загвар: Юу дээр суурилсан бэ?

EasyQL нь **environment-passing, value-oriented pipeline semantics** дээр суурилсан. Энэ нь дараах гурван зарчмыг баримталдаг:

**а) Утга дамжуулах (value semantics)**
Pipeline-ийн операц бүр оролтоо өөрчлөхгүй, шинэ утга буцаана. Жишээлбэл `shuuh` операц нь эх жагсаалтаас мөр устгадаггүй — тохирох мөрүүдийг шинэ жагсаалтад хуулж буцаана. Эх өгөгдөл хэвээр үлдэнэ.

**б) Орчин (environment)**
`GlobalEnv` нь dataset-ийн агуулах юм — нэрнээс жагсаалт руу харагддаг dictionary:
```
GlobalEnv = { "oyutnuud": [{ner:"Bat", nas:21}, ...], "baraa": [...], ... }
```
Pipeline ажиллах үед энэ `env`-г уншина. `update` операц л `env`-г өөрчилдэг цорын ганц тохиолдол.

**в) Record-центрик гүйцэтгэл**
`shuuh`, `songoh`, `huvirgah` гурав бүгд **list[record]** дээр ажилладаг. Операц бүр input-аа list[record] гэж хүлээнэ, output-аа list[record] (эсвэл list[scalar]) болгон буцаана. Энэ нь pipeline-ийн операцуудыг хооронд нь чөлөөтэй холбох боломжийг олгодог.

### 6.2 Өгөгдлийн домайн (Value domain)

```
Value  ::= Scalar | Record | List
Scalar ::= int | float | str | bool
Record ::= { field_name: Value, ... }
List   ::= [ Value, ... ]
```

Операц бүр **Value**-г хүлээн авч **Value** буцаана гэж тодорхойлогддог. Тиймээс операцуудыг математикийн функц шиг үзэж болно: `f: Value → Value`.

### 6.3 Pipeline-ийн гүйцэтгэлийн загвар

Pipeline `src |> op₁ |> op₂ |> ... |> opₙ` нь **функц бүрчлэн хэрэглэх (function composition)** юм:

```
result = opₙ( opₙ₋₁( ... op₁( eval_source(src, env) ) ... ) )
```

Энэ нь:
- Эх үүсвэрийг эхлээд evaluate хийнэ
- Дараа нь операцуудыг **зүүнээс баруун** тийш дараалан хэрэглэнэ
- Нэг операцийн гаралт дараагийн операцийн оролт болно

**Source evaluation:**
```
eval_source(DatasetRef("oyutnuud"), env) = env["oyutnuud"]
eval_source(ListLit([...]), env)         = [ eval_value(v) for v in items ]
```

Identifier-г source контекстэд олдохгүй бол `SemanticError` өсгөнө — runtime-д мэдэгдэнэ (static-д мэдэхгүй, учир нь env-ийн агуулга compile-time-д тодорхойгүй).

### 6.4 Формаль семантикийн дүрмүүд

```
eval(src |> op₁ |> ... |> opₙ, env) = opₙ(...op₁(eval(src, env))...)

eval(DatasetRef(name), env)   = env[name]
eval(ListLit([r₁..rₙ]), env)  = [eval(r₁,env), ..., eval(rₙ,env)]

eval(Filter(cond), rows)      = [r ∈ rows | eval_expr(cond, r) = true]
eval(Select([f₁..fₖ]), rows)  = [{f₁:r[f₁]..fₖ:r[fₖ]} for r in rows]
eval(Map(expr), rows)         = [eval_expr(expr, r) for r in rows]
eval(FieldAssign(f, e), rows) = [{...r, f: eval_expr(e, r)} for r in rows]
eval(Update, rows)            → env[source_name] := rows  (side-effect)

eval_expr(NumberLit(n), _)    = n
eval_expr(StringLit(s), _)    = s
eval_expr(FieldRef(x), r)     = r[x]
eval_expr(BinOp(a,op,b), r)   = eval_expr(a,r) op eval_expr(b,r)
eval_expr(Access(obj,f), r)   = eval_expr(obj,r)[f]
```

### 6.5 Операц бүрийн нарийвчилсан семантик

#### `shuuh(condition)` — Шүүлт

**Зорилго:** Нөхцөлийг хангасан мөрүүдийг л үлдээнэ.

```
eval(Filter(cond), rows) = [ r ∈ rows | eval_expr(cond, r) = true ]
```

Гүйцэтгэлийн логик:
1. `rows`-ын мөр бүрд `eval_expr(cond, r)` дуудна
2. Үр дүн `bool` байх ёстой — `bool` биш бол `SemanticError`
3. `true` гарвал тухайн мөрийг үр дүнд оруулна, `false` бол алгасна

SemanticError тохиолдлууд:
- Мөр нь `dict` биш бол (скаляр жагсаалт дээр `shuuh` дуудвал)
- Нөхцөл `bool` биш утга буцаавал

---

#### `songoh(f₁, f₂, ...)` — Проекц

**Зорилго:** Зөвхөн заасан талбаруудыг үлдээж, бусдыг хасна.

```
eval(Select([f₁..fₖ]), rows) = [ {f₁: r[f₁], ..., fₖ: r[fₖ]} for r in rows ]
```

Гүйцэтгэлийн логик:
1. Дор хаяж нэг талбар заасан байх ёстой (static шалгалтаар баригддаг)
2. Мөр бүрд заасан талбаруудыг шинэ dict-д хуулна
3. Талбар байхгүй бол `SemanticError`

**Онцлог:** `songoh` дараа schema хумигдана. Дараагийн `shuuh` эсвэл `huvirgah` дотор хасагдсан талбарыг ашиглавал runtime-д (inline list бол static-д ч) алдаа гарна.

---

#### `huvirgah(expr)` — Хувиргалт: Map хэлбэр

**Зорилго:** Мөр бүрийг илэрхийллийн утгаар орлуулна. Record → Scalar болно.

```
eval(Map(expr), rows) = [ eval_expr(expr, r) for r in rows ]
```

Гүйцэтгэлийн логик:
1. Мөр бүрийг `env` болгон `eval_expr` дуудна
2. Гаралт нь жагсаалт боловч элемент нь record биш, скаляр байна
3. Дараа нь `shuuh` эсвэл `songoh` дуудвал "мөр нь dict биш" гэсэн алдаа гарна — энэ нь зориудын хязгаарлалт

---

#### `huvirgah(field >> expr)` — Хувиргалт: FieldAssign хэлбэр

**Зорилго:** Мөр бүрийн тодорхой талбарыг орлуулж, бусад талбарыг хэвээр үлдээнэ.

```
eval(FieldAssign(f, expr), rows) = [ {...r, f: eval_expr(expr, r)} for r in rows ]
```

Гүйцэтгэлийн логик:
1. Мөр бүрийг `dict(r)` хуулна — эх мөрийг гэмтээхгүй
2. Хуулсан dict-ийн `f` талбарыг `eval_expr(expr, r)` утгаар дарж бичнэ
3. `f` урьд нь байгаагүй шинэ талбар байж болно — энэ нь зөвшөөрөгддөг
4. Гаралт нь бүтэн record жагсаалт хэвээр байна → дараагийн `shuuh`, `songoh`, `update` цуваагаар ажиллах боломжтой

**Map-тай харьцуулалт:**

| Шинж | `huvirgah(expr)` | `huvirgah(f >> expr)` |
|------|------------------|-----------------------|
| Гаралтын төрөл | скаляр жагсаалт | record жагсаалт |
| Бусад талбар | алга болно | хэвээр үлдэнэ |
| Дараа `update` хийх боломж | зөвхөн тоон талбартай бол | тийм |
| Дараа `shuuh` хийх боломж | үгүй | тийм |

---

#### `update` — Шинэчлэлт (Side-effect операц)

**Зорилго:** Pipeline-ийн үр дүнг эх dataset-д буцаан бичнэ.

```
eval(Update, rows, env, source_name) →
  env[source_name] := rows     (side-effect)
  return rows
```

`update` нь **цорын ганц impure операц** юм. Бусад операцууд бүгд функциональ (side-effect-гүй) боловч `update` нь `GlobalEnv`-г өөрчилдөг.

**Хоёр тохиолдол:**

*Тохиолдол A — record жагсаалт:*
Pipeline нь record жагсаалт буцаасан бол (FieldAssign эсвэл Filter/Select-ийн дараа) тэр жагсаалтыг шууд dataset болгон хадгална.

*Тохиолдол B — скаляр жагсаалт:*
Pipeline нь скаляр жагсаалт буцаасан бол (Map-ийн дараа) эх dataset-ийн тоон талбарт шинэ утгуудыг оноона. Мөрийн тоо яг таарах ёстой.

Хязгаарлалтууд:
- Эх үүсвэр нь dataset нэр (identifier) байх ёстой — inline `jagsaalt(...)` дээр `update` ажиллахгүй
- Скаляр жагсаалт бол мөрийн тоо эх dataset-тэй тэнцүү байх ёстой

### 6.6 Expression Evaluation — Илэрхийллийн семантик

`eval_expr(expr, record)` нь нэг мөрийн контекстэд ажилладаг:

```
eval_expr(NumberLit(n), r)     = n
eval_expr(StringLit(s), r)     = s
eval_expr(FieldRef(x),  r)     = r[x]            -- r дотор x байхгүй бол алдаа
eval_expr(BinOp(a,op,b), r)    = eval_expr(a,r) [op] eval_expr(b,r)
eval_expr(Access(obj, f), r)   = eval_expr(obj,r)[f]   -- nested record хандалт
```

**BinOp семантик:**

*Арифметик (`-`, `*`, `/`):* Хоёр тал `int` эсвэл `float` байх ёстой. Биш бол `SemanticError`. Тэгд хуваах бол `SemanticError`.

*Нэмэлт/залгалт (`+`):* Хоёр тал **ижил төрлийн** тоо эсвэл мөр байх ёстой. Тоо + тоо = нэмэлт. Мөр + мөр = залгалт. Тоо + мөр = `SemanticError`.

*Харьцуулалт (`>`, `<`, `==`, `>=`, `<=`):* `bool` буцаана. `==` бол ямар ч төрлийн хооронд хийж болно. Бусад (`>`, `<` гэх мэт) бол хоёр тал ижил төрлийн байх ёстой.

### 6.7 `+` оператор

| Зүүн тал | Баруун тал | Үр дүн |
|----------|------------|--------|
| тоо | тоо | нэмэлт |
| мөр | мөр | залгалт (concatenation) |
| өөр төрөл | өөр төрөл | SemanticError |

### 6.8 Алдааны тохиолдлууд

| Нөхцөл | Алдаа |
|--------|-------|
| Тодорхойгүй dataset нэр | SemanticError |
| `shuuh` нөхцөл boolean биш | SemanticError |
| Байхгүй талбарт хандах | SemanticError |
| Тэгд хуваах | SemanticError |
| `+` операнд төрөл тохирохгүй | SemanticError |
| `update` inline list дээр | SemanticError |
| `update` скаляр жагсаалтын мөр тоо таарахгүй | SemanticError |
| Скаляр жагсаалт дээр `shuuh` дуудах | SemanticError |

---

## 7. Static Semantics

### 7.1 Static ба Runtime семантикийн хэлхээ

EasyQL нь **хоёр шатлалтай семантик шалгалт** хийдэг:

```
Эх код
  ↓ parse
Surface AST
  ↓ desugar
Core AST
  ↓ static_check     ← compile-time шалгалт
  ↓ eval             ← runtime шалгалт
Үр дүн
```

**Static шалгалт (compile-time):**
- Бүтцийн хүчинтэй байдал (операц байх ёстой зангилааны төрлүүд)
- `songoh`-ийн талбарын тоо
- Inline жагсаалтаас schema inference → алдагдсан талбар
- `update`-ийн эх үүсвэр dataset нэр мөн эсэх

**Runtime шалгалт:**
- Dataset нэр env-д байгаа эсэх
- Мөр бүрийн талбар байгаа эсэх
- Арифметикийн төрлийн тохирол
- `shuuh` нөхцөлийн boolean байдал
- Тэгд хуваах

**Зорилго:** Static шалгалт нь **програмчлагчийн алдааг эрт илрүүлнэ** (ялангуяа inline жагсаалттай ажиллахад). Runtime шалгалт нь **dataset-ийн агуулгаас хамаарах алдааг** илрүүлнэ.

| Нөхцөл | Static (compile) | Runtime (eval) |
|--------|-----------------|----------------|
| Inline жагсаалтаас байхгүй талбар ашиглах | ✅ илрүүлнэ | ✅ илрүүлнэ |
| Dataset ref-ийн талбар | ❌ (runtime мэдэгдэнэ) | ✅ илрүүлнэ |
| Тэгд хуваах | ❌ (утга runtime-д тодорхойлогдоно) | ✅ илрүүлнэ |
| Буруу оператор | ✅ илрүүлнэ | ✅ илрүүлнэ |
| `update` inline list дээр | ✅ илрүүлнэ | ✅ илрүүлнэ |

### 7.2 Static шалгах зүйлс

`eval` ажиллахаас өмнө `static_check.py` дараахийг шалгана:

1. Дээд зангилаа `Pipeline` байх ёстой
2. `songoh`-д дор хаяж нэг талбар заасан байх ёстой
3. Операторууд хүчинтэй байх ёстой
4. `update` нь dataset ref дээр л ажиллах ёстой
5. **Schema inference** — inline `jagsaalt` бол талбарын нэрсийг мэдэж compile-time шалгана
6. `FieldAssign` дотор ашигласан талбар schema-д байгааг шалгана

### 7.2 Static шалгалтын нөлөө schema-д

| Операц | Schema-д үзүүлэх нөлөө |
|--------|------------------------|
| `shuuh` | өөрчлөгдөхгүй |
| `songoh(f1,f2)` | зөвхөн `{f1, f2}` үлдэнэ |
| `huvirgah(expr)` | `None` болно (скаляр гаралт) |
| `huvirgah(f >> expr)` | `f` нэмэгдэнэ (шинэ талбар байж болно) |
| `update` | өөрчлөгдөхгүй |

---

## 8. Tests & Tooling

### 8.1 Тест suite

| Файл | Тоо | Агуулга |
|------|-----|---------|
| `tests.py` | 12 | Positive tests — зөв ажиллах ёстой жишээнүүд |
| `negative_tests.py` | 10 | Negative tests — SemanticError гарах ёстой жишээнүүд |
| `run_tests.py` | — | Нэг командаар бүгдийг ажиллуулах runner |

### 8.2 CLI хэрэгсэл

```bash
./mylang run example.ml      # Файл ажиллуулж үр дүн хэвлэх
./mylang check example.ml    # Compile-time static шалгалт
python run_tests.py          # Бүх тест ажиллуулах
python app.py                # Web UI нээх (http://localhost:5000)
```

### 8.3 Web UI

`app.py` нь Flask-д суурилсан web интерфэйс юм:
- Зүүн дээр: код бичих editor
- Зүүн доор: dataset нэмэх builder
- Баруун дээр: pipeline-ийн үр дүн
- Баруун доор: dataset-ийн одоогийн төлөв (автоматаар шинэчлэгдэнэ)

---

## 9. Санаатайгаар оруулаагүй элементүүд

| Элемент | Шалтгаан |
|---------|---------|
| `if/else` control flow | `shuuh` операц хангалттай |
| Variable assignment | Pipeline нь хувиргалтад, хадгалалтад биш чиглэнэ |
| Function definition | Pipeline операцууд хэлний бүтцэд тодорхойлогдсон |
| Recursion / loop | Pipeline бүх мөрөнд автоматаар хэрэглэгддэг |
| Static typing | Динамик өгөгдлийн боловсруулалтад зориулсан |
| Nested pipeline | Хялбар байлгахын тулд нэг pipeline дараалал л дэмжинэ |
