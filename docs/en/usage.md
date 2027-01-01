# Coverage, input, and command line

:jp: [日本語版](../ja/usage.md)

## What it writes

- Atomic schedules (FR, VR, RR, FI, VI, RI, FT, VT, RT, and EXT/CRF), compound schedules (`Conc`, `Alt`, `Conj`, `Chain`, `Tand`, `Mult`, `Mix`, `Overlay`, `Interpolate`), DRL / DRH / DRO, progressive ratio, second-order schedules, limited hold, aversive procedures, adjusting and interlocking schedules, matching-to-sample and go/no-go, respondent procedures, and multi-phase designs.
- Changeover delay, fixed-ratio changeover, limited hold, blackout, and reinforcement delay are written as sentences.
- `Mult` and `Chain` components are described as signaled by distinct exteroceptive discriminative stimuli; `Mix` and `Tand` components as unsignaled.
- Subjects: `@species`, `@strain`, `@n`, `@sex`, `@age`, `@body_weight`, `@deprivation`, `@prefeeding`, `@housing`, `@history`. Apparatus: `@chamber`, `@operandum`, `@feeder`, `@retracted`, `@interface`, `@hardware`.
- Procedure: `@pretraining`, `@reinforcer` with its `clock_resume`, `@signal`, `@post_blackout`, `@random_timer`, `@components`, `@session_days`, `@session_end`, `@exposures`, `@counterbalance`, and others. An annotation of a phase is written with that phase, in the same words.
- Free text in an annotation is written as it is, also in Japanese. An annotation attached to one component inside a compound schedule is not written.
- `compile_paper` handles a whole paper with several experiments. `register_style` and `register_citation_format` add your own journal style or citation format.

## Starting from a dictionary

Compile `Conc(VI 30-s, VI 60-s, COD=2-s)`, given as a parsed dictionary, into a JEAB-style paragraph, list the references it cites, and write the same schedule in J-ABA style:

```python
from contingency_dsl2procedure import compile_method

# Conc(VI 30-s, VI 60-s, COD=2-s) as a contingency-dsl AST dict
ast = {
    "type": "Program",
    "param_decls": [],
    "bindings": [],
    "schedule": {
        "type": "Compound",
        "combinator": "Conc",
        "components": [
            {"type": "Atomic", "dist": "V", "domain": "I", "value": 30.0, "time_unit": "s"},
            {"type": "Atomic", "dist": "V", "domain": "I", "value": 60.0, "time_unit": "s"},
        ],
        "params": {"COD": {"value": 2.0, "time_unit": "s"}},
    },
}

method = compile_method(ast, style="jeab")
print(method.procedure)
# Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 2-s changeover delay was in effect.
print([ref.key for ref in method.references])
# ['fleshler_hoffman_1962', 'herrnstein_1961']
print(compile_method(ast, style="jaba").procedure)
# 並立 VI 30-s VI 60-sスケジュールに従って反応が強化された。2-sの切替遅延が設定された。
```

`method.to_text()` returns the whole Method section as Markdown, with the References list:

```
## Method

### Procedure

Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 2-s changeover delay was in effect.

### References

Fleshler, M., & Hoffman, H. S. (1962). A progression for generating variable-interval schedules. *Journal of the Experimental Analysis of Behavior*, *5*, 529-530. https://doi.org/10.1901/jeab.1962.5-529
Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*, 267-272. https://doi.org/10.1901/jeab.1961.4-267
```

With contingency-dsl-py installed, `to_dict(parse("Conc(VI 30-s, VI 60-s, COD=2-s)"))` produces the dictionary above (plus an empty `program_annotations` list) and compiles to the same paragraph.

## Command line

The same compiler runs from the command line. The input is a JSON file with the parsed dictionary, or `-` for standard input:

```bash
contingency-dsl2procedure ast.json --style jaba --output method.md
```

`--heading-level` sets the Markdown heading depth, and `--all-experiments` renders every experiment of a paper instead of only the first.
