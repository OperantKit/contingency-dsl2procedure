# 書けるもの・入力・コマンドライン

:gb: [English](../en/usage.md)

## 書けるもの

- 単一のスケジュール (FR、VR、RR、FI、VI、RI、FT、VT、RT、および EXT/CRF)、複合スケジュール (`Conc`、`Alt`、`Conj`、`Chain`、`Tand`、`Mult`、`Mix`、`Overlay`、`Interpolate`)、DRL / DRH / DRO、累進比率、二次スケジュール、制限時間、嫌悪性の手続き、調整スケジュールと連動スケジュール、見本合わせと go/no-go、レスポンデントの手続き、複数フェーズのデザイン。
- 切り替え遅延、固定比率の切替、ブラックアウト、制限時間、強化遅延は文として書かれます。
- `Mult` と `Chain` の成分は、それぞれ異なる外受容性の弁別刺激で信号されたと書かれ、`Mix` と `Tand` の成分は信号されなかったと書かれます。
- 被験体：`@species`、`@strain`、`@n`、`@sex`、`@age`、`@body_weight`、`@deprivation`、`@prefeeding`、`@housing`、`@history`。装置：`@chamber`、`@operandum`、`@feeder`、`@retracted`、`@interface`、`@hardware`。
- 手続き：`@pretraining`、`@reinforcer` とその `clock_resume`、`@signal`、`@post_blackout`、`@random_timer`、`@components`、`@session_days`、`@session_end`、`@exposures`、`@counterbalance` など。フェーズに付けた注釈は、そのフェーズの所に同じ文で書かれます。
- 注釈の中の自由な文は、日本語の文章でもそのまま書かれます。複合スケジュールの中の 1 つの成分に付けた注釈は、文に出ません。
- `compile_paper` は複数の実験を含む論文全体を扱います。`register_style` と `register_citation_format` で、独自の雑誌の書き方や文献の形式を加えられます。

## 辞書から始める

構文解析済みの辞書で与えた `Conc(VI 30-s, VI 60-s, COD=2-s)` を JEAB の書き方の段落にし、引用する文献を一覧し、同じスケジュールを J-ABA の書き方で書きます。

```python
from contingency_dsl2procedure import compile_method

# Conc(VI 30-s, VI 60-s, COD=2-s) を contingency-dsl の AST の dict で表したもの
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

`method.to_text()` は、文献の一覧を含む Method 節全体を Markdown で返します。

```
## Method

### Procedure

Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 2-s changeover delay was in effect.

### References

Fleshler, M., & Hoffman, H. S. (1962). A progression for generating variable-interval schedules. *Journal of the Experimental Analysis of Behavior*, *5*, 529-530. https://doi.org/10.1901/jeab.1962.5-529
Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*, 267-272. https://doi.org/10.1901/jeab.1961.4-267
```

contingency-dsl-py を入れてあれば、`to_dict(parse("Conc(VI 30-s, VI 60-s, COD=2-s)"))` で上の辞書 (と空の `program_annotations` の一覧) ができ、同じ段落になります。

## コマンドライン

同じ処理をコマンドラインから実行できます。入力は構文解析済みの辞書を入れた JSON ファイルか、標準入力を表す `-` です。

```bash
contingency-dsl2procedure ast.json --style jaba --output method.md
```

`--heading-level` で Markdown の見出しの深さを、`--all-experiments` で論文の最初の実験だけでなく全実験を出力するよう指定できます。
