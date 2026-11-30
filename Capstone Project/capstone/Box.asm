// Box.asm  -  Capstone, Roll No. 2501730239, K = 39
//
// While ANY key is pressed -> a black box is drawn.
// When the key is released -> the box is erased (drawn white).
//
// Box position (derived from K = 39):
//   start row  = K = 39
//   height     = 20 rows              (rows 39 .. 58)
//   width      = 16 * ((39 mod 4) + 1) = 16 * 4 = 64 pixels = 4 words
//   left edge  = column 0
//   first word = SCREEN + 32*39 = 16384 + 1248 = 17632
//
// Variables:  color = -1 (black) or 0 (white)
//             addr  = first word of the current row
//             rows  = rows still to draw
//             cols  = words still to draw in this row
//             p     = address of the word being written

(LOOP)
    // ---- read keyboard, choose colour ----
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed -> black
    @color
    M=0             // no key -> white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1            // all 16 bits = 1
(DRAW)
    @17632          // SCREEN + 32*39
    D=A
    @addr
    M=D
    @20             // box height
    D=A
    @rows
    M=D
(ROW)
    @4              // box width in words = (K mod 4) + 1
    D=A
    @cols
    M=D
    @addr
    D=M
    @p
    M=D             // p = start of this row
(COL)
    @color
    D=M
    @p
    A=M
    M=D             // RAM[p] = colour
    @p
    M=M+1           // next word in the row
    @cols
    M=M-1
    D=M
    @COL
    D;JGT           // more words in this row?
    @32
    D=A
    @addr
    M=D+M           // addr += 32  (next screen row)
    @rows
    M=M-1
    D=M
    @ROW
    D;JGT           // more rows?
    @LOOP
    0;JMP           // start again: poll the keyboard
