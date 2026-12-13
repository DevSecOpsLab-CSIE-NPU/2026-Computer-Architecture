# CP4 報告：10_CLIP Single-Cycle Datapath 與 Control Unit 整合

## 1. 本次目標
追蹤自訂指令 `10_CLIP`（`clip rd, rs1`）在 Single-Cycle RISC-V 處理器中的完整資料流，標示需重用與需新增的 Datapath 元件、分析既有與新增的 Control Signals，並以課堂示範指令 `MAC` 為對照，評估加入 `CLIP` 對硬體架構的影響。

## 2. 設計內容

### 2.1 `10_CLIP` 的 Single-Cycle Datapath 路徑與元件標示
`clip rd, rs1` 屬於一元 R-type 指令（`opcode = 0001011`、`rs2 = 00000`），語意為 `rd = min(max(rs1, -128), 127)`。其在 Single-Cycle Datapath 中的資料流如下圖所示：

![10_CLIP Single-Cycle Datapath](figures/clip_datapath.svg)

```mermaid
flowchart LR
    PC["PC (重用)"] --> IM["Instruction Memory (重用)"]
    PC --> PC4["PC + 4 Adder (重用)"]
    PC4 --> PC
    IM -->|"opcode / funct3 / funct7"| CTRL["Control Unit (擴充解碼)"]
    IM -->|"rs1 / rd"| RF["Register File (重用 Read Port 1 & Write Port)"]
    RF -->|"Read Data 1 (rs1)"| CLIP["新增 CLIP Functional Unit\n(2× Signed Comparator + MUX)"]
    RF -.->|"閒置"| ALU["Standard ALU (未使用)"]
    CLIP -->|"CLIP Result"| EXMUX["新增 EX Output MUX\n(ClipEn = 1)"]
    ALU -.-> EXMUX
    EXMUX -->|"Bypass Data Memory"| WBMUX["WB MUX / MemToReg = 0 (重用)"]
    DM["Data Memory (未使用)"] -.-> WBMUX
    WBMUX -->|"Write Data (RegWrite = 1)"| RF
    CTRL -.->|"RegWrite=1"| RF
    CTRL -.->|"新增 ClipEn=1"| EXMUX
    CTRL -.->|"MemToReg=0"| WBMUX
```

各階段經過的 Datapath 元件與狀態如下：

| 階段 | 元件名稱 | 是否使用 | 角色（重用 / 新增） | 執行動作說明 |
|---|---|---|---|---|
| **IF** | `PC`、`PC + 4 Adder`、`Instruction Memory` | 使用 | **重用** | 依 `PC` 取出 32-bit `CLIP` 指令，並計算 `PC + 4`（無分支）。 |
| **ID** | `Control Unit` | 使用 | **重用 + 擴充** | 解碼 `opcode = 0001011`、`funct3`、`funct7`，產生對應控制訊號。 |
| **ID** | `Register File` | 使用 | **重用** | 僅透過 **Read Port 1** 讀取 `rs1`；`rs2 = x0` 不使用；結尾透過 Write Port 寫回 `rd`。 |
| **ID** | `ImmGen` | 未使用 | — | 裁切上下界 `127` 與 `-128` 為固定常數，直接內建於 CLIP 硬體單元。 |
| **EX** | `Standard ALU` | 未使用 | — | 標準 ALU 單週期無法同時完成雙邊界比較與三選一輸出，執行 `CLIP` 時旁路。 |
| **EX** | **`CLIP Functional Unit`** | **使用** | **新增** | 實作有號數上下界飽和截斷（詳見 2.2 節）。 |
| **EX** | **`EX Output MUX`** | **使用** | **新增** | 位於 EX 輸出端，由新增控制訊號 `ClipEn` 選擇輸出標準 ALU 或 CLIP Unit 結果。 |
| **MEM** | `Data Memory` | 未使用 | — | 無記憶體讀寫（`MemRead = 0`、`MemWrite = 0`），結果直接繞過。 |
| **WB** | `WB MUX (MemToReg)` | 使用 | **重用** | `MemToReg = 0`，將 EX 結果送回 `Register File[rd]` 寫入。 |

### 2.2 新增 Functional Unit 設計（`CLIP Unit`）
標準 RV32I ALU 單次只能做一個比較或加減運算，無法在單一週期內同時判斷「`rs1 > 127`」與「`rs1 < -128`」。因此我們在 EX 階段與標準 ALU 並聯新增一組純組合邏輯的 **`CLIP Functional Unit`**：

1. **基本實作（2 個有號 Comparator + 兩級 MUX）**：
   - `gt_127 = (signed(rs1) > 127)`
   - `lt_n128 = (signed(rs1) < -128)`
   - 若 `gt_127 == 1` 輸出常數 `0x0000007F`（`127`）；否則若 `lt_n128 == 1` 輸出 `0xFFFFFF80`（`-128`）；否則原封不動輸出 `rs1`。
2. **硬體精簡優化（無需完整 32-bit 減法比較器）**：
   - 因為 `[-128, 127]` 剛好是 8-bit 有號二補數範圍，一個 32-bit 有號數落在 `[-128, 127]` 內，若且唯若高 25 位元 `rs1[31:7]` **全為 0**（`0 ~ 127`）或 **全為 1**（`-128 ~ -1`）：
     - `gt_127 = (~rs1[31]) & (|rs1[30:7])`（正數且高 24 位至少有一位為 1）
     - `lt_n128 = rs1[31] & ~(&rs1[30:7])`（負數且高 24 位非全為 1）
   - 此設計僅需少量 OR/AND 邏輯閘與一組 3-to-1 MUX，面積極小、延遲遠低於 32-bit 加法器。

### 2.3 Control Signals 分析與對照表
在 `Control Unit` 的 Opcode Decoder 中，新增偵測 `opcode == 0001011`（`custom-0`）並搭配 `funct3`、`funct7` 確認為 `CLIP` 指令後，各控制訊號設定如下：

| 指令類型 | `RegWrite` | `ALUSrc` | `MemRead` | `MemWrite` | `MemToReg` | `Branch` | **新增 `ClipEn`** | 說明 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| R-type (`ADD`) | `1` | `0` | `0` | `0` | `0` | `0` | `0` | 走標準 ALU，寫回 `rd` |
| Load (`LW`) | `1` | `1` | `1` | `0` | `1` | `0` | `0` | ALU 算位址，讀 Data Memory 寫回 `rd` |
| Store (`SW`) | `0` | `1` | `0` | `1` | `X` | `0` | `0` | ALU 算位址，寫入 Data Memory |
| Branch (`BEQ`) | `0` | `0` | `0` | `0` | `X` | `1` | `0` | ALU 比較決定是否跳轉 |
| **Custom (`CLIP`)** | **`1`** | **`X` (`0`)** | **`0`** | **`0`** | **`0`** | **`0`** | **`1`** | **走 CLIP Unit，旁路 MEM，寫回 `rd`** |

> **設計替代方案**：若不新增 EX 端的 `ClipEn` 與 2-to-1 MUX，也可以將 WB 端的 `MemToReg`（1-bit）擴充為 2-bit 的 `ResultSrc`（`00` = ALU、`01` = Memory、`10` = CLIP Unit），兩者功能等價；我們選擇 `ClipEn` 方案，可讓既有 `MemToReg` 與 WB 路徑維持最小改動，且未來擴充至 5-stage Pipeline 時更利於 EX/MEM Forwarding。

## 3. 結果與分析

### 3.1 與示範指令 `MAC` 的 Datapath 變化比較
依 W12 討論要求，我們以教師示範的 `MAC`（`rd = rd + rs1 * rs2`）作為對照，比較兩者對 Single-Cycle Datapath 的衝擊：

| 比較面向 | 示範指令 `MAC` (`rd = rd + rs1 * rs2`) | 本組指令 `CLIP` (`rd = min(max(rs1, -128), 127)`) |
|---|---|---|
| **Register File 讀埠需求** | 累加器形式需同時讀 `rs1`、`rs2`、`rd`，需擴充至 **3 個 Read Ports**（大幅增加面積與功耗） | 一元指令僅需讀 `rs1`，完全重用既有 **2R1W Register File**（甚至只用到 1 個 Read Port） |
| **新增 Functional Unit** | 需新增 32×32 Multiplier + 32-bit Adder（硬體成本高） | 僅需 2 個比較器（或 `rs1[31:7]` 邏輯閘）+ MUX（硬體成本極低） |
| **對 Critical Path 的影響** | 乘法加累加延遲極高，極可能拉長整個 Single-Cycle CPU 的 Clock Cycle Time | 組合邏輯深度僅數層邏輯閘，延遲遠小於 `LW`（Instruction Mem + RegFile + ALU + Data Mem + WB），**不會成為 Critical Path** |
| **Control Unit 改動** | 需解碼 `custom-0`，新增乘加控制與選擇訊號 | 需解碼 `custom-0`，僅新增 1-bit `ClipEn`（或擴充 `ResultSrc`） |

### 3.2 關鍵設計推理（5 Whys）
1. **Why 1**：為什麼 `CLIP` 不直接重用標準 ALU，而是並聯新增 `CLIP Functional Unit`？→ 因為標準 ALU 單次只能輸出一個比較結果（如 `SLT`），無法在單一週期內同時判斷上下兩界並輸出飽和常數。
2. **Why 2**：為什麼可以放心在 Single-Cycle 裡新增 `CLIP Unit` 而不怕拖慢整個 CPU？→ 因為 `CLIP` 的運算完全不涉及乘法、除法或記憶體存取，且上下界為 `127` / `-128`（2 的冪次邊界）。
3. **Why 3**：為什麼 `127` 與 `-128` 這個邊界特別有利於硬體實作？→ 因為在二補數表示下，只要檢查高 25 位元 `rs1[31:7]` 是否全為 0 或全為 1 即可判斷溢位方向，不需真正做兩次 32-bit 減法。
4. **Why 4**：為什麼我們選擇在 EX 端加 `ClipEn` MUX，而不是在 WB 端改動？→ 因為在 EX 端就把結果併回主要輸出匯流排，既有 `MemToReg` 訊號不需改位寬，且能直接銜接後續 5-stage Pipeline 的 EX→EX Forwarding。
5. **Why 5**：相較於 `MAC`，`CLIP` 展現了什麼硬體取捨優勢？→ `CLIP` 不需增加 Register File 讀埠也不會拉長 Clock Cycle Time，卻能消除 79.2% 的核心動態指令與所有條件分支，屬於高性價比的輕量級 ISA 擴充。

## 4. 遭遇的問題與解法
一開始討論 Datapath 時，我們原本以為可以直接用既有 ALU 做 `rs1 - 127` 和 `rs1 - (-128)` 來判斷裁切，但畫圖時發現 Single-Cycle 處理器裡只有一顆 ALU，一個時脈週期不可能同時算兩次減法，而且結果也不是減法差值而是 `{127, -128, rs1}` 三選一。後來我們改為在 EX 階段並聯獨立的 `CLIP Functional Unit`，並進一步發現二補數高 25 位元檢查的簡化寫法，既解決單週期雙比較的衝突，也確認了它不會拖慢系統的 Critical Path。

## 5. 白話說明
如果把 Single-Cycle CPU 想像成一條工廠生產線，`CLIP` 指令進入產線後，取指令、拿原料（讀暫存器 `rs1`）和最後出貨（寫回 `rd`）都可以直接沿用原本的機器，甚至完全不需要經過倉庫（Data Memory）。我們只需要在加工區（EX）旁邊多擺一台小巧的「自動限位夾具」（CLIP Unit）和一個切換開關（`ClipEn`）：當控制室認出這是 `CLIP` 指令時，就把開關切過去，原料一秒內就會被夾回 `-128` 到 `127` 之間再送回倉庫，完全不會塞車。

## 6. AI 使用說明
- **使用工具**：Google Gemini / Antigravity
- **使用時機與用途**：協助整理課堂投影片（W11/W12）之 Datapath 與 Control Signals 要求、繪製 `clip_datapath.svg` 架構圖，以及檢核二補數高 25 位元溢位偵測邏輯與 `MAC` 對照分析。
- **組員修改部分**：本組需共同確認控制訊號設計方案（`ClipEn` 獨立 MUX 或 2-bit `ResultSrc`）是否與課堂口頭報告一致，並更新 `CONTRIBUTIONS.md` 補充 CP4 分工內容。
