# Ripes MIN 退休界線更正

## 原始證據及更正原因

原畫面 min-ripes-body-boundary.jpg 顯示 cycle 375、退休 245、GUI IPC 約 0.653。先前以「倒退三個週期」定位三條退出指令，並套入由程式主體算出的 243，未按當前退休計數逐步確認。Ripes 的 retirement counter 在退出尾端並非每個週期增加一條。爭議畫面、含退出畫面及原始 min-ripes.json 均保留原位。工作區 CP5_BOUNDARY_ORIGINAL_20261204 另保存修訂前報告、清單、原圖、ELF、量測紀錄與 ORIGINAL-HASHES.txt。

## 原 ELF 正向單步

使用原 min-ripes-gui.elf（SHA-256 29058d04a5826d437a14a2e94f7c7c3163c6c74ae074f3e72e8f5418c3a26b4e），在已安裝的 Ripes 2.2.6 選定 RV32_5S，純 RV32I，重新載入同一 ELF 並跑到 378／246。從完成回退到 372／242，然後逐一步進向前。讀取 Execution info 中的 cycles 與 instrs. retired，以 GUI 原圖與可存取性控制項的原始數字交叉核對。Console 仍顯示先前退出訊息，停點取即時計數。

| Cycle | 退休 | 觀測 |
|---:|---:|---|
| 372 | 242 | [前一步原圖](min-ripes-cycle-372.jpg) |
| 373 | 243 | [主體退休界線原圖](min-ripes-cycle-373.jpg) |
| 374 | 244 | [後一步原圖](min-ripes-cycle-374.jpg) |
| 375 | 245 | [原爭議圖，已更正解讀](min-ripes-body-boundary.jpg) |
| 378 | 246 | [原退出完成圖](min-ripes-completion.jpg) |

用 GNU objdump 檢查 ELF，再獨立解碼機器字並重播其架構執行順序。三條初始化加 32×7 條固定迴圈指令與 16 條實際執行的條件搬移。第 243 條是 PC 0x28 的最後一次 bne，退出指令位於 0x2C、0x30、0x34。11 個靜態主體機器字與 Web 的載入紀錄一致，重播的 243 個 PC 和助記符與 Web 動態對齊表一致。從 ELF 讀出的 64 個輸入字與提交 header 相同，重播結果與獨立 signed MIN 和 Ripes 讀回檔 32/32 相符。架構重播只用來驗證指令順序及輸出，週期來自 GUI 的直接觀測。

主體 CPI＝373 ÷ 243＝1.534979，IPC＝243 ÷ 373＝0.651475。Web 主體在 358 週期完成相同的 243 條，差為 15 週期。兩者的 cycles 減退休數為 130 與 115。Ripes 含退出的 378／246 保持原值。 [可存取性量測紀錄](min-ripes-boundary-observations.json) · [ELF 與數值驗證](min-ripes-boundary-validation.json)

## Ripes 分支政策及介面

選定的是 Ripes v2.2.6 的 RV32_5S 標準五級模型。原始碼的 PC mux 在未採用轉向時走順序地址。此 RV32I 設定停用 C，順序間距為四 bytes。EX 使用 ID/EX 控制與來源做分支比較，taken 的控制流訊號讓 PC 選 ALU 計出的目標，並經清除訊號使 IF/ID 與 ID/EX 的較年輕指令無效。這是選定模型的固定連線。 [Ripes v2.2.6 RV5S 原始碼，PC 選擇](https://github.com/mortbopet/Ripes/blob/v2.2.6/src/processors/RISC-V/rv5s/rv5s.h#L48-L67) · [EX 比較及目標](https://github.com/mortbopet/Ripes/blob/v2.2.6/src/processors/RISC-V/rv5s/rv5s.h#L98-L111) · [管線清除](https://github.com/mortbopet/Ripes/blob/v2.2.6/src/processors/RISC-V/rv5s/rv5s.h#L153-L169)

直接查看已安裝版本的 Select Processor 對話框，可選處理器模型、ISA extensions、Layout 及暫存器初值。該模型沒有獨立的 branch policy 控制項。原設定圖佐證五級 RV32I 與 forwarding，分支政策由前述原始碼佐證。課程是否接受此一組合，仍可與教師確認。 [原 Ripes 設定畫面](../ripes/ripes-config.png)
