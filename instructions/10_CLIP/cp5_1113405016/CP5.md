# CP5：CLIP 的 cycles 與 CPI 比較

學號：1113405016　指令：CLIP（opcode `0001011`、funct3 `000`、funct7 `0000001`）

## AI 使用揭露與來源

| 日期 | 工具／來源 | 用途 | 採用的部分與如何驗證 |
|---|---|---|---|
| 2026-12-14 | Claude（Claude Code） | 一步步指導 Ripes、WebRISC-V 的操作，檢查截圖，解釋流水線停頓 | 跑出來的值和 expected 檔一樣 |
| 2026-12-14 | Claude（Claude Code） | 整理這份報告的格式、填入數字表格 | 我拿截圖核對過表格的數字 |
| 2026-12-14 | 組員 1113405032（當時也使用 Claude） | 提供 `functions.php`、`Dockerfile`、`make_programs.py`、`linux.ld` 與映像檔 | 兩版 out_buf[0] 到 [7] 與 [63] 的截圖由 Claude 比對，值相同 |

## 第 1 段：Ripes

設定：5-stage processor、RV32I（不勾 M、C）。程式是課程的 `baseline.c`，換成我的 64 筆輸入。

| cycles | instrs.retired | CPI | IPC |
|---:|---:|---:|---:|
| 2884 | 2192 | 1.32 | 0.76 |

| 元素 | 位址 | 預期值 | Ripes 顯示 |
|---|---|---|---|
| out_buf[0] | 0x11BC | 0x00002364 | 0x00002364 |
| out_buf[1] | 0x11C0 | 0x00000214 | 0x00000214 |
| out_buf[2] | 0x11C4 | 0x00006167 | 0x00006167 |
| out_buf[63] | 0x12B8 | 0x0000375D | 0x0000375d |

![設定](figures/ripes_settings.jpg)
![統計](figures/ripes_stats.jpg)
![out_buf 0 到 7](figures/ripes_out0_7.jpg)
![out_buf 63](figures/ripes_out63.jpg)

## 第 2 段：WebRISC-V

設定：RV32IM、Forwarding Activated、Flush Instruction。兩版用同一份 64 筆輸入。

| 版本 | cycles | instrs.retired | CPI | IPC |
|---|---:|---:|---:|---:|
| 一般版 | 1288 | 1157 | 1.113 | 0.898 |
| CLIP 版 | 648 | 453 | 1.430 | 0.699 |

速度是原本的 1288 ÷ 648 = **1.99 倍**。截圖中的 out_buf[0] 到 [7] 與 [63]，兩版相同。

![設定](figures/web_settings.jpg)
![一般版前 10 週期](figures/web_baseline_first10.jpg)
![一般版完成](figures/web_baseline_done.jpg)
![一般版最後的 W](figures/web_baseline_lastW.jpg)
![一般版 out_buf 0 到 7](figures/web_baseline_out0_7.jpg)
![一般版 out_buf 63](figures/web_baseline_out63.jpg)
![CLIP 版前 10 週期](figures/web_clip_first10.jpg)
![CLIP 版完成](figures/web_clip_done.jpg)
![CLIP 版最後的 W](figures/web_clip_lastW.jpg)
![CLIP 版 out_buf 0 到 7](figures/web_clip_out0_7.jpg)
![CLIP 版 out_buf 63](figures/web_clip_out63.jpg)

同一個一般版在 Ripes 是 1287 週期、1157 條指令。

![一般版在 Ripes](figures/ripes_clipbaseline_stats.jpg)

## 分析

1. CLIP 在做什麼？

CLIP 把數字限制在 −128 到 127。例如輸入 200 會變成 127，輸入 −300 會變成 −128。

2. CLIP 版的 CPI 比較高，為什麼還是比較快？

因為指令比較少：一般版要執行 1157 條，CLIP 版只要 453 條。

## 映像檔

`webrisc-v-app.tar` 超過 GitHub 單檔 100 MB 上限，使用組員 1113405032 建置的版本：[Release](https://github.com/kelejun610-hue/2026-Computer-Architecture/releases/download/cp5-1113405032-docker/webrisc-v-app.tar)

## 遭遇的問題

1. 卡在 WebRISC-V 的設定。打開程式後，由 AI 一步步引導完成。
2. 把輸入資料貼進 `baseline.c` 時蓋掉了主程式，編譯出現 `cannot find entry symbol _start`。重新複製原檔，只換掉 `in_buf` 那一段就解決了。
