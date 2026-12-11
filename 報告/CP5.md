<img width="1917" height="882" alt="clipboard_20261211_182004" src="https://github.com/user-attachments/assets/f62fc920-2682-4f66-b152-904a1e0902d8" />
<img width="1917" height="857" alt="clipboard_20261211_164001" src="https://github.com/user-attachments/assets/7b3bf732-6740-440f-8bb0-cc3de2bd3997" />
<img width="1917" height="1016" alt="ripe2" src="https://github.com/user-attachments/assets/32af72fc-d084-483d-93f7-6f9eb372f308" />
<img width="1917" height="1017" alt="ripe1" src="https://github.com/user-attachments/assets/aeb7ed7c-2c34-4026-9525-68b9d65918de" />
# CP5 實驗報告：RISC-V 裁剪邏輯（TOP2_4 / CLIP）與 WebRISC-V 管線執行分析

## 1. 實驗目標與背景
本實驗針對資料裁剪（Clipping / Saturation）與多筆數值排序篩選（如 `TOP2_4` 封包位元組擷取與範圍限制）運算，在 RISC-V 處理器架構下比較傳統指令序列（Baseline）與自訂 `CLIP` 指令加速方案的執行行為與週期表現，並於 WebRISC-V 網頁模擬環境驗證五級管線運作。

## 2. 執行環境與模擬器設定
* **模擬平台**：WebRISC-V（本機網頁端 `http://localhost/`）[cite: 2, 3]
* **指令集架構（ISA）**：`RV32IM`（32-bit 整數指令集含乘除法擴充）[cite: 2, 3, 4]
* **資料轉傳（Forwarding）**：`Activated`（啟用 EX/MEM 與 MEM/WB 旁路轉傳，降低資料相依停頓）[cite: 2, 3, 4]
* **分支冒險處理（Branch Hazard Handling）**：`Flush Instruction`（分支跳轉發生時清空錯誤預取指令）[cite: 2, 3, 4]
* **程式撰寫規範**：移除 `ecall` 系統呼叫與無窮迴圈，確保組語可於網頁端獨立載入並自然結束執行[cite: 2, 3]

## 3. 演算法與指令加速設計分析

### 3.1 Baseline 實作邏輯
在標準 `RV32IM` 架構下，數值上下限裁剪與大小比較需仰賴多個算術指令（如 `addi`）搭配條件分支指令（如 `blt`、`beq`）與無條件跳轉完成上下界判斷與數值寫回。當輸入資料經過多次比較與分支判斷時，若發生分支預測未命中或跳轉路徑切換，管線會產生指令清空（Flush）與額外指令數開銷。

### 3.2 `CLIP` 自訂指令加速構想
為減少上下限判斷所需的比較與分支指令數量，自訂 `clip` 指令將輸入運算元直接限制在目標區間內並寫回目的暫存器：
* **指令語意**：將來源值依設定上下界進行飽和裁剪（Saturation / Clamping），避免多段條件分支跳轉。
* **預期效益**：
  1. 降低動態執行指令數（Instruction Count），減少分支指令造成的管線 Flush 次數。
  2. 簡化迴圈本體控制流，使管線指令串流更平順。

## 4. WebRISC-V 執行紀錄與數據分析

### 4.1 實測數據彙整
| 版本項目 | 執行架構 | Forwarding / Branch 設定 | 完成週期數 | 執行狀態與說明 |
| :--- | :--- | :--- | :---: | :--- |
| Baseline 測試組語 | `RV32IM` | `Activated` / `Flush Instruction` | **12 clock cycles** | 於 WebRISC-V 順利載入並完成執行，管線各級清空後結束[cite: 2, 4] |
| `CLIP` 加速組語 | `RV32IM` | `Activated` / `Flush Instruction` | 依自訂指令解析整合狀態 | 需於網頁組譯器與 `functions.php` 確認 `clip` 語法支援後載入量測[cite: 3, 4] |

### 4.2 管線與執行觀察
1. **週期與控制流表現**：Baseline 裁剪測試程式在啟用 Forwarding 與 Flush Instruction 的 `RV32IM` 管線下，完整執行耗時 **12 clock cycles**，結束時 IF、ID、EX、MEM、WB 五級管線皆回到淨空狀態[cite: 2, 4]。
2. **分支與資料相依影響**：傳統以 `blt` / `beq` 實作上下界判斷時，分支成立與否會直接影響後續指令是否被 Flush；在資料量放大或內層迴圈重複執行時，分支開銷會隨迭代次數累積。
3. **自訂指令整合注意事項**：WebRISC-V 網頁端組譯器僅內建表列之標準 RV32I/RV32M 與虛擬指令，自訂 `clip` 指令必須同步在後端解析與執行函式支援下，方能直接於編輯器載入並進行週期對比[cite: 3, 4]。

## 5. 結論
本次實驗確立了 WebRISC-V `RV32IM` 管線環境的執行流程與 Baseline 裁剪測試基準（**12 clock cycles**）[cite: 2, 4]。透過比較分支判斷式裁剪與 `clip` 指令化裁剪的設計差異，可清楚看出以單一裁剪指令取代多重條件分支有助於精簡指令數並降低分支控制開銷；後續只要將自訂 `clip` 指令完整介接至組譯器與執行端，即可直接套用同一組測試流程完成量化驗證。
