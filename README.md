# contingency-dsl2procedure

:jp: [日本語版 README](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/README.ja.md)

**The schedule you ran becomes your Method section.** Give this Python library an expression, and it returns the text in English or Japanese, from the subjects to the references.

From these three lines,

```haskell
@species("rat") @strain("Long-Evans") @n(4)
@hardware("MED-PC")
Conc(VI 30-s, VI 60-s, COD=2-s)
```

you get this section.

> **Method**
>
> **Subjects**<br>
> Four Long-Evans rats served as subjects.
>
> **Apparatus**<br>
> Experimental events were controlled and data were recorded by MED-PC.
>
> **Procedure**<br>
> Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 2-s changeover delay was in effect.
>
> **References**
>
> Fleshler, M., & Hoffman, H. S. (1962). A progression for generating variable-interval schedules. *Journal of the Experimental Analysis of Behavior*, *5*, 529-530. https://doi.org/10.1901/jeab.1962.5-529<br>
> Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*, 267-272. https://doi.org/10.1901/jeab.1961.4-267

- **Changeover delays and limited holds become sentences.** They come from the expression, so there is nothing to copy by hand.
- **Two languages.** English in the style of JEAB, and Japanese in the style of the Japanese Association for Behavior Analysis, from the same expression.
- **The references come along.** Fleshler and Hoffman for a VI, Herrnstein for a concurrent schedule: they are chosen to fit the procedure.
- **The text does not go stale.** Change a condition, and make it again.
- **The same expression gives the same text.** It is written by rules, so the wording does not drift from run to run.

```bash
pip install operantkit-contingency-dsl2procedure operantkit-contingency-dsl-py
```

Python 3.11 or newer. The second package reads the expression. Import this one as `contingency_dsl2procedure`.

## Change the condition, and the sentence changes

```python
from contingency_dsl import parse, to_dict
from contingency_dsl2procedure import compile_method

# Change the changeover delay from 2 s to 5 s
for cod in ("2-s", "5-s"):
    schedule = to_dict(parse(f"Conc(VI 30-s, VI 60-s, COD={cod})"))
    print(compile_method(schedule, style="jeab").procedure)
# Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 2-s changeover delay was in effect.
# Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 5-s changeover delay was in effect.

# The same schedule in Japanese
print(compile_method(schedule, style="jaba").procedure)
# 並立 VI 30-s VI 60-sスケジュールに従って反応が強化された。5-sの切替遅延が設定された。
```

`to_text()` returns the whole section as Markdown, references included. How to add annotations for subjects and apparatus, and how to use the command line, is [here](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/docs/en/usage.md). You can also register the style of another journal.

## One expression between the program and the paper

| Direction | Package |
|---|---|
| Run the experiment from the same expression | [operantkit-cli →](https://github.com/OperantKit/operantkit-cli) |
| Take an expression out of a published Method section | [contingency-procedure2dsl →](https://github.com/OperantKit/contingency-procedure2dsl) |
| How expressions are written | [contingency-dsl →](https://github.com/OperantKit/contingency-dsl) |

## Before you submit

- It writes what the expression and its annotations say. Add the rest by hand.
- `@deprivation` writes the hours and what was withheld. Add body weights by hand: `@body_weight` is left out of the text.
- Inside a compound schedule, some components are dropped from the sentence: adjusting and interlocking schedules, avoidance and escape, and names bound with `let`. Read the text against the expression.
- Schedules defined by an imported module are refused with `UnsupportedModuleError`.

## More

- [Coverage, input, and command line](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/docs/en/usage.md)
- [Notes for AI coding agents](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/AGENTS.md)

To work on this package, run `pip install -e ".[test]"` and `pytest` in a clone.

To cite this package, use [CITATION.cff](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/CITATION.cff). MIT License. See [LICENSE](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/LICENSE).
