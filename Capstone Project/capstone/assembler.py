#!/usr/bin/env python3
"""
assembler.py - Hack assembler (Nand to Tetris, Capstone)
Roll No. 2501730239, K = 39, K mod 3 = 0
Extra feature: writes all labels and variables with their addresses
               to symbols.txt

Usage:   python assembler.py Prog.asm        ->  Prog.hack  (+ symbols.txt)
"""
import sys
import os

# ---------------- translation tables ----------------
COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}

PREDEFINED = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
              "SCREEN": 16384, "KBD": 24576}
for _i in range(16):
    PREDEFINED["R%d" % _i] = _i


class AsmError(Exception):
    pass


def clean(line):
    """Remove comments and all whitespace."""
    if "//" in line:
        line = line[:line.index("//")]
    return "".join(line.split())


def first_pass(lines):
    """Pass 1: strip comments/blank lines, record label -> ROM address."""
    labels = {}
    instructions = []                       # (source line number, text)
    for number, raw in enumerate(lines, start=1):
        text = clean(raw)
        if not text:
            continue
        if text.startswith("("):
            if not text.endswith(")") or len(text) < 3:
                raise AsmError("Line %d: bad label '%s'" % (number, text))
            name = text[1:-1]
            labels[name] = len(instructions)   # address of NEXT instruction
        else:
            instructions.append((number, text))
    return labels, instructions


def translate_c(text, number):
    dest, jump = "", ""
    comp = text
    if "=" in comp:
        dest, comp = comp.split("=", 1)
    if ";" in comp:
        comp, jump = comp.split(";", 1)
    if dest not in DEST or comp not in COMP or jump not in JUMP:
        raise AsmError("Line %d: invalid instruction '%s'" % (number, text))
    return "111" + COMP[comp] + DEST[dest] + JUMP[jump]


def second_pass(instructions, labels):
    """Pass 2: translate to 16-bit strings; allocate variables from RAM 16."""
    symbols = dict(PREDEFINED)
    symbols.update(labels)
    variables = {}
    next_var = 16
    out = []
    for number, text in instructions:
        if text.startswith("@"):
            sym = text[1:]
            if sym.isdigit():
                value = int(sym)
            else:
                if sym not in symbols:
                    symbols[sym] = next_var
                    variables[sym] = next_var
                    next_var += 1
                value = symbols[sym]
            if value > 32767:
                raise AsmError("Line %d: address %d too large" % (number, value))
            out.append(format(value, "016b"))
        else:
            out.append(translate_c(text, number))
    return out, variables


def write_symbols(path, labels, variables):
    """Extra feature (K mod 3 = 0): save labels and variables with addresses."""
    with open(path, "w") as f:
        f.write("# Labels (ROM addresses)\n")
        for name, addr in sorted(labels.items(), key=lambda kv: kv[1]):
            f.write("%s %d\n" % (name, addr))
        f.write("\n# Variables (RAM addresses)\n")
        for name, addr in sorted(variables.items(), key=lambda kv: kv[1]):
            f.write("%s %d\n" % (name, addr))


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    src = sys.argv[1]
    with open(src) as f:
        lines = f.read().splitlines()
    try:
        labels, instructions = first_pass(lines)
        code, variables = second_pass(instructions, labels)
    except AsmError as e:
        print(e)
        sys.exit(1)
    out_path = src[:-4] + ".hack"
    with open(out_path, "w") as f:
        f.write("\n".join(code) + "\n")
    sym_path = os.path.join(os.path.dirname(os.path.abspath(src)), "symbols.txt")
    write_symbols(sym_path, labels, variables)
    print("Wrote %s (%d instructions) and %s" % (out_path, len(code), sym_path))


if __name__ == "__main__":
    main()
