# MIN 同工作負載實驗提案

官方明列個人 TOP2_4 generator、教師 C baseline，以及兩模擬器相同主體及迴圈內替換計算的要求。主分支所有相關路徑、CSV 及課程文件經搜尋，未找到 MIN 專用 CP5 配對、黃金模型、是否必須另外跑 Ripes MIN、或同一份 64-word 教師 Web baseline 的說明。 `instructions/02_MIN/` 有題目導航；其曾用的 C、組語與驗證證據以 PR #44 固定提交為準。

提案保留官方 TOP2_4 輸出及必交截圖。在第二組實驗逐對取官方個人 header 中相鄰兩個完整 32-bit words，形成 32 個不重疊輸入對，另產 32 個 MIN expected words。使用 64 組由八個固定邊界值排列的測試向量做功能測試，與效能用 32 組分開。兩套獨立黃金路徑用 signed unpack 後取 min，與翻轉 bit 31 再做無號排序交叉核對，32/32 個人對與 64/64 邊界對相符。本段記錄量測前的測資驗證。原生成腳本與提案 TSV 留存於工作區 CP5_PHASE1_1。後續依這組輸入執行並驗收，正式配對仍待課程確認。 [個人測資與預期](../inputs/personal-expected.tsv) · [邊界測資與預期](../inputs/edge-expected.tsv) · [後續跨模擬器結果](cross-sim/CROSS_SIM_REPORT.md)

## 固定比較條件

- 決定共同的段位址或符號後，兩模擬器使用同一 RV32I 組語主體。baseline 與 accelerated 使用同一輸入佈局（每筆 rs1、rs2，各四 bytes），每次兩個 `lw`、一個 `sw`，每筆 4-byte 輸出。使用相同暫存器、位址遞增、迴圈分支、初始化與 32 對順序。對照反組譯或組譯表，平台裝載指令與結尾按相同計量邊界記錄。
- 主要 baseline 選 PR #44 `src/rv32im/min_branch.S:10–14` 的 signed `blt` 加條件 `addi`，內聯時直接將兩個 `lw` 的第一個目的暫存器兼作 rd。第一個較小時跳到共同的 store，否則以 `addi rd,rs2,0` 選第二個。等值路徑回傳同一數值。移除函式 call/return，避免把呼叫成本算成指令收益。加速版在同位置用 `min rd,rd,rs2`。PR #44 的 C 與 branchless（`slt/sub/xor/and/xor`）保留當交叉檢查，可選為次比較。
- 以 Ripes MIN baseline、Web MIN baseline、Web MIN custom 三行呈現，完全核對每一筆 output，再報 retired、cycles、CPI/IPC。Ripes 用最後一條有效指令退休邊界，Web 無 ecall。若有終止 stub，明列其動態成本。TOP2_4 單獨報告，MIN 效益只使用等價的 MIN Web 兩版。

需由教師／助教釐清的問題是「可否保留第一段 TOP2_4，另用上述 32 對及獨立 MIN 黃金輸出做兩模擬器的同主體比較？若課程有指定的 MIN 配對、共同 baseline 或 Web 版組語，請提供檔案及計量邊界。」課程處理 CP4 的說明不構成此案 CP4 已繳交的證明。
