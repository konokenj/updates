# /// script
# requires-python = ">=3.13"
# dependencies = ["tiktoken==0.14.0"]
# ///
"""Count the tokens of exactly the files named on the command line.

Usage: uv run steering_tokens.py PATH_OR_GLOB [PATH_OR_GLOB ...]

Each argument is a file path or a glob (`~` is expanded, `**` matches recursively). The script does not decide which
files matter: which files a harness loads on every turn differs by harness and version, so the caller looks that up
and passes the result. A missing path or a glob that matches nothing is a usage error, because skipping it would
undercount. A path reached more than once is counted once; a symlink and its target named separately are both
counted, because a harness reads by path. Tokens are counted on the full file text, front matter included, with
tiktoken's o200k_base, which is a proxy for the tokenizer of any particular model. Going over the budget (fixed at
5000) is reported, never an error.
"""

from __future__ import annotations

import argparse
import functools
import glob
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path

import tiktoken

BUDGET = 5000
ENCODING = "o200k_base"

_GLOB_MAGIC = re.compile(r"[*?\[]")


@functools.cache
def _encoding() -> tiktoken.Encoding:
    return tiktoken.get_encoding(ENCODING)


def count_tokens(text: str) -> int:
    # Files may mention special-token spellings such as <|endoftext|>; count them as plain text.
    return len(_encoding().encode(text, disallowed_special=()))


def expand(arg: str) -> list[Path]:
    """Files an argument names: the path itself, or the files a glob matches. Raises ValueError on a usage error."""
    pattern = os.path.expanduser(arg)
    if os.path.exists(pattern):
        if os.path.isdir(pattern):
            raise ValueError(f"is a directory, not a file: {arg}")
        return [Path(pattern)]
    if not _GLOB_MAGIC.search(pattern):
        raise ValueError(f"no such file: {arg}")
    # include_hidden lets `**` and `*` reach dot-directories such as `.config/`.
    files = [Path(p) for p in sorted(glob.glob(pattern, recursive=True, include_hidden=True)) if os.path.isfile(p)]
    if not files:
        raise ValueError(f"glob matches no file: {arg}")
    return files


def resolve_all(args: Sequence[str]) -> list[Path]:
    """Files named by all arguments, in order of first appearance, each path once (symlinks are not resolved)."""
    seen: set[str] = set()
    out: list[Path] = []
    for arg in args:
        for path in expand(arg):
            key = os.path.abspath(path)
            if key not in seen:
                seen.add(key)
                out.append(path)
    return out


def read_text(path: Path) -> str:
    """Exact UTF-8 text of the file (newlines untranslated). Raises ValueError on a usage error."""
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError(f"not valid UTF-8: {path}") from None
    except OSError as e:
        raise ValueError(f"cannot read {path}: {e.strerror or e}") from None


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def _display(path: Path) -> str:
    absolute = Path(os.path.abspath(path))
    try:
        return absolute.relative_to(Path.cwd()).as_posix()
    except ValueError:
        return absolute.as_posix()


def report(files: Sequence[tuple[Path, str]]) -> list[str]:
    counts = [count_tokens(text) for _, text in files]
    total = sum(counts)
    out = ["| File | Tokens |", "| --- | ---: |"]
    out += [f"| {_cell(_display(p))} | {n} |" for (p, _), n in zip(files, counts, strict=True)]
    out += [f"| **Total** | **{total}** |", ""]
    out.append(f"Budget: {BUDGET} tokens (tokenizer: {ENCODING}, a proxy for any particular model).")
    if total <= BUDGET:
        out.append(f"Within the recommendation: {total} of {BUDGET} tokens, {BUDGET - total} to spare.")
    else:
        out.append(
            f"Over the recommendation by {total - BUDGET} tokens: {total} of {BUDGET} (a recommendation, not an error)."
        )
    return out


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Count the o200k_base tokens of exactly the files named (paths or globs).",
        epilog="Exit status is 0 whether the total is over or under the budget; 2 for a usage error.",
    )
    parser.add_argument("paths", nargs="+", metavar="PATH_OR_GLOB", help="file path or glob (`~` and `**` supported)")
    args = parser.parse_args(argv)

    try:
        paths = resolve_all(args.paths)
        files = [(path, read_text(path)) for path in paths]
    except ValueError as e:
        parser.error(str(e))
    print("\n".join(report(files)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
