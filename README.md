# Fastest Run-Length Encoder

Entry for the [make.fun](https://make.fun) bounty
[Fastest Run-Length Encoder](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58).

![make.fun bounty](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)
![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mhmadrfqh-fps/run-length-encoder-fastest/rank.svg)
![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mhmadrfqh-fps/run-length-encoder-fastest/reward.svg)

`main.py` reads one line of lowercase letters from `/input/<id>.in`
(or `$MAKEFUN_INPUT_DIR`) and writes its run-length encoding to
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`): every maximal run becomes
the letter followed by its decimal length, with no separators
(`aaabbc` becomes `a3b2c1`).

Instead of scanning the line run by run in Python, it detects runs in
parallel with big-integer (SWAR) masks — one bit per input byte marking
equal neighbours, run starts, and runs of length at least L for
L = 2..10 — then extracts the run letters and digit characters with
C-level byte operations and interleaves them. Runs of length at least
10 are left as placeholders and resolved from the start mask.
