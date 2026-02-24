# SemScript Grammar Reference — v0.1

SemScript is a compact semantic notation for encoding English propositions into minimal, machine- and human-readable strings. It preserves the core logical relationships of a sentence while aggressively removing grammatical filler.

---

## 1. Design Goals

- **Compactness**: Reduce token count by 40–70% vs. source English.
- **Faithfulness**: Preserve subject, predicate, object, and key modifiers.
- **Reversibility**: Enough structure to reconstruct approximate natural language.
- **Composability**: Expressions can be chained, nested, or combined.

---

## 2. Operators

| Symbol | Name              | Meaning                              | Example                          |
|--------|-------------------|--------------------------------------|----------------------------------|
| `→`    | Implication       | leads to / results in / causes       | `exercise→health↑`               |
| `←`    | Causation (reverse)| caused by / due to                  | `fever←infection`                |
| `:`    | Because/Therefore | causal explanation or consequence    | `A: B` = A because/therefore B  |
| `~`    | Contrast          | but / however / although             | `A~B` = A but B                  |
| `;`    | Conjunction       | and / also / additionally            | `A;B` = A and B                  |
| `↑`    | Increase          | increases / rises / grows            | `temp↑`                          |
| `↓`    | Decrease          | decreases / falls / drops            | `cost↓`                          |
| `≈`    | Approximation     | approximately / roughly / about      | `≈NUM=30%`                       |
| `≠`    | Inequality        | not equal to / differs from          | `A≠B`                            |
| `\|`   | Disjunction       | or / alternatively                   | `A\|B`                            |

---

## 3. Scoping Constructs

| Construct  | Purpose                                      | Example                        |
|------------|----------------------------------------------|--------------------------------|
| `[...]`    | Condition or context modifier                | `inflam↓[RA.pts]`              |
| `{...}`    | Metadata (source, confidence, date)          | `{src=Nature; conf=0.9}`       |
| `(...)`    | Function arguments or parameters             | `dosage(NUM=200mg; 2x.day)`    |

Brackets can be nested: `[ctx1[ctx2]]`

---

## 4. Entity Tags

Named entities are prefixed with a type tag followed by `=`:

| Tag       | Entity Type              | Example                      |
|-----------|--------------------------|------------------------------|
| `PERSON=` | People                   | `PERSON=Einstein`            |
| `ORG=`    | Organisations            | `ORG=Stanford`               |
| `LOC=`    | Locations (places, GPE)  | `LOC=Tokyo`                  |
| `DATE=`   | Dates and times          | `DATE=2024-01`               |
| `NUM=`    | Numeric values           | `NUM=42`, `NUM=30%`, `NUM=$1B`|

Compound entities use dot notation (no spaces): `ORG=Stanford.sci`, `PERSON=Dr.Smith`

---

## 5. Quantifiers

| Symbol | Meaning          | Example            |
|--------|------------------|--------------------|
| `∀`    | Universal (all)  | `∀patients: risk↓` |
| `∃`    | Existential (some)| `∃compound→cure`  |
| `¬`    | Negation (not)   | `¬resistance`      |

---

## 6. Temporal Markers

Time markers appear at the start of an expression:

| Marker  | Meaning             | Example                         |
|---------|---------------------|---------------------------------|
| `[T-1]` | Past tense context  | `[T-1] res→discovery`          |
| `[T0]`  | Present / timeless  | `[T0] law→constant`            |
| `[T+1]` | Future tense        | `[T+1] temp↑NUM=2C`            |

---

## 7. Pointer Variables

For repeated entities, assign a short variable at first mention:

```
x=ORG=Stanford; x.sci→x.result
```

Variables are lowercase single letters (`x`, `y`, `z`) or short abbreviations.

---

## 8. Dot Notation (Compound Tokens)

Multi-word concepts are joined with `.` (no spaces):

- `rheumatoid arthritis` → `RA` or `rheum.arth`
- `long-term memory` → `LTM`
- `immune system` → `immune.sys`
- `Stanford scientists` → `ORG=Stanford.sci`

Common domain abbreviations are permitted when unambiguous in context.

---

## 9. Compression Rules (Applied in Order)

1. **Entity tag injection**: Named entities → `TAG=Value`
2. **Causal substitution**: "because", "therefore", "causes", "leads to" → `:`
3. **Contrast substitution**: "but", "however", "although", "whereas" → `~`
4. **Scalar substitution**: increase verbs → `↑`; decrease verbs → `↓`
5. **Article removal**: "a", "an", "the" → (deleted)
6. **Preposition removal**: inferrable prepositions (of, in, at, with...) → (deleted)
7. **Dependency triple**: `subject → ROOT_verb → object` → `subj.verb.obj`
8. **Contextual modifiers**: adverbial/prepositional phrases → `[...]`
9. **Temporal inference**: tense detected → prepend `[T-1]` / `[T+1]`
10. **Pointer assignment**: repeated entities → variable binding

---

## 10. Operator Precedence (high → low)

1. Entity tags (`TAG=...`)
2. Negation (`¬`)
3. Quantifiers (`∀`, `∃`)
4. Scalar operators (`↑`, `↓`)
5. Implication (`→`, `←`)
6. Conjunction (`;`)
7. Disjunction (`|`)
8. Contrast (`~`)
9. Causal (`:`)

---

## 11. Grammar (EBNF Sketch)

```ebnf
expression  ::= temporal? proposition (operator proposition)*
temporal    ::= "[T-1]" | "[T0]" | "[T+1]"
proposition ::= entity | token | quantified | negated | scoped
quantified  ::= ("∀" | "∃") proposition
negated     ::= "¬" proposition
scoped      ::= proposition "[" expression "]"
              | proposition "{" metadata "}"
              | proposition "(" arguments ")"
entity      ::= tag "=" identifier
tag         ::= "PERSON" | "ORG" | "LOC" | "DATE" | "NUM"
identifier  ::= (ALPHA | DIGIT | "." | "-")+
token       ::= (ALPHA | DIGIT | "." | "_")+
operator    ::= "→" | "←" | ":" | "~" | ";" | "↑" | "↓"
              | "≈" | "≠" | "|"
metadata    ::= key "=" value (";" key "=" value)*
arguments   ::= expression (";" expression)*
```

---

## 12. Examples

### Scientific claim
```
English:   Scientists at Stanford discovered that a new compound reduces 
           inflammation in patients with rheumatoid arthritis.
SemScript: ORG=Stanford.sci→compound.new: inflam↓[RA.pts]
```

### Causal chain
```
English:   Deforestation reduces biodiversity and accelerates climate change 
           by releasing stored carbon.
SemScript: deforest→biodiv↓; climate.change↑: carbon.release
```

### Comparative
```
English:   Electric vehicles are approximately three times more efficient 
           than internal combustion engine cars.
SemScript: EV≈NUM=3x.efficient~ICE.car
```

### Instruction
```
English:   Back up your data before performing the system update to avoid 
           data loss.
SemScript: backup.data[T-1 sys.update]: ¬data.loss
```

### News headline
```
English:   The Federal Reserve raised interest rates by a quarter point 
           to combat rising inflation.
SemScript: ORG=Fed.Reserve→rate.int↑NUM=0.25pt: inflat↑↓
```

---

## 13. Versioning

This document describes SemScript v0.1. Future versions may introduce:
- Modal operators (`◇` possible, `□` necessary)
- Confidence scores `{conf=0.8}`
- Cross-reference linking between propositions
- Formal ontology alignment (WordNet / Wikidata IDs)

---

*SemScript is part of the OpenClaw semantic toolkit.*
