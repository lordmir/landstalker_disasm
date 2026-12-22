#!/usr/bin/env python3
"""Prepare the disassembly for clownassembler.

clownassembler mimics SN 68k (asm68k) but does not implement the
MODULE / MODEND directives. The source relies on them: with the l_ option,
labels starting with '_' are local, and inside a module their scope is the
whole module (which can span several global labels, and even several
included files) rather than just the code up to the next global label.

This script follows the include tree from the top-level source file and
writes a copy of every included file under OUTDIR, with:
  - each MODULE / MODEND line replaced by a comment, and
  - each local label inside a module renamed from _name to Module__name,
    making it a unique global label so no module scope is needed.
Include paths are rewritten to point at the copies. incbin paths are left
alone, so the assembler must still be run from the repository root.

The generated code is byte-for-byte the same; only symbol names differ. The
original source is not modified and still builds with asm68k.exe.

Usage: clownasm_prep.py <top-level .asm> <output directory>
Prints the path of the prepared top-level file.
"""

import pathlib
import re
import sys

MODULE_RE = re.compile(r'^(\S+)\s+module\b', re.IGNORECASE)
MODEND_RE = re.compile(r'^\s+modend\b', re.IGNORECASE)
INCLUDE_RE = re.compile(r'^(\S*\s+include\s+")([^"]+)(".*)$', re.IGNORECASE)
LOCAL_RE = re.compile(r'(?<![\w.@$])_(\w+)')
ENCODING = 'latin-1'


def split_comment(line):
    """Split a line into (code, comment) at the first ';' outside quotes."""
    quote = None
    for i, c in enumerate(line):
        if c in '"\'':
            if quote == c:
                quote = None
            elif quote is None:
                quote = c
        elif c == ';' and quote is None:
            return line[:i], line[i:]
    return line, ''


class Preparer:
    def __init__(self, outdir):
        self.outdir = pathlib.Path(outdir)
        self.module_of = {}  # included path -> module it was included in

    def out_path(self, path):
        return (self.outdir / path).as_posix()

    def fail(self, path, lineno, msg):
        sys.exit(f'clownasm_prep: {path}:{lineno}: {msg}')

    def process(self, path, module):
        """Process one file; returns the module still open at its end."""
        src = pathlib.Path(path)
        if not src.is_file():
            sys.exit(f'clownasm_prep: included file not found: {path}')
        out = []
        for lineno, line in enumerate(
                src.read_text(encoding=ENCODING).split('\n'), 1):
            m = MODULE_RE.match(line)
            if m:
                if module is not None:
                    self.fail(path, lineno,
                              f'module {m.group(1)} nested in {module}')
                module = m.group(1)
                out.append(f'; {module} module (flattened by clownasm_prep)')
                continue
            if MODEND_RE.match(line):
                if module is None:
                    self.fail(path, lineno, 'modend without module')
                out.append(f'; end of {module} module')
                module = None
                continue
            if module is not None:
                code, comment = split_comment(line)
                code = LOCAL_RE.sub(lambda l: f'{module}__{l.group(1)}', code)
                line = code + comment
            inc = INCLUDE_RE.match(line)
            if inc:
                target = inc.group(2)
                if self.module_of.get(target, module) != module:
                    self.fail(path, lineno, f'{target} is included both '
                              'inside and outside module ' + str(module))
                self.module_of[target] = module
                line = inc.group(1) + self.out_path(target) + inc.group(3)
                module = self.process(target, module)
            out.append(line)
        dest = self.outdir / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text('\n'.join(out), encoding=ENCODING)
        return module


def main():
    if len(sys.argv) != 3:
        sys.exit('Usage: clownasm_prep.py <top-level .asm> <output directory>')
    top, outdir = sys.argv[1], sys.argv[2]
    if Preparer(outdir).process(top, None) is not None:
        sys.exit(f'clownasm_prep: unterminated module in {top}')
    print((pathlib.Path(outdir) / top).as_posix())


if __name__ == '__main__':
    main()
