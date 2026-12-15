# BITREV — 位元反轉（DSP 類，題號 17）

> 本檔為 CP3 正式語意規格，格式依 [HOMEWORK.md 第 6.7 節](../../../HOMEWORK.md#67-各題的規格提交要求)。
> 正式語意以 [HOMEWORK.md 第 6.5 節](../../../HOMEWORK.md#65-dsp-類) 為準。
> 負責人：A（1114405020）

## 語意規格

### BITREV

- **語意（公式）**：

  ```text
  rd[i] = rs1[31 - i],  i = 0 … 31
  ```

  `rd` 的第 i 個位元等於 `rs1` 的第 31−i 個位元，也就是把 32 個位元的順序整個左右顛倒：
  最低位（bit 0）移到最高位（bit 31），bit 1 移到 bit 30，依此類推。

- **運算元與定義域**：

  - 一元運算：只讀取 `rs1`，使用其全部 32 個位元。
  - `rs2` 不使用，編碼時固定填 `x0`（`00000`），硬體忽略其讀出值。
  - 定義域為所有 32-bit 值 `0x00000000 ~ 0xFFFFFFFF`，沒有不合法的輸入。
  - HOMEWORK 6.0 預設數值為有號 32-bit 二補數，但 BITREV 只搬移位元位置、不做算術，
    因此輸入視為有號或無號，輸出的位元圖樣完全相同。

- **結果範圍**：

  - `rd` 為 32-bit，範圍 `0x00000000 ~ 0xFFFFFFFF`，所有值都可能出現。
  - BITREV 是一對一對應（每個輸出恰好來自一個輸入），因此 2³² 種輸入對應 2³² 種不同輸出。
  - 若以有號數解讀，結果的符號位元 `rd[31]` 來自 `rs1[0]`：`rs1` 為奇數時結果為負數。

- **邊界條件與溢位處理**：

  BITREV 不會溢位：它不做加減乘，只重新排列 32 個位元，輸出位元數與輸入相同，
  不會產生進位或超出 32 位元的結果，因此不需要 wrap-around 或飽和處理。

  | 情況 | 行為 |
  |---|---|
  | `rs1 = 0x00000000` | `rd = 0x00000000`（全 0 反轉後仍是全 0） |
  | `rs1 = 0xFFFFFFFF` | `rd = 0xFFFFFFFF`（全 1 反轉後仍是全 1） |
  | 連續執行兩次 `BITREV` | 得到原值：`BITREV(BITREV(x)) = x`，因為 31 − (31 − i) = i |
  | `rd = x0` | 結果被丟棄，`x0` 仍為 0，指令沒有任何可見效果 |
  | `rd = rs1`（同一暫存器） | 合法；先讀出 `rs1` 再寫回，暫存器內容被反轉後的值取代 |

- **測試向量（至少 3 組，含 1 組邊界值）**：

  | # | `rs1` | `rd` 期望值 | 類型 | 手算驗證（二進位） |
  |---|---|---|---|---|
  | 1 | `0x00000001` | `0x80000000` | 邊界值 | `0000 0000 0000 0000 0000 0000 0000 0001` → `1000 0000 0000 0000 0000 0000 0000 0000`：唯一的 1 從 bit 0 移到 bit 31 |
  | 2 | `0x0000000F` | `0xF0000000` | 一般 | `0000 … 0000 1111` → `1111 0000 … 0000`：最低 4 個 1 移到最高 4 位 |
  | 3 | `0x12345678` | `0x1E6A2C48` | 一般 | `0001 0010 0011 0100 0101 0110 0111 1000` → `0001 1110 0110 1010 0010 1100 0100 1000` |

  第 3 組的快速驗算：把 8 個 hex 數字的順序倒過來（`8 7 6 5 4 3 2 1`），
  再把每個 hex 數字內的 4 個位元各自反轉：

  | 原 nibble | `8`=1000 | `7`=0111 | `6`=0110 | `5`=0101 | `4`=0100 | `3`=0011 | `2`=0010 | `1`=0001 |
  |---|---|---|---|---|---|---|---|---|
  | 反轉後 | 0001=`1` | 1110=`E` | 0110=`6` | 1010=`A` | 0010=`2` | 1100=`C` | 0100=`4` | 1000=`8` |

  得到 `0x1E6A2C48`，與期望值一致。

  完整 11 組測資（含 4 組邊界值：`0x00000000`、`0x00000001`、`0x80000000`、`0xFFFFFFFF`）見
  [`../../src/c_baseline/test_vectors.h`](../../src/c_baseline/test_vectors.h)。

- **對應的 RV32IM baseline 片段與指令數**：

  完整程式見 [`../../src/rv32im/bitrev.S`](../../src/rv32im/bitrev.S)（`bitrev` 標籤至 `ret`）。

  ```asm
  bitrev:                         # a0 = 輸入 x，結果也寫回 a0
      # step 1：交換兩個 16-bit 半字（位移 16 不會遺失位元，不需遮罩，3 條）
      slli    t2, a0, 16
      srli    t3, a0, 16
      or      a0, t2, t3

      # step 2：交換每個半字內的兩個 byte（k = 8，8 條）
      lui     t1, 0x00FF0         # t1 = 0x00FF0000
      addi    t1, t1, 0x0FF       # t1 = 0x00FF00FF（L 遮罩）
      xori    t0, t1, -1          # t0 = 0xFF00FF00（U 遮罩）
      and     t2, a0, t1
      slli    t2, t2, 8
      and     t3, a0, t0
      srli    t3, t3, 8
      or      a0, t2, t3

      # step 3 ~ 5：結構同 step 2，遮罩依序為
      #   k = 4：0x0F0F0F0F / 0xF0F0F0F0
      #   k = 2：0x33333333 / 0xCCCCCCCC
      #   k = 1：0x55555555 / 0xAAAAAAAA
      ...
      ret
  ```

  | 項目 | 數值 | 計數方法與工具 |
  |---|---:|---|
  | 靜態指令數 | 36（含 `ret`；不含為 35） | 靜態：GNU RISC-V GCC 16.2.0 組譯，GNU Binutils `objdump` 2.47.20260726 反組譯後逐條計數 |
  | 動態指令數（單次呼叫） | 36 | 動態：核心無迴圈、無條件分支，每次呼叫固定走同一路徑；完整測試程式以 Ripes `v2.2.6-106-g5b8a616` `--iret` 實測 |
  | 條件分支數 | 0 | 反組譯檢查，核心沒有 `beq`/`bne` 等條件分支（`ret` 為 `jalr`，不算條件分支） |

  指令數的組成：

  | 步驟 | 指令 | 條數 |
  |---|---|---:|
  | step 1（k = 16） | `slli`、`srli`、`or` | 3 |
  | step 2 ~ 5（k = 8、4、2、1） | 每步 `lui`、`addi`、`xori`（產生遮罩）＋ `and`、`slli`、`and`、`srli`、`or`（交換） | 8 × 4 = 32 |
  | 返回 | `ret` | 1 |
  | **合計** | | **36** |

  詳細統計見 [`../../src/rv32im/instruction-count-results.md`](../../src/rv32im/instruction-count-results.md)
  與 [`../../report/CP2.md`](../../report/CP2.md)。

## 虛擬碼

### 逐位元版

```text
function BITREV(rs1):              // rs1 為 32-bit
    result ← 0
    for i ← 0 to 31:
        bit    ← (rs1 >> (31 − i)) AND 1    // 取出 rs1 的第 31−i 位（邏輯右移）
        result ← result OR (bit << i)       // 放到 result 的第 i 位
    return result

// 指令執行
if rd ≠ x0:
    x[rd] ← BITREV(x[rs1])
// rs2 不使用
```

這個版本對應 CP1 測試中的 naive 參考實作，用來說明語意；
實際的 RV32IM 版本改用上方的分治 5 步，避免 32 次迴圈。

### 硬體接線版

```text
rd[0]  ← rs1[31]
rd[1]  ← rs1[30]
rd[2]  ← rs1[29]
  …
rd[30] ← rs1[1]
rd[31] ← rs1[0]
```

以 Verilog 表示即為一條拼接（concatenation）敘述，只重新排列導線，不含任何邏輯運算：

```verilog
assign bitrev_out = { rs1[0],  rs1[1],  rs1[2],  rs1[3],  rs1[4],  rs1[5],  rs1[6],  rs1[7],
                      rs1[8],  rs1[9],  rs1[10], rs1[11], rs1[12], rs1[13], rs1[14], rs1[15],
                      rs1[16], rs1[17], rs1[18], rs1[19], rs1[20], rs1[21], rs1[22], rs1[23],
                      rs1[24], rs1[25], rs1[26], rs1[27], rs1[28], rs1[29], rs1[30], rs1[31] };
```

每個輸出位元只接到一個輸入位元，值原封不動地傳過去，所以只需要 32 條交叉的導線，
不需要 AND/OR/XOR 等邏輯閘。接線方式固定（`i → 31 − i`），與輸入值無關，
也不像 ROTL 需要依 `rs2` 的位移量選擇接法，所以 **BITREV 運算本身**連多工器（MUX）都不需要
（CPU 層級仍需在寫回端選擇此結果，見 5 Whys 第 5 層）。

## 指令編碼

R-type，custom-0。各欄位拆解與 3 個機器碼範例見
[`../../report/cp3-b/encoding.md`](../../report/cp3-b/encoding.md)（B 負責）。

```text
31      25 24   20 19   15 14  12 11    7 6       0
+----------+-------+-------+------+-------+---------+
|  funct7  |  rs2  |  rs1  |funct3|  rd   | opcode  |
+----------+-------+-------+------+-------+---------+
```

| 欄位 | 位元 | 值 | 說明 |
|---|---|---|---|
| funct7 | [31:25] | `0000001` | 依教師最新分配表 |
| rs2 | [24:20] | `00000` | 不使用，固定填 `x0` |
| rs1 | [19:15] | 來源暫存器 | 要反轉的 32-bit 值 |
| funct3 | [14:12] | `001` | 依教師最新分配表 |
| rd | [11:7] | 目的暫存器 | 寫回反轉後的結果 |
| opcode | [6:0] | `0001011` | custom-0（0x0B），RISC-V 保留給自訂指令的操作碼 |

範例：`bitrev a0, a0`（`rd = rs1 = x10`）的機器碼為 `0x0205150B`。

## 5 Whys：為什麼 BITREV 不需要 ALU？

> 依 HOMEWORK 7.4，每一層的答案需可驗證。

1. **為什麼 BITREV 不需要 ALU？**
   因為 BITREV 不做任何計算，只把位元換位置。
   *驗證*：公式 `rd[i] = rs1[31 − i]` 的右邊只有一個位元，沒有 `+`、`−`、AND、OR 等運算。
2. **為什麼「只換位置」就不需要邏輯閘？**
   因為邏輯閘只在需要「把兩個以上的位元組合起來」或「把位元反相」時才需要；
   把一個位元原封不動地送到另一個位置，只要一條導線。
   *驗證*：`rd[i]` 對 `rs1[31 − i]` 的真值表是 0→0、1→1，正是導線（恆等函數）的真值表。
3. **為什麼接線可以固定，不需要多工器？**
   因為對應關係 `i → 31 − i` 是常數，不依賴輸入值，也沒有第二個運算元決定接法。
   *驗證*：BITREV 為一元指令、`rs2` 不使用；對照 ROTL 的位移量來自 `rs2`，就必須用 barrel shifter 選擇接法。
4. **既然硬體這麼簡單，為什麼 RV32IM 要 36 條指令？**
   因為 RV32IM 沒有任意重排位元的指令，只能用整個字的 shift、and、or 組合，
   必須分 16/8/4/2/1 五步交換，還要先用指令產生遮罩常數。
   *驗證*：CP2 `bitrev.S` 核心實測 36 條、0 個條件分支（見上方指令數表）。
5. **為什麼值得加入成為自訂指令？**
   因為硬體成本幾乎只有導線，卻能把 36 條指令變成 1 條；CPU 只需讓解碼器辨識
   opcode `0001011` 與 `funct3`/`funct7`，並在寫回端的多工器多接一個來源。
   *驗證*：指令數比較見 [`../../report/cp3-c/instruction-count-comparison.md`](../../report/cp3-c/instruction-count-comparison.md)；
   編碼見 [`../../report/cp3-b/encoding.md`](../../report/cp3-b/encoding.md)。

## 參考資料

| 編號 | 名稱 | 來源（書名／網址、章節或頁碼、存取日期） | 用途 |
|---|---|---|---|
| R1 | HOMEWORK.md | 課程倉庫 `HOMEWORK.md` 第 4、6.0、6.5、6.7、7.4 節，存取日期 2026-10-27 | 語意、格式與 5 Whys 依據 |
| R2 | The RISC-V Instruction Set Manual, Volume I: Unprivileged ISA | riscv-spec-20191213，<https://github.com/riscv/riscv-isa-manual/releases/download/Ratified-IMAFDQC/riscv-spec-20191213.pdf>；§2.1 Programmers' Model（`x0` 恆為 0，p. 14）、§2.2 Base Instruction Formats（R-type 格式，p. 16）、RV32/64G Instruction Set Listings 的 base opcode map（custom-0，p. 129），存取日期 2026-10-28 | 編碼欄位與 `rd = x0` 行為 |
| R3 | 本組 CP2 RV32IM 實作 | [`../../src/rv32im/bitrev.S`](../../src/rv32im/bitrev.S)、[`../../report/CP2.md`](../../report/CP2.md) | baseline 片段與指令數 |
| R4 | 教師現行 custom-0 分配表 | <https://github.com/DevSecOpsLab-CSIE-NPU/2026-Computer-Architecture/blob/main/before-mid-term/custom0_encoding_plan.csv>，BITREV 列，存取日期 2026-12-07 | `funct7=0000001`、`funct3=001` 與機器碼交叉核對 |

---

## 相關檔案

| 路徑 | 內容 |
|---|---|
| `../../src/c_baseline/` | CP1 C baseline：核心函式、測資、測試、Makefile |
| `../../src/rv32im/` | CP2 RV32IM 組合語言與指令統計 |
| `../../report/` | CP1/CP2/CP3 報告（六段式） |
| `../../CONTRIBUTIONS.md` | 個人貢獻聲明 |

## CP1 使用方式

```sh
cd ../../src/c_baseline
make run     # 編譯並執行全部測資
make clean   # 清除執行檔
```

## 小組資訊

| 項目 | 內容 |
|---|---|
| 題目 | BITREV |
| 組名 | 一群瘋子 |
| 組長 | 范芯瑜Fan Xin-Yu |
| 組員 | 范芯瑜Fan Xin-Yu（1114405020）、陳絜歆Chen Jie-Xin（1114405042）、賴俋勳A1SimpleSmile（1114405041）、葉宥樑Allenyeh（1114405012） |
| 分支 | `dev/1114405020`、`dev/1114405042`、`dev/1114405041`、`dev/1114405012` |
