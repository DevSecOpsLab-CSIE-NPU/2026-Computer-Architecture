# CP4 硬體設計圖說明（CLZ Custom Instruction Datapath）

> 本文件為 CP4 硬體設計圖的文字與 Mermaid 說明，對應 `report/CP4.md`。
> 正式繪圖（draw.io / Excalidraw / SVG）可依以下說明繪製，放入 `report/figures/`。

---

## 1. CLZ 在 5 級 Pipeline 的 Datapath 圖

```mermaid
flowchart LR
    subgraph IF["IF - Instruction Fetch"]
        PC[PC]
        IMem[Instruction Memory]
        Instr[32-bit 指令<br/>opcode=0001011]
    end

    subgraph ID["ID - Instruction Decode"]
        RF[Register File<br/>讀 rs1]
        Dec[Decoder<br/>偵測 custom-0 CLZ]
        Ctrl[Control Unit<br/>clz_en=1, mem_read=0, mem_write=0]
    end

    subgraph EX["EX - Execute"]
        ALU[ALU<br/>標準運算<br/>其他指令使用]
        CLZ[CLZ 優先編碼器<br/>clz_unit<br/>rs1 → 前導零 0..32]
        MuxEX[MUX<br/>選 ALU 結果 或 CLZ 結果]
    end

    subgraph MEM["MEM - Memory Access"]
        DMem[Data Memory<br/>CLZ 不使用<br/>pass-through]
    end

    subgraph WB["WB - Write Back"]
        MuxWB[MUX<br/>選 ALU/CLZ 結果 或 記憶體讀出]
        WB_RF[Register File<br/>寫回 rd<br/>rd=x0 不寫回]
    end

    PC --> IMem --> Instr --> Dec
    RF --> CLZ
    RF --> ALU
    Dec --> Ctrl
    Ctrl --> MuxEX
    ALU --> MuxEX
    CLZ --> MuxEX
    MuxEX --> DMem --> MuxWB
    MuxWB --> WB_RF

    style CLZ fill:#ffd700,stroke:#333,stroke-width:2px
    style MuxEX fill:#bbf,stroke:#333
    style MuxWB fill:#bbf,stroke:#333
```

---

## 2. 不同 Instruction 的 Datapath 路徑比較圖

```mermaid
flowchart TB
    subgraph Common["共用前端（所有指令）"]
    IF1[PC] --> IMem1[Instruction Memory] --> Dec1[Decoder]
    end

    subgraph CLZ_Path["CLZ 單輸入運算"]
    RF1[Register File 讀 rs1] --> CLZ1[CLZ 優先編碼器] --> M1[MUX] --> WB1[Register File 寫 rd]
    end

    subgraph ALU_Path["標準 ALU 雙輸入運算（ADD/SUB/AND等）"]
    RF2[Register File 讀 rs1, rs2] --> ALU1[ALU] --> M2[MUX] --> WB2[Register File 寫 rd]
    end

    subgraph MEM_Path["LW/SW 載入儲存"]
    RF3[Register File] --> ALU2[位址加法] --> DMem1[Data Memory 讀/寫] --> WB3[Register File]
    end

    subgraph MAC_Path["MAC 乘累加（參考）"]
    RF4[Register File 讀 rs1, rs2] --> MULT[乘法器] --> ADD[累加加法器] --> M3[MUX] --> WB4[Register File 寫 rd]
    end

    Dec1 --> CLZ_Path
    Dec1 --> ALU_Path
    Dec1 --> MEM_Path
    Dec1 --> MAC_Path

    style CLZ1 fill:#ffd700,stroke:#333
    style MULT fill:#f96,stroke:#333
    style ADD fill:#f96,stroke:#333
    style DMem1 fill:#fcc,stroke:#333
```

---

## 3. 元件重用分析圖（CLZ vs 標準 RV32IM）

```mermaid
flowchart LR
    subgraph RV32IM_Datapath["標準 RV32IM Datapath 元件"]
    PC[PC]
    IMem[Instruction Memory]
    RF[Register File]
    ALU[ALU]
    DMem[Data Memory]
    Ctrl[Control Unit]
    end

    subgraph CLZ_Usage["CLZ 使用情況"]
    PC_OK[PC ✅ 重用]
    IMem_OK[IMem ✅ 重用]
    RF_OK[RF ✅ 重用]
    ALU_No[ALU ❌ 不使用]
    DMem_No[DMem ❌ 不使用]
    Ctrl_Part[Ctrl ⚠️ 部分重用<br/>新增 clz_en]
    end

    PC --> PC_OK
    IMem --> IMem_OK
    RF --> RF_OK
    ALU --> ALU_No
    DMem --> DMem_No
    Ctrl --> Ctrl_Part
```

**元件重用一覽表：**

| 元件 | CLZ 是否重用 | 說明 |
|------|-------------|------|
| PC | ✅ 是 | 指令取得相同 |
| Instruction Memory | ✅ 是 | 抓取 32-bit 指令相同 |
| Register File | ✅ 是 | ID 讀 rs1，WB 寫 rd |
| ALU | ❌ 否 | CLZ 有獨立優先編碼器，不經過 ALU |
| Data Memory | ❌ 否 | CLZ 不讀不寫記憶體 |
| Control Unit | ⚠️ 部分 | 框架重用，需新增 clz_en、mem_read=0、mem_write=0 |

---

## 4. 新增 Functional Unit 分析圖

```mermaid
flowchart TD
    subgraph CLZ_需要["CLZ 需要新增"]
    CLZ_ENC[CLZ 優先編碼器<br/>核心元件]
    MUX_EX[EX stage MUX<br/>選 ALU 或 CLZ 結果]
    end

    subgraph CLZ_內部["CLZ 優先編碼器內部邏輯"]
    CMP[位段全零比較<br/>comparator-like]
    ADD[小型累加器<br/>+16,+8,+4,+2,+1]
    LOGIC[AND/OR/NOT<br/>組合邏輯]
    end

    subgraph CLZ_不需要["CLZ 不需要"]
    MULT[乘法器]
    ACC[累加器]
    DMem_If[Data Memory 接口]
    BR_CMP[Branch 比較器]
    end

    CLZ_ENC --> CMP
    CLZ_ENC --> ADD
    CLZ_ENC --> LOGIC
```

| Functional Unit | CLZ 是否需要 | 說明 |
|----------------|-------------|------|
| CLZ 優先編碼器 | ✅ 需要 | 核心電路，輸入 32-bit，輸出 5-bit 前導零個數 |
| Comparator | ⚠️ 內部 | 優先編碼器內部用到「位段全零」比較，不需獨立模組 |
| Adder | ⚠️ 內部 | 二分搜尋累加，可由小型加法器實作，不需 32-bit ALU |
| Logic | ✅ 需要 | AND/OR/NOT 組合邏輯構成優先編碼器 |
| 乘法器 | ❌ 不需要 | CLZ 不做乘法 |
| 累加器 | ❌ 不需要 | CLZ 不做累加 |

---

## 5. 以 MAC 為參考：Multiply-Accumulate Datapath 變化

```mermaid
flowchart LR
    subgraph MAC_EX["MAC 在 EX stage 的擴展"]
    RF_MAC[Register File<br/>讀 rs1, rs2]
    MULT[乘法器<br/>rs1 × rs2]
    ADD[累加加法器<br/>乘積 + rd 舊值]
    MuxMAC[MUX<br/>選 ALU / MAC 結果]
    end

    subgraph MAC_Issue["MAC 設計挑戰"]
    Hazard[數據 Hazard<br/>rd 同時是來源與目的]
    MultiCycle[可能需多週期<br/>乘法器延遲長]
    CriticalPath[Clock Cycle Time<br/>乘法器易成 critical path]
    end

    RF_MAC --> MULT --> ADD --> MuxMAC
    MuxMAC --> Hazard
    MULT --> MultiCycle
    MULT --> CriticalPath
```

**MAC 與 CLZ 的 datapath 差異：**

| 設計面向 | CLZ（本組） | MAC（參考） |
|---------|-----------|------------|
| 新增核心元件 | 優先編碼器 | 乘法器 + 累加加法器 |
| 暫存器存取 | 1 讀 1 寫 | 2 讀 1 寫（rd 為累加器來源與目的） |
| Pipeline 周期 | 單週期組合邏輯 | 可能需多週期或乘法器流水線 |
| Critical Path 風險 | 中（優先編碼器邏輯深度） | 高（乘法器延遲通常遠大於 ALU） |
| Hazard 處理 | 無特別需求 | 需處理 rd 累加器的數據 hazard / forwarding |

---

## 6. 需繪製的圖檔清單（放入 report/figures/）

| 檔名 | 內容 | 對應說明 |
|------|------|----------|
| `cp4_datapath_clz.svg` | CLZ 在 5 級 pipeline 的 datapath 圖 | 第 1 節 |
| `cp4_datapath_compare.svg` | 不同 instruction datapath 路徑比較 | 第 2 節 |
| `cp4_components_reuse.svg` | 元件重用分析圖 | 第 3 節 |
| `cp4_functional_units.svg` | 新增 functional unit 分析圖 | 第 4 節 |
| `cp4_mac_compare.svg` | MAC 與 CLZ datapath 對比 | 第 5 節 |

> CP4 的 SVG 圖檔已放在 `report/figures/`：
> - `cp4_datapath_clz.svg`：CLZ 在 5 級 pipeline 的 datapath 圖
> - `cp4_datapath_compare.svg`：不同 instruction datapath 路徑比較
> - `cp4_mac_compare.svg`：MAC 與 CLZ datapath 對比

---

## 7. RTL 檔案清單

| 檔案 | 路徑 | 用途 |
|------|------|------|
| CLZ 優先編碼器 | `rtl/clz_unit.sv` | CLZ 核心硬體單元（EX stage 使用） |
| CLZ 控制訊號 | `rtl/clz_control.sv` | CLZ 指令控制訊號產生器 |
| CLZ 測試平台 | `rtl/tb_clz.sv` | 驗證 CLZ 優先編碼器邏輯 |
