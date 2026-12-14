# WebRISC-V 流水線表分析（學號 1113405032）

由 `pipeTable.php` 的完整表格解析，設定為 RV32IM、forwarding 開。原表用 F / D / X / M / W 表示五級，`-` 表示停在原地等一個週期（stall）。

## 1. 前 10 個週期

### baseline（一般指令做 CLIP）

| 指令 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| `auipc s0, 0` | IF | ID | EX | MEM | WB |  |  |  |  |  |
| `addi s0, s0, 1024` |  | IF | ID | EX | MEM | WB |  |  |  |  |
| `auipc s1, 0` |  |  | IF | ID | EX | MEM | WB |  |  |  |
| `addi s1, s1, 1272` |  |  |  | IF | ID | EX | MEM | WB |  |  |
| `addi s2, x0, 64` |  |  |  |  | IF | ID | EX | MEM | WB |  |
| `lw a0, 0(s0)` |  |  |  |  |  | IF | ID | EX | MEM | WB |
| `addi t0, x0, 127` |  |  |  |  |  |  | IF | ID | EX | MEM |
| `slt t1, t0, a0` |  |  |  |  |  |  |  | IF | ID | EX |
| `sub t1, x0, t1` |  |  |  |  |  |  |  |  | IF | ID |
| `sub t2, t0, a0` |  |  |  |  |  |  |  |  |  | IF |

### clip（自訂指令）

| 指令 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| `auipc s0, 0` | IF | ID | EX | MEM | WB |  |  |  |  |  |
| `addi s0, s0, 1024` |  | IF | ID | EX | MEM | WB |  |  |  |  |
| `auipc s1, 0` |  |  | IF | ID | EX | MEM | WB |  |  |  |
| `addi s1, s1, 1272` |  |  |  | IF | ID | EX | MEM | WB |  |  |
| `addi s2, x0, 64` |  |  |  |  | IF | ID | EX | MEM | WB |  |
| `lw a0, 0(s0)` |  |  |  |  |  | IF | ID | EX | MEM | WB |
| `clip a0, a0, x0` |  |  |  |  |  |  | IF | stall | ID | EX |
| `sw a0, 0(s1)` |  |  |  |  |  |  |  |  | IF | ID |
| `addi s0, s0, 4` |  |  |  |  |  |  |  |  |  | IF |

前 10 個週期裡，baseline 沒有 stall；clip 版在第 8 週期有 1 個（`clip` 等 `lw` 的資料）。

## 2. 最後一條指令的 W

| 程式 | 最後一條 | W 所在週期 | 頁面顯示的完成週期 | 一致 |
|---|---|---:|---:|---|
| baseline | `bne` | 1288 | 1288 | 是 |
| clip | `bne` | 648 | 648 | 是 |

## 3. 指令數與多花的週期

表中每一列都有 W，所以列數就是實際完成的指令數：baseline **1157**、clip **453**。

| 多花週期的地方 | 每次 | baseline | clip |
|---|---:|---:|---:|
| `clip` 等 `lw` 的資料（load-use stall） | 1 | 0 | 64 |
| `bne` 等前一條 `addi s2` 的結果（stall，跳不跳都有） | 1 | 64 | 64 |
| `bne` 跳轉後，重新抓迴圈開頭的 `lw`（flush） | 1 | 63 | 63 |
| 合計 | | **127** | **191** |

驗算：週期 = 指令數 + 4（填滿流水線）+ 多花的週期

- baseline：1157 + 4 + 127 = **1288**
- clip：453 + 4 + 191 = **648**

## 4. 表格看不到的部分

flush 沒有直接畫在表上（被丟掉的指令沒有自己的列），是由 `bne` 與下一圈 `lw` 的 W 相差 2 個週期推得的：正常只差 1，多出的 1 個就是 flush。stall 則直接顯示為 `-`。
