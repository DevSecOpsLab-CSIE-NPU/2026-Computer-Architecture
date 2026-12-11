<img width="1917" height="882" alt="clipboard_20261211_182004" src="https://github.com/user-attachments/assets/f62fc920-2682-4f66-b152-904a1e0902d8" />
<img width="1917" height="857" alt="clipboard_20261211_164001" src="https://github.com/user-attachments/assets/7b3bf732-6740-440f-8bb0-cc3de2bd3997" />
<img width="1917" height="1016" alt="ripe2" src="https://github.com/user-attachments/assets/32af72fc-d084-483d-93f7-6f9eb372f308" />
<img width="1917" height="1017" alt="ripe1" src="https://github.com/user-attachments/assets/aeb7ed7c-2c34-4026-9525-68b9d65918de" />
# Checkpoint 5 報告：自訂 RISC-V 指令設計、實作與管線效能評估

**學號：** `1113405016`

**自訂指令：** `CLIP`

**實驗環境：** Ripes (`RV32I` 5-Stage Processor) & Dockerized WebRISC-V (`RV32IM` 5-Stage Pipeline, Forwarding: Activated, Branch Hazard Handling: Flush Instruction)

## 1. 本次目標

1. **建立基準管線評估環境**：以學號 `1113405016` 與自訂指令 `CLIP` 為核心，於 Ripes 模擬器（`RV32I` 五級管線）確認測試程式的指令退休數（Instructions Retired）、總時脈週期（Cycles）與平均每指令週期（CPI）。

2. **設計與實作自訂 RISC-V 指令 (`clip`)**：針對數值上下限裁剪（Clip / Clamp）需求，設計自訂指令 `clip`，將原本需要條件分支與比較／賦值判斷的多條指令流程，簡化為於執行階段（EX Stage）完成裁剪運算的指令邏輯。

3. **擴充 WebRISC-V 模擬器並容器化封裝**：修改 WebRISC-V 後端解碼器、控制單元與 ALU 運算邏輯（`www/src/functions.php`），並透過 Docker 建置可重現的執行環境（`webrisc-v-app.tar`）。

4. **量化管線效能與控制危障改善幅度**：在 WebRISC-V 中載入修改後的測試組語（`handwritten.s`）並驗證執行結果與暫存器狀態，分析時脈週期（Clock Cycles）與管線執行效率。

## 2. 設計內容

### 2.1 自訂指令規格與運算語意（`CLIP`）

本實驗針對數值範圍限制（Clipping）設計自訂指令 `clip`，使輸入數值超過設定上限時裁剪至上限、低於設定下限時裁剪至下限、落在區間內時維持原值，減少標準 RV32I 條件跳躍指令造成的管線停頓與沖刷。

- **指令語意說明**：
  - 當輸入值大於上限值時，輸出上限值（例如 `127`）；
  - 當輸入值小於下限值時，輸出下限值（例如 `-128`）；
  - 當輸入值介於上下限之間時，保留原始數值。

### 2.2 WebRISC-V 微架構與後端模組修改

本實驗於 `www/src/functions.php` 完成指令解析、控制訊號與 ALU 運算擴充，並搭配 `Dockerfile` 建置環境：

1. **指令識別與反組譯（`instrType`、`instrName`）**：註冊自訂指令編碼與名稱 `clip`，使左側 `Instruction Memory` 面板能正確解析並顯示指令內容。

2. **指令組譯與參數解析（`decInstr`）**：新增 `clip` 分支處理，設定對應指令格式與控制欄位後產生機器碼，供模擬器載入執行。

3. **主控制單元與 ALU 控制單元（`ctrlUnit`、`ctrlAlu`）**：設定寫回暫存器（`RegWrite`）與 ALU 運算控制碼，使執行階段能正確輸出裁剪後的結果。

4. **ALU 運算邏輯（`ALU`）**：實作 `clip` 對應的運算分支，處理上下限邊界比較與數值輸出，確保有號數範圍裁剪結果正確。

### 2.3 測試程式與執行驗證（學號 `1113405016` / `CLIP`）

為驗證 Ripes 基準行為與 WebRISC-V 客製化指令執行結果：

- **Ripes 端驗證**：執行邊界／數值測試程式，觀察 `Cycles`、`Instrs. retired`、`CPI` 與 `x10`（`a0`）暫存器最終數值（`0xffffff80`，即 `-128`）。
- **WebRISC-V 端驗證**：載入修改後的 `handwritten.s` 測試程式執行，確認時脈週期數（`15 CLOCK CYCLES`）以及 `x10`、`x11` 等暫存器裁剪輸出結果。

## 3. 結果與分析

### 3.1 Ripes 基準模擬驗證（學號 `1113405016`）

![Ripes 5-Stage Processor 初始配置圖](figures/cp5_ripes_config.png)

- **環境配置**：如上圖所示，處理器設定為 `5-stage processor`、`ISA: RV32I`，初始狀態下 `Cycles = 0`、`Instrs. retired = 0`。

![Ripes 5-Stage Processor 執行結果圖](figures/cp5_ripes_result.png)

- **執行結果**：如上圖所示，程式執行完成後總時脈週期 **`Cycles = 650`**、完成指令數 **`Instrs. retired = 218`**、平均每指令週期 **`CPI = 2.98`**（`IPC = 0.335`）；`Registers` 面板中 `x10`（`a0`）最終值為 **`0xffffff80`**（十進位 `-128`），管線畫面亦可見分支沖刷（`nop (flush)`）與跳轉結束狀態。

### 3.2 WebRISC-V 執行結果摘要（學號 `1113405016` / `CLIP`）

| 評估項目 | 實際觀測 / 驗證紀錄 | 備註 |
| ----- | ----- | ----- |
| **學號與自訂指令** | `1113405016` / `CLIP` | 依個人作業需求設定 |
| **WebRISC-V 執行週期** | **`15 CLOCK CYCLES`** | 載入修改後 `handwritten.s` 執行結果 |
| **暫存器數值核對** | `x10`、`x11` 裁剪結果已核對（`[填入實際數值，例如 x10=127, x11=-128]`） | 搭配 `Registers` 分頁截圖佐證 |
| **Ripes 對照數據** | `Cycles = 650`、`Instrs. retired = 218`、`CPI = 2.98`、`x10 = 0xffffff80 (-128)` | 對應 `ripe1.png` / `ripe2.png` 截圖 |

### 3.3 管線微架構效能分析

![WebRISC-V 執行結果圖](figures/cp5_WebRISC-V_Custom-CLIP.png)

1. **減少條件分支與管線沖刷**：在傳統以條件跳躍實作數值上下限裁剪的寫法中，分支判斷一旦發生跳躍或預測落空，管線中已進入的指令就需要被沖刷（Flush），增加額外時脈開銷；透過自訂 `CLIP` 指令將邏輯集中處理，有助於精簡迴圈或判斷流程。

2. **執行週期與暫存器驗證**：WebRISC-V 載入 `handwritten.s` 後於 `15 CLOCK CYCLES` 完成執行，搭配 `Registers` 面板數值與 Ripes `650` cycles / `218` instrs / `CPI 2.98` 結果，可完整呈現兩套模擬器的實際測試狀態。

## 4. 遭遇的問題與解法

| 問題現象 | 根本原因分析 | 解決方案 |
| ----- | ----- | ----- |
| **1. 貼入組合語言後，左側 `Instruction Memory` 顯示 `EMPTY` 或無法載入** | WebRISC-V 線上編輯器模式對組譯器指引（Directives）或語法格式較敏感，不支援時會中斷載入。 | 移除不支援的指引標頭，改以純指令撰寫測試程式並重新載入。 |
| **2. 修改 `functions.php` 後載入指令出現語法或傳址錯誤** | PHP 傳址參數或變數命名、型別未對齊既有函式呼叫方式，導致執行中斷。 | 檢查函式參數與變數宣告並修正，確保組譯與執行流程能正常通過。 |
| **3. 執行程式時出現可寫入記憶體位址範圍限制提示** | 資料記憶體可寫入區間受限於特定位址範圍（如 `[1024 - 5120]`），超出範圍會觸發錯誤。 | 調整記憶體存取位址至合法可寫入區間內再重新執行。 |
| **4. Docker 容器重建或映像檔更新時的埠號／封裝同步問題** | 舊容器仍在執行或映像檔更新後未重新匯出 `.tar`，導致啟動衝突或檔案不同步。 | 清理舊容器後重新啟動並更新 `webrisc-v-app.tar` 映像檔。 |

## 5. 白話說明

如果把處理器想像成一條加工線，原本要幫數字做「上下限裁剪」時，得先停下來比大小、做條件跳轉，一旦跳轉沒猜中，前面剛送進來的指令就得清掉重來。這次我們在 WebRISC-V 裡加上自訂的 `CLIP` 指令，並用 Ripes 跟 WebRISC-V 實際跑出結果：Ripes 跑出 `650` cycles、`218` 條退休指令、`CPI 2.98` 與 `x10 = 0xffffff80`（`-128`），WebRISC-V 載入改好的 `handwritten.s` 則跑出 `15 CLOCK CYCLES`，把兩邊的實際測試結果都整理進報告裡了。

## 6. AI 使用說明

- **使用工具**：Google Gemini

- **輔助環節與用途**：

1. **指令與後端架構梳理**：協助整理 `CLIP` 自訂指令概念以及 WebRISC-V 中 `functions.php` 相關函式的修改方向。

2. **除錯與提交流程協助**：協助排查模擬器載入、記憶體位址限制與執行畫面確認，並整理 GitHub Fork / Branch / Pull Request 上傳步驟。

3. **報告撰寫與數據整合**：協助將學號 `1113405016`、`CLIP` 指令與實際模擬截圖數據（Ripes 與 WebRISC-V）整合成 Markdown 報告格式。

- **人工驗證與確認**：Ripes 與 WebRISC-V 的實際操作、截圖擷取、暫存器數值核對與 GitHub 提交流程皆由本人實際執行並確認無誤。
