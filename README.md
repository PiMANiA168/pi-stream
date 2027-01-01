# pi-stream

円周率の桁を計算する Python スクリプト。ただし全桁をメモリに
溜め込まず、一定量たまるたびにファイル (ストレージ) へダンプする。

## 使い方

```bash
python3 pi_stream.py                              # 小数点以下1000桁を pi.txt へ
python3 pi_stream.py -n 10000                     # 小数点以下10000桁
python3 pi_stream.py -n 500 --buffer-size 16 -o out.txt
python3 pi_stream.py -n 100 -o -                  # 標準出力へ
```

| オプション | 意味 | デフォルト |
|---|---|---|
| `-n`, `--digits` | 小数点以下の桁数 | `1000` |
| `-b`, `--buffer-size` | この文字数たまったらファイルへダンプ | `4096` |
| `-o`, `--output` | 出力先 (`-` で標準出力) | `pi.txt` |
| `-q`, `--quiet` | ダンプごとの進捗表示を止める | オフ |

実行例 (`--buffer-size 16` でダンプの様子が見える):

```console
$ python3 pi_stream.py -n 50 --buffer-size 16
dump #1: 16 chars written
dump #2: 32 chars written
dump #3: 48 chars written
dump #4: 53 chars written
done: 50 decimal digits -> pi.txt (53 chars, 4 dumps)
$ cat pi.txt
3.14159265358979323846264338327950288419716939937510
```

## なぜメモリが膨らまないか

工夫は2つ。

1. **桁を順に生成する**: unbounded spigot アルゴリズム
   (Gibbons, "Unbounded Spigot Algorithms for the Digits of Pi", 2004)
   は、円周率の桁を先頭から1桁ずつ確定して吐き出す。
   「全部計算し終わってから出力」しなくてよいので、
   計算済みの桁を持ち続ける必要がない。
2. **バッファをダンプして空ける**: 生成した桁は小さなバッファに
   ため、閾値 (`--buffer-size`) に達したらファイルへ追記して
   バッファを空にする。メモリ上に残る文字列は常に閾値ぶんだけ。

正直な注意点: spigot の内部状態 (多倍長整数 `q, r, t` など) 自体は
桁数が増えるにつれて少しずつ大きくなるし、計算時間も桁数に対して
二次的に増える (このマシンでは5000桁で約3.5秒)。なので
「出力文字列がメモリを食い尽くす」問題は解決するが、
億桁級の記録計算向けではない。あくまで
「桁を流しながらファイルに落とす」仕組みの小さな実装。

## コンテナイメージ (GHCR)

```bash
docker run --rm ghcr.io/pimania168/pi-stream:latest          # 小数点以下1000桁を標準出力へ
docker run --rm ghcr.io/pimania168/pi-stream:latest -n 100 -o -
docker run --rm -v "$PWD:/out" ghcr.io/pimania168/pi-stream:latest -n 10000 -o /out/pi.txt
```

イメージはタグ `v*` のpush、または Actions の `publish-ghcr` ワークフローの手動実行で公開される。

## テスト

```bash
python3 -m unittest -v
```

小数点以下100桁が既知の値と一致することと、
小さいバッファでもダンプを繰り返して全桁が欠けずに
書き出されることを確認する。
