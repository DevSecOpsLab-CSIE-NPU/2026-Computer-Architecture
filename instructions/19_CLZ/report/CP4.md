# CP4：CLZ Custom Instruction Datapath 與 5 級 Pipeline 設計

> **課程背景**：本 CP 為期中後 Datapath / 5 級 Pipeline 階段作業。依老師本週（W13，12/01）公告，本週停課以小組討論取代，作業方向為：
> - 比較不同 instruction 的 datapath 路徑，討論哪些元件可以重用。
> - 分析哪些功能需要新增 comparator、adder、logic 或其他 functional unit。
> - 以 MAC 為參考，思考加入 multiply-accumulate 時 datapath 可能需要的變化。
> - 完成各組 Custom Instruction Datapath 圖與簡短說明。
>
> **備註**：HOMEWORK.md §八 註明 CP4–CP6 規格「待教授後納入」，本報告依上述老師公告方向與 README.md Pipeline 說明模板撰寫。若課程後續公告正式 CP4 規格，請以公告為準並補充/修正。

---

## 1. 本次目標

針對 CLZ（Count Leading Zeros）自訂指令，完成 Custom Instruction Datapath 設計：
- 繪製 CLZ 在 5 級 pipeline（IF / ID / EX / MEM / WB）的 datapath 圖。
- 比較 CLZ 與標準 RV32IM 指令的 datapath 路徑差異，找出可重用元件。
- 分析 CLZ 需要新增哪些 functional unit（comparator / adder / logic / 優先編碼器等）。
- 以 MAC 為參考，討論 multiply-accumulate 指令若加入 CPU 時 datapath 需要的變化。

---

## 2. CLZ 指令規格回顧（CP3 內容）

| 項目 | 內容 |
|------|------|
| 指令名稱 | `clz rd, rs1` |
| 格式 | R-type，custom-0，opcode `0001011` (0x0B)，`funct3 = 000`，`funct7 = 0000000` |
| 語義 | `rd = CLZ(rs1)`，`rs2` 不使用（固定 `x0`），結果範圍 `0..32` |
| 運算元 | 一元，僅讀 `rs1`，寫回 `rd` |
| 邊界 | `rs1 = 0x00000000` 時 `rd = 32`；`rs1 = 0x80000000` 時 `rd = 0` |
| 硬體本質 | 優先編碼器 / 前導零偵測器（combinational bit-scan），不存取記憶體 |

---

## 3. CLZ Custom Instruction Datapath 圖

CLZ 在 5 級 pipeline 中的資料流向如下：

```mermaid
flowchart LR
    subgraph IF["IF - Instruction Fetch"]
        PC[PC]
        IMem[Instruction Memory]
        Instr[32-bit 指令]
    end

    subgraph ID["ID - Instruction Decode"]
        RF[Register File<br/>讀 rs1]
        Dec[Decoder<br/>opcode=0001011<br/>funct3=000, funct7=0000000]
        Ctrl[Control Unit<br/>產生 clz_en, mem_read=0, mem_write=0]
    end

    subgraph EX["EX - Execute"]
        ALU[ALU<br/>標準運算]
        CLZ[CLZ 優先編碼器<br/>clz_unit<br/>rs1 → 前導零個數 0..32]
        MuxEX[MUX<br/>選 ALU 結果 或 CLZ 結果]
    end

    subgraph MEM["MEM - Memory Access"]
        DMem[Data Memory<br/>CLZ 不使用<br/>MemRead=0, MemWrite=0]
        Pass[Pass-through / Bubble]
    end

    subgraph WB["WB - Write Back"]
        MuxWB[MUX<br/>選 ALU/CLZ 結果 或 記憶體讀出]
        WB_RF[Register File<br/>寫回 rd<br/>rd = x0 時不寫回]
    end

    PC --> IMem --> Instr --> Dec
    RF --> CLZ
    RF --> ALU
    Dec --> Ctrl
    Ctrl --> MuxEX
    ALU --> MuxEX
    CLZ --> MuxEX
    MuxEX --> Pass --> MuxWB
    DMem --> MuxWB
    MuxWB --> WB_RF
    style CLZ fill:#ffd700,stroke:#333,stroke-width:2px
    style MuxEX fill:#bbf,stroke:#333
    style MuxWB fill:#bbf,stroke:#333
```

**各 stage 對 CLZ 的工作摘要：**

| Stage | CLZ 的工作 | 使用元件 |
|-------|-----------|---------|
| **IF** | 從指令記憶體抓取 32-bit 指令，opcode = `0001011` | PC, Instruction Memory |
| **ID** | 從 Register File 讀出 `rs1`；解碼器偵測 custom-0 CLZ | Register File, Decoder, Control Unit |
| **EX** | CLZ 優先編碼器 (`clz_unit`) 組合邏輯計算前導零個數 | **CLZ 優先編碼器 (新增)**, MUX |
| **MEM** | CLZ 不讀不寫記憶體，`MemRead=0`、`MemWrite=0`，結果直接傳遞 | Data Memory (未使用), Pass-through |
| **WB** | 將 EX 算出的前導零個數寫回 `rd`；若 `rd = x0` 則不寫回 | MUX, Register File |

---

## 4. 不同 Instruction 的 Datapath 路徑比較

為了討論哪些元件可以重用，我們將 CLZ 與標準 RV32IM 指令、以及其他常見 custom instruction 類型進行 datapath 路徑比較：

| 指令類型 | 範例 | Datapath 路徑特點 | 記憶體存取 | ALU 使用 | 新增元件 |
|---------|------|------------------|-----------|---------|---------|
| 純暫存器運算（單輸入） | **CLZ** `rd, rs1` | IF→ID→EX(優先編碼器)→MEM(pass)→WB | 無 | 無（由新增單元取代） | CLZ 優先編碼器 |
| 純暫存器運算（雙輸入） | ABSDIFF `rd, rs1, rs2` | IF→ID→EX(減法+絕對值)→MEM(pass)→WB | 無 | 需減法器/絕對值電路 | ABS 電路 |
| 暫存器運算（累加器） | SAD `rd, rs1, rs2` | IF→ID→EX(ABS+加法累加)→MEM(pass)→WB | 無 | 需加法器、累加器 | 加法器、累加器邏輯 |
| 乘累加運算 | MAC `rd, rs1, rs2` | IF→ID→EX(乘法器+累加器)→MEM(pass)→WB | 無 | 需乘法器、累加器 | **乘法器**, 累加器 |
| 載入/儲存 | LW / SW | IF→ID→EX(位址計算)→MEM(讀/寫記憶體)→WB | 有 | 位址加法器 | 無（標準 RV32IM 已有） |
| 分支指令 | BEQ / BNE | IF→ID→EX(比較)→MEM(pass)→IF(PC 更新) | 無 | 比較器 | 無（標準 RV32IM 已有） |

---

## 5. 元件重用分析（CLZ vs 標準 RV32IM Datapath）

標準 RV32IM single-cycle / 5-stage pipeline datapath 中，以下元件對於 CLZ **可以直接重用**：

| 元件 | 是否重用 | 重用方式 | 說明 |
|------|---------|---------|------|
| **PC (Program Counter)** | ✅ 可重用 | 指令取得時遞增 | 與所有指令相同 |
| **Instruction Memory** | ✅ 可重用 | 抓取 32-bit 指令 | 與所有指令相同 |
| **Register File** | ✅ 可重用 | ID 讀 `rs1`，WB 寫 `rd` | CLZ 只讀一個來源暫存器 |
| **Decoder（解碼器）** | ⚠️ 部分重用 | 需擴展偵測 custom-0 opcode | 需新增偵測 `opcode=0001011`、`funct3=000`、`funct7=0000000` |
| **Control Unit** | ⚠️ 部分重用 | 需新增 `clz_en`、`mem_read=0`、`mem_write=0` 控制 | 現有控制訊號框架可複用，需新增 CLZ 選擇邏輯 |
| **ALU** | ❌ 不直接使用 | CLZ 不經過 ALU 運算 | ALU 仍供其他指令使用，CLZ 有獨立單元 |
| **Data Memory** | ❌ 不使用 | CLZ 不讀不寫記憶體 | `MemRead=0`, `MemWrite=0` |
| **Sign-Extend / Immediate 生成** | ❌ 不使用 | CLZ 是 R-type，無 immediate | 與其他 R-type 指令相同 |
| **Branch 比較器** | ❌ 不使用 | CLZ 無分支行為 | 與其他非分支指令相同 |

**結論**：CLZ 可以重用標準 RV32IM 的 **PC、Instruction Memory、Register File、部分 Control Unit 邏輯**，只需在 EX stage 新增 **CLZ 優先編碼器** 與一個 **2-to-1 MUX**（選擇 ALU 結果或 CLZ 結果）。

---

## 6. 新增 Functional Unit 分析

根據老師要求，分析 CLZ 是否需要新增 **comparator、adder、logic** 或其他 functional unit：

### 6.1 CLZ 需要的新增元件

| Functional Unit | 是否需要 | 說明 |
|----------------|---------|------|
| **CLZ 優先編碼器 / 前導零計數器** | ✅ **需要** | 這是 CLZ 的核心電路，輸入 32-bit `rs1`，輸出 5-bit 前導零個數 (0–32)。對應 RTL：`rtl/clz_unit.sv` |
| **Comparator（比較器）** | ⚠️ 內部使用 | 優先編碼器內部會用到「某位段是否全為 0」的比較，但這屬於優先編碼器內部邏輯，不需要獨立的外部 comparator 模組 |
| **Adder（加法器）** | ⚠️ 內部使用 | 二分搜尋式優先編碼器會累加 count（+16, +8, +4, +2, +1），但可由小型加法器或直接由編碼器邏輯產出，不需要完整 32-bit ALU 加法器 |
| **Logic（邏輯閘）** | ✅ 需要 | 優先編碼器由 AND/OR/NOT 組合邏輯構成，屬於 combinational logic |

### 6.2 CLZ 不需要的元件

| 元件 | 原因 |
|------|------|
| **乘法器 (Multiplier)** | CLZ 不做乘法 |
| **累加器 (Accumulator)** | CLZ 不做累加 |
| **Data Memory 接口** | CLZ 不讀不寫記憶體 |
| **Branch 比較器** | CLZ 無分支行為 |

---

## 7. 以 MAC 為參考：Multiply-Accumulate 的 Datapath 變化

老師要求以 MAC 為參考，思考若加入 **multiply-accumulate (MAC)** 指令時 datapath 可能需要的變化。這有助於理解 CLZ 與較複雜 custom instruction 的硬體差異。

### 7.1 MAC 指令特點（與 CLZ 對比）

| 項目 | CLZ | MAC (`rd = rd + rs1 × rs2`) |
|------|-----|---------------------------|
| 輸入暫存器 | 1 個 (`rs1`) | 3 個概念上 (`rd` 累加器, `rs1`, `rs2`)，但 R-type 只能編碼 2 個來源 |
| 輸出暫存器 | 1 個 (`rd`) | 1 個 (`rd` 同時是累加器來源與目的) |
| 核心運算 | 優先編碼器（組合邏輯） | **乘法器 + 加法器（累加）** |
| 記憶體存取 | 無 | 無 |
| 時脈週期 | 單週期組合邏輯 | 可能需多週期或流水線乘法器 |
| Critical Path 風險 | 優先編碼器邏輯深度 | **乘法器延遲通常遠高於 ALU**，極可能成為 critical path |

### 7.2 MAC 需要的 Datapath 變化

若要在 RV32IM CPU 中加入 MAC 指令，datapath 需要以下重大變化：

1. **新增乘法器 (Multiplier)**：標準 RV32IM ALU 不含乘法器，需新增 array multiplier 或 Wallace tree multiplier 接在 EX stage。
2. **新增累加器邏輯**：MAC 的 `rd` 同時是來源與目的（Read-Modify-Write），5 級 pipeline 中需處理數據 hazard（rd 在 WB 才寫回，下一條 MAC 指令的 EX 階段可能需要前一條的結果）。
3. **新增 3-to-1 或更多輸入的 MUX**：選擇 ALU 結果、乘法器結果、或累加結果。
4. **控制訊號擴展**：新增 `mac_en`、`mult_sel`、`accum_sel` 等控制訊號。
5. **可能需要多週期執行**：若乘法器延遲過長，MAC 指令可能需要佔用多個 clock cycle，或將乘法拆成多個 pipeline stage。

### 7.3 與 CLZ 的對比啟發

| 觀點 | CLZ（本組） | MAC（參考） |
|------|-----------|-----------|
| 新增硬體複雜度 | 低（優先編碼器，組合邏輯） | 高（乘法器、累加器、可能多週期） |
| 對 clock cycle time 影響 | 中（優先編碼器可能成 critical path） | 高（乘法器幾乎一定成 critical path） |
| pipeline 設計難度 | 低（單週期，無 MEM） | 高（需處理累加器 hazard、可能多週期） |
| 元件重用程度 | 高（PC, IR, RF, 控制大部分可重用） | 中（PC, IR, RF 可重用，ALU 基本不使用） |

---

## 8. 遭遇的問題與解法

| 問題 | 解決方式 |
|------|---------|
| 規格尚未公告 | HOMEWORK.md CP4–CP6 規格標示「待教授後納入」，本報告依老師本週（12/01）公告方向撰寫，後續若公告正式規格需補充或修正。 |
| CLZ 優先編碼器是否成 critical path | CP4 階段僅可定性分析，CP5–CP6 需量測 timing 並評估是否需 pipeline 拆分。 |
| R-type 只能編碼 2 個來源暫存器 | CLZ 只需要 1 個來源 (`rs1`)，不受影響；若未來做 MAC 需 3 個來源，需考慮 R4 格式或累加器特別處理。 |
| MEM stage 是否強制所有指令經過 | CLZ 設計為 pass-through，MEM stage 不實際存取記憶體，但資料仍經過 MEM 傳遞至 WB。 |

---

## 9. 白話說明

CLZ 指令就像是「從左邊開始數有幾個 0」的機器。在 CPU 裡，我們在執行階段（EX）加了一個專門數前導零的小電路（優先編碼器），數完之後把答案寫回暫存器（WB）。因為不需要讀寫記憶體，中間的記憶體階段（MEM）可以直接傳遞。這樣做能把原本需要好幾條指令才能完成的工作，壓縮成一條指令。

跟「乘累加 (MAC)」比起來，CLZ 簡單很多：MAC 需要一個乘法器和累加器，硬體複雜、時脈可能變慢；CLZ 只需要一個優先編碼器，硬體成本較低，大部分 CPU 元件（PC、記憶體、暫存器檔）都可以直接重用，不需要額外加記憶體或乘法器。

### 9.1 5 Whys

1. 為什麼要為 CLZ 新增硬體？因為標準 RV32IM 沒有前導零計數指令，軟體需要多條位元檢查指令。
2. 為什麼放在 EX stage？因為 CLZ 是純組合邏輯運算，不需要記憶體存取，EX 是適合的執行位置。
3. 為什麼不使用 MEM stage？因為 CLZ 不讀不寫記憶體，MEM stage 對此指令沒有實際工作。
4. 為什麼 `rd` 在 WB 寫回？因為 5 級 pipeline 的標準寫回階段是 WB，EX 算出結果後經過 MEM 再寫回。
5. 為什麼可能會變成 critical path？因為前導零偵測電路的邏輯深度可能比一般加法器還深，會決定 CPU 的最快時脈。

---

## 10. AI 使用說明

- **工具**：GitHub Copilot（VS Code）、OpenCode（AI coding agent）。
- **用途**：協助整理 5 級 pipeline stage 分工、datapath 路徑比較表、MAC 與 CLZ 的硬體差異分析、撰寫 CP4 報告結構。
- **本組修改**：AI 產生的 pipeline 架構分析與 datapath 比較由組員依 CLZ 實際語意修正；報告文字由組員逐段核對，並標註規格尚待公告。

---

## 11. 相關檔案清單

| 檔案 | 路徑 | 說明 |
|------|------|------|
| CP4 報告 | `report/CP4.md` | 本報告，含 datapath 設計、元件重用分析、MAC 參考分析 |
| CP4 設計圖說明 | `report/CP4_diagram.md` | Mermaid 流程圖與文字說明，對應本報告 |
| CLZ 優先編碼器 | `rtl/clz_unit.sv` | CLZ 核心硬體單元（EX stage 使用） |
| CLZ 控制訊號 | `rtl/clz_control.sv` | CLZ 指令控制訊號產生器 |
| CLZ 測試平台 | `rtl/tb_clz.sv` | 驗證 CLZ 優先編碼器邏輯 |

---

**狀態**：CP4 已根據老師最新方向（datapath 路徑比較、元件重用、新增 functional unit、MAC 參考、datapath 圖）完成。若課程後續公告正式 CP4 規格，請以公告為準並補充實際 timing / cycle 數據。