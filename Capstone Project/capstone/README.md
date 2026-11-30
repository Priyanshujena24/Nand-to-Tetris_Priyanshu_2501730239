# Capstone – Make the Computer Draw a Box
Nand to Tetris – I (ETCCNT301) | Roll No. 2501730239 | K = 39

| Item | Value |
|---|---|
| K mod 3 = 0 | Extra assembler feature: `symbols.txt` (labels + variables with addresses) |
| K mod 4 = 3 | Box width = 16 x 4 = 64 pixels (4 words) |
| Box | top row 39, 20 rows tall (rows 39-58), left edge, first word 17632 |

## Files
- `CPU.hdl`, `Memory.hdl`, `Computer.hdl` – Part A
- `assembler.py` – Part B: `python assembler.py Box.asm` -> `Box.hack` + `symbols.txt`
- `Box.asm`, `Box.hack` – Part C (assembled with assembler.py)
- `symbols.txt` – output of the extra feature
