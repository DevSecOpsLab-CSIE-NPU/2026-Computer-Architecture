"""10_CLIP custom RISC-V instruction: encoding, decoding, golden model, and stats.

Instruction:  clip rd, rs1   ->   rd = min(max(rs1, -128), 127)   (signed 32-bit -> INT8 range)
Format:       R-type on custom-0 opcode (0b0001011 = 0x0B)
              Unary instruction: rs2 is fixed to 0b00000 (x0).

Note: FUNCT3_CLIP and FUNCT7_CLIP are placeholders; update them if the instructor
      assigns specific funct3 / funct7 values for 10_CLIP.
"""

OPCODE_CUSTOM0 = 0b0001011  # 0x0B
FUNCT3_CLIP = 0b000         # Official allocation: custom0_encoding_plan.csv
FUNCT7_CLIP = 0b0000001     # Official allocation: custom0_encoding_plan.csv (0x0205050B for clip a0, a0)
RS2_UNUSED = 0b00000        # Unary instruction: rs2 fixed to x0 (0)
MASK32 = 0xFFFF_FFFF

INT8_MIN = -128
INT8_MAX = 127


def to_signed32(val: int) -> int:
    """Interpret the low 32 bits of val as a signed 32-bit two's complement integer."""
    v = val & MASK32
    return v - (1 << 32) if (v & 0x8000_0000) else v


def encode_clip(rd: int, rs1: int, rs2: int = RS2_UNUSED,
                funct3: int = FUNCT3_CLIP, funct7: int = FUNCT7_CLIP) -> int:
    """Encode `clip rd, rs1` into a 32-bit R-type machine code word."""
    for name, r in (("rd", rd), ("rs1", rs1), ("rs2", rs2)):
        if not 0 <= r <= 31:
            raise ValueError(f"{name} out of range [0, 31]: {r}")
    if not 0 <= funct3 <= 7:
        raise ValueError(f"funct3 out of range [0, 7]: {funct3}")
    if not 0 <= funct7 <= 127:
        raise ValueError(f"funct7 out of range [0, 127]: {funct7}")

    return (
        (funct7 << 25)
        | (rs2 << 20)
        | (rs1 << 15)
        | (funct3 << 12)
        | (rd << 7)
        | OPCODE_CUSTOM0
    )


def decode_clip(word: int, funct3: int = FUNCT3_CLIP, funct7: int = FUNCT7_CLIP):
    """Return (rd, rs1, rs2) if word is a valid CLIP instruction, else None."""
    if (word & 0x7F) != OPCODE_CUSTOM0:
        return None
    if ((word >> 12) & 0x7) != funct3 or ((word >> 25) & 0x7F) != funct7:
        return None
    return (word >> 7) & 0x1F, (word >> 15) & 0x1F, (word >> 20) & 0x1F


def format_r_type_fields(word: int) -> str:
    """Format a 32-bit R-type word into spaced binary fields."""
    funct7 = (word >> 25) & 0x7F
    rs2 = (word >> 20) & 0x1F
    rs1 = (word >> 15) & 0x1F
    funct3 = (word >> 12) & 0x7
    rd = (word >> 7) & 0x1F
    opcode = word & 0x7F
    return f"{funct7:07b} {rs2:05b} {rs1:05b} {funct3:03b} {rd:05b} {opcode:07b}"


def clip_golden(rs1: int) -> int:
    """Golden model: rd = min(max(signed32(rs1), -128), 127)."""
    x = to_signed32(rs1)
    if x > INT8_MAX:
        return INT8_MAX
    if x < INT8_MIN:
        return INT8_MIN
    return x


def rv32im_dynamic_count(rs1: int) -> tuple[int, int]:
    """Return (dynamic_instructions, branch_count) for Clip.s core logic.

    Core logic in instructions/10_CLIP/rv32im/Clip.s:
      li t0, 127             (1)
      bge a0, t0, clip_max   (2) -> if rs1 >= 127: mv a0, t0 (3); j end (4)  => 4 instr, 1 cond branch
      li t1, -128            (3)
      blt a0, t1, clip_min   (4) -> if rs1 < -128: mv a0, t1 (5); j end (6)  => 6 instr, 1 cond branch
      j end                  (5) -> in range [-128, 126]                     => 5 instr, 0 cond branch
    """
    x = to_signed32(rs1)
    if x >= 127:
        return 4, 1
    if x < -128:
        return 6, 1
    return 5, 0


def main() -> None:
    print("=== 10_CLIP R-type Encoding Examples ===")
    examples = [
        ("clip a0, a0", 10, 10),   # rd=x10 (a0), rs1=x10 (a0)
        ("clip a0, a1", 10, 11),   # rd=x10 (a0), rs1=x11 (a1)
        ("clip t0, t1", 5, 6),     # rd=x5  (t0), rs1=x6  (t1)
    ]
    for asm, rd, rs1 in examples:
        word = encode_clip(rd, rs1)
        decoded = decode_clip(word)
        assert decoded == (rd, rs1, RS2_UNUSED), f"Decode mismatch: {decoded}"
        print(f"{asm:12s} | 0x{word:08X} | {format_r_type_fields(word)}")

    print("\n=== 10_CLIP Golden Model & Dynamic Instruction Count (10 Test Vectors) ===")
    vectors = [
        (-200, -128),
        (-128, -128),
        (-127, -127),
        (-50, -50),
        (0, 0),
        (50, 50),
        (126, 126),
        (127, 127),
        (128, 127),
        (1000, 127),
        (-2147483648, -128),  # INT32_MIN boundary
        (2147483647, 127),    # INT32_MAX boundary
    ]

    total_rv32im_10 = 0
    for idx, (inp, exp) in enumerate(vectors, 1):
        got = clip_golden(inp)
        assert got == exp, f"Vector {idx} failed: input={inp}, got={got}, expected={exp}"
        dyn, br = rv32im_dynamic_count(inp)
        if idx <= 10:
            total_rv32im_10 += dyn
        print(f"Test {idx:02d}: rs1={inp:11d} -> rd={got:4d} (PASS) | RV32IM dyn={dyn}, cond_br={br} | CLIP dyn=1")

    avg_rv32im = total_rv32im_10 / 10
    reduction = (1.0 - 1.0 / avg_rv32im) * 100.0
    print(f"\nCP1 10-vector summary: RV32IM total={total_rv32im_10}, avg={avg_rv32im:.2f} instr/op "
          f"vs Custom CLIP=1.00 instr/op (reduction={reduction:.1f}%)")


if __name__ == "__main__":
    main()
