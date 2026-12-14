# CP5：CLIP 的 cycles 與 CPI 比較

學號：1113405032　指令：CLIP（opcode `0001011`、funct3 `000`、funct7 `0000001`，`clip a0, a0` = `0x0205050B`）

## AI 使用揭露

| 日期 | 工具 | 用途 | 提問內容摘要 | 採用的部分與如何驗證 |
|---|---|---|---|---|
| 2026-12-14 | Claude（Claude Code） | 修改 `functions.php` | 請它依 CP5 說明，用本組的 CLIP 實作自訂指令 | 採用 6 處修改。驗證：容器內執行 `tools/test_clip_php.php`，機器碼、解碼、10 筆邊界值共 18 項全過 |
| 2026-12-14 | Claude（Claude Code） | 產生 baseline 與 CLIP 組合語言、編譯 `baseline.elf` | 用本組 CP2 的 `clip_slt_mask` 當對照組 | 驗證：WebRISC-V 的 `out_buf` 兩版都是 64/64 正確；`baseline.elf` 的輸出與 `expected_1113405032.txt` 64/64 相同 |
| 2026-12-14 | Claude（Claude Code） | 量測、分析流水線、寫報告初稿 | 統計 stall 與 flush 的次數 | 驗證：1157 + 4 + 127 = 1288、453 + 4 + 191 = 648，與 WebRISC-V 顯示一致 |
| 2026-12-14 | Claude（Claude Code） | 指導 Ripes 與 WebRISC-V 的操作、檢查截圖 | 問每一步要按哪裡、要截什麼圖 | 我自己操作並截圖。驗證：Ripes 的 out_buf[0]–[7] 與 [63] 和 expected 檔逐一比對相同；兩版 WebRISC-V 的 out_buf 相同 |
| 2026-12-14 | Claude（Claude Code） | 在我的電腦上建置、匯出映像檔，並上傳與開 PR | 請它依課程的 Dockerfile 建置並上傳 | 驗證：刪除原映像檔，用 `docker load` 載回 tar 再執行，週期仍是 1288 與 648，輸出 64/64 正確 |

## 第 1 段：Ripes

- 程式：課程的 `baseline.c`（TOP2_4），只換成我的輸入資料。`-march=rv32i -mabi=ilp32 -O2`，以 `ecall` 結束。
- 這支程式編譯後有依資料決定的分支（`bge`），所以週期會隨輸入而不同。
- 設定：5-stage processor、RV32I（不勾 M、C）、有 forwarding 與 hazard detection；分支在 EX 階段判定，跳轉時丟掉後面 2 條

| 項目 | Ripes 實測 |
|---|---:|
| cycles | 2882 |
| instrs.retired | 2194 |
| CPI | 1.31 |
| IPC | 0.761 |

輸出檢查（`out_buf` 起始位址 `0x11BC`）：

| 元素 | 位址 | 預期值 | Ripes 顯示 |
|---|---|---|---|
| out_buf[0] | 0x11BC | 0x0000757E | 0x0000757e ✓ |
| out_buf[1] | 0x11C0 | 0x0000F93C | 0x0000f93c ✓ |
| out_buf[2] | 0x11C4 | 0x0000D745 | 0x0000d745 ✓ |
| out_buf[63] | 0x12B8 | 0x0000EF4B | 0x0000ef4b ✓ |

![設定](figures/ripes_settings.jpg)
![統計](figures/ripes_stats.jpg)
![out_buf 0 到 7](figures/ripes_out0_7.jpg)
![out_buf 63](figures/ripes_out63.jpg)

## 第 2 段：WebRISC-V

### 比較方法

`expected_1113405032.txt` 是 TOP2_4 的答案，CLIP 算不出來。所以第 2 段用同一份 64 筆輸入，比較「一般指令做 CLIP」和「CLIP 指令」，答案另存於 `expected_clip_1113405032.txt`。兩版只有迴圈中的計算不同：

- baseline：本組 CP2 的 `clip_slt_mask`，12 條，沒有隨資料改變的分支
- 加速版：`clip a0, a0`，1 條

### 數值

RV32IM、forwarding 開啟、分支採 flush：

| 版本 | cycles | instrs.retired | CPI | IPC | 最後一條的 W | 輸出 |
|---|---:|---:|---:|---:|---:|---|
| baseline | 1288 | 1157 | 1.113 | 0.898 | 1288 | 64/64 正確 |
| CLIP | 648 | 453 | 1.430 | 0.699 | 648 | 64/64 正確 |

指令數少 61%，週期少 50%，速度是原本的 **1.99 倍**。

### 週期花在哪裡

| 項目 | baseline | CLIP |
|---|---:|---:|
| 指令數 | 1157 | 453 |
| 填滿流水線 | 4 | 4 |
| `clip` 等 `lw` 的資料（每圈 1） | 0 | 64 |
| `bne` 等 `addi` 的結果（每圈 1） | 64 | 64 |
| `bne` 跳轉後丟掉的指令（63 次，每次 1） | 63 | 63 |
| **合計** | **1288** | **648** |

CPI 從 1.113 升到 1.430，不代表變慢。停頓的次數差不多，但指令變少，平均分到每條指令的停頓就變多。另外 `clip` 緊接在 `lw` 後面，多等 1 個週期；baseline 在 `lw` 後面先做 `addi`，不用等。

前 10 週期的表與推導見 `pipeline_analysis.md`。

![WebRISC-V 設定](figures/web_settings.jpg)
![baseline 前 10 週期](figures/web_baseline_first10.jpg)
![baseline 最後的 W](figures/web_baseline_lastW.jpg)
![baseline 完成](figures/web_baseline_done.jpg)
![baseline out_buf 0 到 7](figures/web_baseline_out0_7.jpg)
![baseline out_buf 63](figures/web_baseline_out63.jpg)
![CLIP 前 10 週期](figures/web_clip_first10.jpg)
![CLIP 最後的 W](figures/web_clip_lastW.jpg)
![CLIP 完成](figures/web_clip_done.jpg)
![CLIP out_buf 0 到 7](figures/web_clip_out0_7.jpg)
![CLIP out_buf 63](figures/web_clip_out63.jpg)

### 與 Ripes 的差異

同一支 baseline（Ripes 用 `baseline_ripes_1113405032.s`，只把 `.space 256` 換成等量的 `.word 0`，指令相同）：

| 模擬器 | cycles | instrs.retired |
|---|---:|---:|
| WebRISC-V | 1288 | 1157 |
| Ripes | 1287 | 1157 |

![baseline 在 Ripes 的數值](figures/ripes_clipbaseline_stats.jpg)

差異：WebRISC-V 多 1 週期，出現在最後一次「不跳轉」的 `bne`。WebRISC-V 的 `bne` 會等前一條 `addi` 的結果，不跳轉也停 1 週期（圖中最後一列的 `-`），Ripes 不會。這和課程 CALIBRATION.md 的結果相同。兩版的迴圈尾端相同，所以這個差距不影響結論。

## 映像檔

`webrisc-v-app.tar` 超過 GitHub 單檔 100 MB 上限，所以放在 [Release](https://github.com/kelejun610-hue/2026-Computer-Architecture/releases/download/cp5-1113405032-docker/webrisc-v-app.tar)。

- 大小：179,523,072 bytes
- SHA-256：`b0345f9566bcaea9fc88063d42eba51b0b415309ab10ead77254e94d09e6a069`
- 使用：`docker load -i webrisc-v-app.tar`，再執行 `docker run -d -p 80:80 webrisc-v-app:latest`

## 限制

- 我的 64 筆輸入是 32 位元隨機數，**全部都會飽和**（上 36、下 28），沒有測到範圍內的值。所以另外用 10 筆邊界測資（`vectors_*.s`，含 50、127、−128、0）驗證，兩版都是 10/10 正確。
- baseline 選的是無分支版。CP2 的直覺版 `clip_cmp2` 只要 3–5 條，用它比較的話加速會比較小；但它的週期會隨資料改變。
- 兩版都只算週期數，沒有評估加入 CLIP 後時脈會不會變慢。

## 遭遇的問題

1. WebRISC-V 會把 `li t0, -128` 拆成 11 條指令，baseline 因此一度變成 1928 週期。改寫成 `addi t0, x0, -128` 後是 1288。
2. WebRISC-V 把 `sltiu` 當成有號比較，會算錯負數，所以沒有用 `clip_range`。
3. 第一次編的 `baseline.elf` 輸出全是 0，因為連結器用了沒初始化的 `gp`，加上 `-Wl,--no-relax` 解決。
4. Ripes 不支援 `.space`，載入時報錯，改用 `.word 0` 解決。
5. 重新整理 WebRISC-V 會把架構改回 RV64IM。我第一次拍的 CLIP 圖就是這樣，發現 out_buf 的位址選不到 1308，才知道要改回 RV32IM 重拍。
