# Claude Token Optimizer

Reduce the number of tokens in text before you send it to Claude.
Fewer tokens means faster answers and lower cost.

The tool removes waste that Claude does not need:

- spaces at the end of lines
- too many empty lines
- HTML comments (`<!-- ... -->`)
- repeated lines, for example the same log line many times (optional)

The tool does not rewrite your text. The meaning stays the same.

## Use in a GitHub Actions workflow

This repository is a GitHub Action. Call it from your workflow:

```yaml
- uses: actions/checkout@v4

- name: Optimize the prompt
  uses: Gameboi17/claude-token-optimizer@main
  with:
    input: prompts/my-prompt.txt
    output: optimized/my-prompt.txt
    dedupe: "true"          # optional: remove repeated lines
```

Then send `optimized/my-prompt.txt` to Claude, for example with `curl`
or the Anthropic SDK.

## Use on your computer

You need Python 3.

```bash
python3 token_optimizer.py --input prompt.txt --output prompt.optimized.txt
```

Useful options:

| Option | Effect |
| --- | --- |
| `--dedupe` | Remove repeated lines and add a count, for example `ERROR  (x4)` |
| `--keep-html-comments` | Do not remove HTML comments |
| `--no-whitespace` | Do not trim spaces or collapse empty lines |
| `--quiet` | Do not print token statistics |

Without `--input` and `--output`, the tool reads standard input and
writes to standard output:

```bash
cat prompt.txt | python3 token_optimizer.py --dedupe > prompt.optimized.txt
```

The tool prints an estimate before and after, for example:

```
tokens: ~120 -> ~64 (saved ~56, 46.7%)
```

## Limit

The token count is an estimate: about one token for every four characters.
For the exact count, use the `count_tokens` endpoint of the Anthropic API.
