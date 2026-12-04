# MIN 來源驗證

唯一採用的組別來源為 [課程 PR #44](https://github.com/DevSecOpsLab-CSIE-NPU/2026-Computer-Architecture/pull/44)，在課程本機 clone 的 `cp3-min-pr44` 解析為 `ce2b8be3736edc3e200ea60584d964ec892e1b84`。以 `git rev-parse`、`git ls-tree`、`git show` 及 `git grep -n` 查該 commit 的物件。下列行號均屬此提交。

| 核對項目 | 路徑與行號 | 支持內容 |
|---|---|---|
| 文件入口 | `instructions/02_MIN/README.md:3–5`、`instructions/02_MIN/spec/README.md:3`、`instructions/02_MIN/report/README.md:3–5` | 導向正式語意與唯一整合報告，編碼附件保留，教師 funct 來源待核對 |
| 語意、位寬、正負 | `instructions/MIN/README.md:9–12,18`、`HOMEWORK.md:208–209,226–230`、`report/CP3.md:15–22`、`src/c_baseline/min.c:3–6` | `rd = min_signed(rs1, rs2)`。兩來源及結果皆 32-bit，有號二補數，比較後寫回較小來源完整位元。C 函式用 `int32_t` 並回傳 `(rs1 < rs2) ? rs1 : rs2` |
| 邊界 | `instructions/MIN/README.md:13–15,48–55`、`report/CP3.md:53–58`、`src/tests/test_min.c:17–32` | 相等回傳共同值。負數小於零與正數。INT32_MAX 對 INT32_MIN 得 `0x80000000`。只比較及選值，沒有溢位。C 表含相等、混號、零及極值 |
| 暫存器 | `instructions/MIN/README.md:16`、`report/CP3.md:24`、`src/tests/check_cp3_semantics.py:25–31,126–137` | 先取來源舊值，允許 rd 與任何來源相同，讀 x0 得 0，目的 x0 丟棄寫回，其餘暫存器不變 |
| 格式及 opcode | `HOMEWORK.md:101–112`、`report/CP3.md:126–143`、`instructions/02_MIN/report/自訂指令格式與機器碼.md:3–23` | R-type。欄位依序為 [31:25] funct7、[24:20] rs2、[19:15] rs1、[14:12] funct3、[11:7] rd、[6:0] opcode。課程固定 custom-0 `0001011`（`0x0B`） |
| 組別 funct 欄位 | `report/CP3.md:136–143`、`instructions/02_MIN/report/自訂指令格式與機器碼.md:3,17–23` | 提交採 `funct3=000`、`funct7=0000000`。兩份文件都記錄教師正式分配來源依當時文件尚未核實。本實驗為維持 CP3 至 CP5 的實作連貫性而沿用原組編碼 |
| 機器碼例 | `report/CP3.md:147–172`、`instructions/02_MIN/report/自訂指令格式與機器碼.md:42–46` | `min x10,x10,x11 → 0x00B5050B`，`min x12,x13,x14 → 0x00E6860B`，`min x15,x16,x17 → 0x0118078B`。逐欄反解與二進位核對均通過 |
| RV32I 參考路徑 | `src/rv32im/min_branch.S:11–14`、`src/rv32im/min_branchless.S:13–17`、`src/rv32im/min_s32.S:10–13`、`src/rv32im/min_s32.disasm.txt:7–12` | branch 用有號 `blt`，branchless 用有號 `slt` 加遮罩選值。保存的 `min_s32.o` 反組譯為 `00b54463 00058513 00008067`，屬 RV32I baseline |
| 驗證證據 | `src/tests/check_cp3_semantics.py:70–137`、`src/tests/check_cp3_integration.py:8–45`、`report/CP3.md:218,229–237` | 語意腳本驗證保存 branch ELF 與 Python 模型。整合腳本對三組編碼反解及三個保存 ELF 基準版本做重播。CP3 custom 指令數為設計預期 |

從該 Git 物件以 `git archive` 輸出快照，在快照內重跑兩個腳本。語意檢查通過 11 組文件範例、14 組原測資、49 組 ELF 邊界及 343 組語意模型邊界與寫回檢查。整合檢查通過 3/3 編碼及 42/42 baseline 測試。這些測試未執行自訂 opcode 或量測其週期。 原始語意與整合重跑日誌留存於工作區 CP5_PHASE1/pr44-semantics.log 與 CP5_PHASE1/pr44-integration.log。

## Phase 1.1 編碼決定

本實驗為維持 CP3 至 CP5 的實作連貫性，沿用原組 `funct3=000`、`funct7=0000000`。課程公開分配 CSV 及 README 的 MIN 條目是 `010/0000000`，而 `000/0000000` 與 THRESHOLD 完全衝突。尚無可獨立查核的書面例外核准。此決定適用本組獨立 WebRISC-V 映像。GNU as、objdump 及欄位反解已確認 `0x00B5050B`、`0x00C5850B`。 [編碼核對](MIN_ENCODING_RECONCILIATION.md)
