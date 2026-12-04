# MIN 編碼核對與適用範圍

| 來源 | opcode / funct3 / funct7 | 證據 |
|---|---|---|
| 公開課程分配 | `0001011 / 010 / 0000000` | 課程 HEAD `46c099c29b5bc51fe7b33edc4db2b33c392ac9b1` 的 `README.md:83` 與 `before-mid-term/custom0_encoding_plan.csv:7`，範例 `0x00B5250B` |
| 小組 CP3 | `0001011 / 000 / 0000000` | PR #44 `ce2b8be3736edc3e200ea60584d964ec892e1b84` 的 `report/CP3.md:126–151` 與 `instructions/02_MIN/report/自訂指令格式與機器碼.md:3–23` |
| 本次 CP5 | `0001011 / 000 / 0000000` | 為維持 CP3 至 CP5 的實作連貫性，沿用原組編碼。尚無可獨立查核的書面例外核准；歷史 CP3 文件保留。 |

課程 `HOMEWORK.md:101–112` 定義 R-type 與 custom-0，`HOMEWORK.md:208–209,226–230` 和 PR #44 `instructions/MIN/README.md:9–18` 支持有號 32-bit 二補數取小、保留來源完整位元、允許重疊及 x0 行為。公開 `instruction_design.csv:8` 是 PR #25 的 CP2 歷史摘要。

| 指令 | funct7 / rs2 / rs1 / funct3 / rd / opcode | 指令字 |
|---|---|---|
| `min a0,a0,a1` | 0 / 11 / 10 / 0 / 10 / 11 | `0x00B5050B` |
| `min a0,a1,a2` | 0 / 12 / 11 / 0 / 10 / 11 | `0x00C5850B` |

以位移、遮罩反解與 GNU as `.insn r` 及 objdump 獨立核對，2/2 PASS。原組譯及反組譯紀錄保存在工作區 CP5_PHASE1_1/min-encoding-check.log。

**相容性限制**。公開 `README.md:74` 與分配表第 2 行把完全相同的 tuple 給 THRESHOLD，連第一個機器碼範例也相同。固定版 WebRISC-V 尚無任何 custom-0 handler，故在本組獨立映像內可唯一解碼。在整合多組指令的映像無法從指令字區分這兩條指令，須另由課程方協調，不在本次實作範圍。
