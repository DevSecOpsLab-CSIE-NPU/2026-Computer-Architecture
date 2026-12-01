# Checkpoint 4 報告：ABS 指令資料路徑與控制訊號分析

## 1. 本次目標
本 Checkpoint 旨在分析客製化 RISC-V `abs` 指令（R-type, `custom-0`）在單週期處理器（Single-Cycle Processor）中的執行流程，釐清指令經過的硬體功能元件（Datapath）、多工器（MUX）路徑選擇，以及控制單元（Controller）所產生的 7 條核心控制訊號狀態。

## 2. 設計內容：資料路徑 (Datapath) 與架構圖說明

![RISC-V ABS Datapath 與控制訊號圖](figures/cp4_datapath.png)

### 2.1 圖表設計重點與架構對應
上圖針對 `abs rd, rs1` 指令執行時的硬體資料流與控制訊號進行視覺化標註：

* **紅色粗線與紅框（Active Datapath）**：完整標出 `abs rd, rs1` 執行時實際經過的資料路徑——從 **PC** $\rightarrow$ **INST** 取出指令 $\rightarrow$ 拆出 `rs1[19:15]` 與 `rd[11:7]` 送入 **Register File** $\rightarrow$ 讀取 `rs1` 進入 **ALU (ABS)** 運算 $\rightarrow$ 繞過（Bypass）Data Memory 經由 **MemtoReg MUX** 寫回 `rd`，同時 **PC + 4 Adder** 經 **PCSrc MUX** 更新下一條指令位址。
* **藍色線條與藍框（7 條核心控制線）**：對應 **Controller** 模組，完整標示 7 條控制線狀態：
  1. `Branch = 0`（搭配 AND 閘使 `PCSrc = 0`，選擇 `PC + 4`）
  2. `RegWrite = 1`（寫回結果至 `rd`）
  3. `ALUSrc = 0`（不選用立即數路徑）
  4. `ALUOp = Custom_ABS`（指示 ALU 執行絕對值運算）
  5. `MemRead = 0`（不讀取記憶體）
  6. `MemWrite = 0`（不寫入記憶體）
  7. `MemtoReg = 0`（選擇 ALU 輸出結果，繞過記憶體）
* **淺灰色元件與細線（Idle / Bypassed）**：將未使用的 **Data Memory (MEM)**、**Imm Gen**、**Branch Adder** 與 `rs2 (x0)` 淡化處理，清楚區分實際運作與被繞過的硬體元件。

---

### 2.2 指令執行五階段經過之元件追蹤
當 CPU 執行 `abs rd, rs1` 時，資料與控制訊號依序流經以下硬體元件：

1. **指令擷取階段 (IF)**
   * **PC (Program Counter)**：輸出當前 `abs` 指令的記憶體位址。
   * **Instruction Memory (INST)**：根據 PC 讀取 32-bit 指令碼（例如 `0x0005850B`），並將欄位分配至各匯流排。
   * **PC + 4 Adder**：將目前 PC 值加 4，計算下一條循序指令位址。

2. **指令解碼與暫存器讀取階段 (ID)**
   * **Controller (控制單元)**：接收 `opcode[6:0]` (`0001011`)，並結合 `funct3` (`000`) 與 `funct7` (`0000000`) 進行解碼，輸出 7 條控制線訊號。
   * **Register File (Reg)**：根據 `rs1[19:15]` 讀取來源暫存器數值（`rs2[24:20]` 固定為 `x0`，讀取後不使用）。

3. **執行階段 (EX)**
   * **ALUSrc MUX**：受 `ALUSrc = 0` 控制，選擇暫存器輸出路徑（阻斷立即數產生器路徑）。
   * **ALU (算術邏輯單元)**：接收 `ALUOp` 控制訊號，對 `rs1` 進行絕對值運算（檢測符號位元 `rs1[31]`，若為 `1` 則執行二補數取負，若為 `0` 或 `INT32_MIN` 則直接輸出）。

4. **記憶體存取階段 (MEM - 繞過)**
   * **Data Memory (MEM)**：本指令為純算術運算，不需存取資料記憶體，因此處於閒置狀態（`MemRead = 0`、`MemWrite = 0`）。
   * **Branch 邏輯 (Branch Adder & AND Gate)**：因 `Branch = 0`，AND 閘輸出為 `0`，分支位址被忽略。

5. **寫回階段 (WB)**
   * **MemtoReg MUX**：選擇來自 ALU 的運算結果（繞過 Data Memory 輸出），傳送至 Register File 的 `Write Data` 埠。
   * **Register File (Reg)**：在 `RegWrite = 1` 控制下，於下一個時脈上升緣將結果寫入 `rd[11:7]`。
   * **PCSrc MUX**：受 `Branch & Zero = 0` 控制，選擇 `PC + 4` 更新至 PC。

---

### 2.3 控制單元 (Controller) 7 條控制線真值表

| 所屬模組 | 控制訊號名稱 | 設定值 | 功能與路徑說明 |
| :--- | :--- | :--- | :--- |
| **PC** | `Branch` (`PCSrc`) | `0` | 非分支指令，PCSrc MUX 選擇 `PC + 4` 路徑 |
| **Reg** | `RegWrite` | `1` | 允許將 ALU 算出的絕對值寫回目標暫存器 `rd` |
| **ALU** | `ALUSrc` | `0` | ALUSrc MUX 選擇暫存器輸出，不使用立即數 |
| **ALU** | `ALUOp` | `Custom_ABS` | 指示 ALU 執行有號整數絕對值運算 |
| **MEM** | `MemRead` | `0` | 不從 Data Memory 讀取資料 |
| **MEM** | `MemWrite` | `0` | 不將資料寫入 Data Memory |
| **MEM** | `MemtoReg` | `0` *(選 ALU)* | MemtoReg MUX 選擇 ALU 運算結果寫回暫存器 |

## 3. 結果與分析（待老師公布規範後補充）
* **硬體修改評估**：僅需在 Controller 新增 `custom-0` (`0x0B`) 的解碼邏輯，並在 ALU 內部增加符號位元判斷與二補數邏輯，無需更動記憶體與暫存器架構，不會拉長整體關鍵路徑（Critical Path）。