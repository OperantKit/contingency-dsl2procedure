# contingency-dsl2procedure

:gb: [English README](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/README.md)

**走らせたスケジュールが、そのまま Method 節になります。** 式を渡すと、被験体から引用文献まで、英語か日本語の文章で返す Python のライブラリです。

この 3 行から、

```haskell
@species("rat") @strain("Long-Evans") @n(4)
@hardware("MED-PC")
Conc(VI 30-s, VI 60-s, COD=2-s)
```

この節が出ます。

> **方法**
>
> **被験体**<br>
> 4匹のLong-Evans 系ラットを被験体とした。
>
> **装置**<br>
> 実験事象の制御およびデータ記録にはMED-PCを使用した。
>
> **手続き**<br>
> 並立 VI 30-s VI 60-sスケジュールに従って反応が強化された。2-sの切替遅延が設定された。
>
> **引用文献**
>
> Fleshler, M., & Hoffman, H. S. (1962). A progression for generating variable-interval schedules. *Journal of the Experimental Analysis of Behavior*, *5*, 529-530. https://doi.org/10.1901/jeab.1962.5-529<br>
> Herrnstein, R. J. (1961). Relative and absolute strength of response as a function of frequency of reinforcement. *Journal of the Experimental Analysis of Behavior*, *4*, 267-272. https://doi.org/10.1901/jeab.1961.4-267

- **切替遅延も制限時間も、文になります。** 式に書いた条件から文を作るので、書き写す手間がありません。
- **2 つの言語で。** JEAB の英語と、日本行動分析学会の日本語。同じ式から両方出ます。
- **引用文献が付いてきます。** VI があれば Fleshler and Hoffman、並立なら Herrnstein。手続きに合う文献を選びます。
- **文章が古くなりません。** 条件を変えたら、もう一度作るだけです。
- **同じ式からは、同じ文章。** 規則で書くので、読むたびに言い回しが変わることはありません。

```bash
pip install operantkit-contingency-dsl2procedure operantkit-contingency-dsl-py
```

Python 3.11 以上で使えます。2 つ目は式を読むパッケージです。import 名は `contingency_dsl2procedure` です。

## 条件を変えれば、文も変わる

```python
from contingency_dsl import parse, to_dict
from contingency_dsl2procedure import compile_method

# 切替遅延を 2 秒から 5 秒に
for cod in ("2-s", "5-s"):
    schedule = to_dict(parse(f"Conc(VI 30-s, VI 60-s, COD={cod})"))
    print(compile_method(schedule, style="jeab").procedure)
# Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 2-s changeover delay was in effect.
# Responses were reinforced under a concurrent VI 30-s VI 60-s schedule. A 5-s changeover delay was in effect.

# 同じスケジュールを日本語で
print(compile_method(schedule, style="jaba").procedure)
# 並立 VI 30-s VI 60-sスケジュールに従って反応が強化された。5-sの切替遅延が設定された。
```

`to_text()` は、引用文献まで含めた節の全体を Markdown で返します。被験体や装置の注釈を足す書き方と、コマンドラインでの使い方は[こちら](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/docs/ja/usage.md)。別の雑誌の書き方も登録できます。

## プログラムと論文を、1 つの式でつなぐ

| 向き | パッケージ |
|---|---|
| その式で実験を走らせる | [operantkit-cli →](https://github.com/OperantKit/operantkit-cli) |
| 公刊された Method 節から式を取り出す | [contingency-procedure2dsl →](https://github.com/OperantKit/contingency-procedure2dsl) |
| 式そのものの書き方 | [contingency-dsl →](https://github.com/OperantKit/contingency-dsl) |

## 投稿する前に

- 書くのは式と注釈にあることです。残りは手で書き足してください。
- `@deprivation` から書くのは、制限した時間と対象です。体重は手で書き足してください。`@body_weight` は文に出ません。
- 複合スケジュールの中では、文から抜ける成分があります。調整スケジュールと連動スケジュール、回避と逃避、`let` で付けた名前です。式と読み比べてください。
- import したモジュールが定義するスケジュールは、`UnsupportedModuleError` で断ります。

## さらに詳しく

- [書けるもの・入力・コマンドライン](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/docs/ja/usage.md)
- [AI のコーディングエージェント向けの案内](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/AGENTS.md)

開発するときは、clone した中で `pip install -e ".[test]"` と `pytest` を実行します。

引用には [CITATION.cff](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/CITATION.cff) を使ってください。MIT ライセンスです。[LICENSE](https://github.com/OperantKit/contingency-dsl2procedure/blob/main/LICENSE) を参照してください。
