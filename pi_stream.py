#!/usr/bin/env python3
"""円周率の桁を1桁ずつ生成し、一定量たまったらファイルへダンプする。

全桁をメモリに溜め込まないための工夫は2つ:

1. 桁生成は unbounded spigot アルゴリズム (Gibbons, 2004)。
   桁を先頭から順に1桁ずつ確定して吐き出すので、
   「全部計算してから出力」する必要がない。
2. 出力は小さなバッファにため、閾値 (デフォルト 4096 文字) に
   達したらファイルへ追記してバッファを空にする。
   メモリ上に残る文字列は常にバッファ閾値ぶんだけ。

使い方:
    python3 pi_stream.py                    # 小数点以下1000桁を pi.txt へ
    python3 pi_stream.py -n 10000           # 小数点以下10000桁
    python3 pi_stream.py -n 500 --buffer-size 16 -o out.txt
    python3 pi_stream.py -n 100 -o -        # 標準出力へ
"""

import argparse
import sys

__version__ = "0.1.0"


def pi_digits():
    """円周率の桁を先頭から1桁ずつ生成するジェネレータ。

    最初に整数部 3 を、続いて小数点以下の桁を順に yield する。
    unbounded spigot アルゴリズム (Jeremy Gibbons, "Unbounded
    Spigot Algorithms for the Digits of Pi", 2004)。
    """
    q, r, t, k, n, l = 1, 0, 1, 1, 3, 3
    while True:
        if 4 * q + r - t < n * t:
            # 次の桁 n が確定した
            yield n
            nr = 10 * (r - n * t)
            n = (10 * (3 * q + r)) // t - 10 * n
            q *= 10
            r = nr
        else:
            # まだ確定しないので、級数の次の項を取り込む
            nr = (2 * q + r) * l
            nn = (q * (7 * k) + 2 + r * l) // (t * l)
            q *= k
            t *= l
            l += 2
            k += 1
            n = nn
            r = nr


class DumpBuffer:
    """文字列をため、閾値に達したらファイルへダンプして空にする。"""

    def __init__(self, fp, threshold, on_dump=None):
        if threshold < 1:
            raise ValueError("buffer size must be >= 1")
        self.fp = fp
        self.threshold = threshold
        self.on_dump = on_dump
        self._buf = []
        self._size = 0
        self.dump_count = 0
        self.total_written = 0

    def write(self, s):
        self._buf.append(s)
        self._size += len(s)
        if self._size >= self.threshold:
            self.dump()

    def dump(self):
        """バッファの中身をファイルへ追記し、バッファを空にする。"""
        if not self._buf:
            return
        data = "".join(self._buf)
        self.fp.write(data)
        self.fp.flush()
        self._buf.clear()
        self._size = 0
        self.dump_count += 1
        self.total_written += len(data)
        if self.on_dump:
            self.on_dump(self.dump_count, self.total_written)

    def close(self):
        self.dump()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="円周率を桁ごとに生成し、バッファが一定量を超えたらファイルへダンプする"
    )
    parser.add_argument(
        "-n", "--digits", type=int, default=1000,
        help="小数点以下の桁数 (デフォルト: 1000)",
    )
    parser.add_argument(
        "-b", "--buffer-size", type=int, default=4096,
        help="この文字数たまったらファイルへダンプする (デフォルト: 4096)",
    )
    parser.add_argument(
        "-o", "--output", default="pi.txt",
        help="出力先ファイル。'-' で標準出力 (デフォルト: pi.txt)",
    )
    parser.add_argument(
        "-q", "--quiet", action="store_true",
        help="ダンプごとの進捗表示を止める",
    )
    parser.add_argument(
        "--version", action="version", version=f"pi-stream {__version__}",
    )
    args = parser.parse_args(argv)

    if args.digits < 0:
        parser.error("--digits must be >= 0")
    if args.buffer_size < 1:
        parser.error("--buffer-size must be >= 1")

    to_stdout = args.output == "-"
    fp = sys.stdout if to_stdout else open(args.output, "w", encoding="ascii")

    def report(dump_count, total):
        if not args.quiet and not to_stdout:
            print(f"dump #{dump_count}: {total} chars written", file=sys.stderr)

    buf = DumpBuffer(fp, args.buffer_size, on_dump=report)
    try:
        gen = pi_digits()
        buf.write(str(next(gen)))          # 整数部 "3"
        if args.digits > 0:
            buf.write(".")
            for _ in range(args.digits):
                buf.write(str(next(gen)))
        buf.write("\n")
    finally:
        buf.close()
        if not to_stdout:
            fp.close()

    if not args.quiet and not to_stdout:
        print(
            f"done: {args.digits} decimal digits -> {args.output} "
            f"({buf.total_written} chars, {buf.dump_count} dumps)",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
