# CP5:客製化指令的 cycles 與 CPI 比較

對應專題檢查點 **CP5**(Pipeline 基礎,W13)。流水線的 hazard 與 forwarding 分析留到 **CP6** 再處理,本次只要求比較數值與描述現象。

本作業分兩段:

1. **第 1 段**:在 Ripes 上量測 RV32I baseline 的基本數值。
2. **第 2 段**:在 WebRISC-V 上量測 baseline 與客製化指令版本,並與第 1 段比較。

允許使用 AI 工具協助,但必須依下方「AI 使用揭露」完整說明。

---

## AI 使用揭露(必交)

請在報告開頭附上表格,每使用一次 AI 就列一行:

| 日期 | 工具 | 用途(例如:解釋 stall、寫組語、除錯) | 提問內容摘要 | 採用的部分與你如何驗證 |
|---|---|---|---|---|

- 沒有使用 AI 也要寫「未使用」。
- 「如何驗證」必須具體,例如「在 Ripes 單步確認 cycle 5 時 instrs.retired = 1」。
- 只寫「已檢查」不算驗證。

---

## 計數規則(兩段都要遵守)

- **程式主體相同**:兩段使用的 baseline 與加速版主體完全相同,只能在迴圈內替換計算部分。
- **結束方式**:
  - Ripes:程式可以用 `ecall`(a7 = 93),或在最後一條指令之後的位址設 breakpoint。
  - WebRISC-V:**不可使用 `ecall`**(a7 = 93 會進入 SYSCALL ERROR 停住),讓指令執行完即可。
- **cycles**:
  - Ripes:讀取 instrs.retired 等於總指令數時的 cycles。
  - WebRISC-V:讀取流水線表中最後一條指令的 `W` 所在的欄位編號。
- **CPI** = cycles / instrs.retired;**IPC** = instrs.retired / cycles。
- **clock rate** 不作為比較指標(Ripes 的顯示值與 WebRISC-V 的週期模型不同)。

---

## 第 1 段:Ripes 的 baseline 數值

0. **產生你的個人輸入資料**:輸入資料以你的**完整學號**作為隨機種子,每位同學不同。
   ```bash
   cd top2_4_demo/ripes
   python3 gen_input.py <你的學號>      # 例如 python3 gen_input.py 1114405003
   ```
   會產生 `in_buf_<學號>.h`(輸入資料)與 `expected_<學號>.txt`(`out_buf` 的預期值)。
   把 `baseline.c` 中的 `in_buf[]` 陣列換成 `in_buf_<學號>.h` 的內容,其餘程式不變。
1. 以你修改後的 `baseline.c` 產生 `baseline.elf`(`riscv64-elf-gcc -march=rv32i -mabi=ilp32 -nostdlib -Wl,-Ttext=0x0`,結束方式依 Ripes 的說明)。
2. 在 Ripes 中選擇 5 級流水線、RV32I,記錄 forwarding 與分支處理方式。
3. 執行至結束,記錄 cycles、instrs.retired、CPI、IPC。
4. 檢查輸出:`out_buf` 的值必須與 `expected_<學號>.txt` 一致(抽查至少三個位址)。

**注意**:cycles 與 instrs.retired 不會因輸入資料而改變(這段迴圈沒有依資料而分歧的分支),所以只比對數值無法辨別抄襲。**一定要提交你自己的 `out_buf` 值與 `expected_<學號>.txt` 的對應結果。**

**交付**:
- Ripes 設定的截圖(流水線、forwarding、分支處理)。
- 數值表(cycles、instrs.retired、CPI、IPC)。
- 輸出檢查的截圖或數值,並附上你的 `in_buf_<學號>.h` 與 `expected_<學號>.txt`(或它們的前三筆值)。

---

## 第 2 段:WebRISC-V 的比較

1. 使用教師提供的 WebRISC-V 版 baseline(沒有 `ecall`,程式主體與第 1 段相同)。
2. 在 WebRISC-V 中貼入程式,按 **Load into Memory**,再執行。
3. 記錄完成時間(`EXECUTION COMPLETED IN N CLOCK CYCLES`),並在流水線表中找出最後一條指令的 `W` 欄位,確認兩者是否一致。
4. 加速版使用你自己的客製化指令,重複步驟 1–3。

**交付**:
- 逐週期的流水線表(前 10 個週期)截圖,兩段各一份。
- 數值表:baseline 與加速版在 WebRISC-V 的 cycles、instrs.retired、CPI、IPC。
- 與第 1 段 Ripes 的數值對照,說明差異並描述它出現在哪些指令。

**注意**:WebRISC-V 與 Ripes 在某些分支情況下的 cycles 會差 1 週期。報告中必須標出你觀察到的差距,並說明它是否影響你的比較結論。差距的原因(hazard 與 stall)於 CP6 分析。

---

## WebRISC-V 操作指南(CP5 必讀)

### 一、啟動:自行建置 `webrisc-v-app.tar`

> 課程不直接提供映像檔。每位同學要用自己修改後的 `www/` 建置映像檔,再匯出成 `webrisc-v-app.tar`。映像檔只含 PHP 執行環境與你的 `www/`,不含其他人的程式碼。

**1. 從 GitHub 取得上游原始碼(必須自行 clone,並固定版本)**

```bash
git clone https://github.com/Mariotti94/WebRISC-V.git
cd WebRISC-V
git checkout ea0d51f        # 作業指定的版本,不要使用其他 commit
git checkout -b my-custom-isa
```

- 請在你自己的分支(`my-custom-isa`)上修改,不要在 `main` 上直接改。
- 課程 repo 中的 `top2_4_demo/webriscv/www/src/` 是同一版本的 PHP 原始碼(未修改),可用來比對你的檔案是否被誤改:
  ```bash
  # 假設課程 repo 與 WebRISC-V 位於同一上層目錄
  diff -r ../2026-Computer-Architecture/top2_4_demo/webriscv/www/src www/src
  ```
  除了你刻意修改的檔案外,應該沒有其他差異。

**2. 自行實作你的指令於 `www/src/functions.php`**

需要修改的位置(說明只列出位置與功能,不提供程式碼):

| 位置 | 功能 |
|---|---|
| `ctrlUnit()` | 解碼:這個 opcode 要用哪一組 EX / MEM / WB 控制碼 |
| `ctrlAlu()` | 指派 ALU 控制碼 |
| `ALU()` | 實作運算的結果 |
| `instrType()` | 指令型別(否則流水線可能在這條指令停止) |
| `instrName()` | 顯示名稱 |
| `decInstr()` | 組譯器:把組合語言轉成機器碼 |

- 每改完一處,都要用 `php -l` 檢查語法,並用 PHP CLI 單獨測試 `ALU()` 與 `decInstr()`。
- 完成後用 `git diff` 檢查你改了哪些行,並把 diff 附在報告中。

**3. 建立 `Dockerfile`**(放在 `WebRISC-V/` 根目錄;原始版本沒有 `COPY` 那一行,必須加上,否則映像檔裡沒有你的程式碼):

```dockerfile
FROM php:8.0-apache

RUN apt-get update && \
    apt-get -y install libgmp-dev && \
    docker-php-ext-install gmp

COPY www/ /var/www/html/
```

**4. 建置映像檔**

```bash
docker build -t webrisc-v-app:latest .
```

**5. 啟動並測試**(容器內若沒有你的程式碼,網頁會是 Apache 預設頁面)

```bash
docker run -d --name webriscv_app -p 80:80 webrisc-v-app:latest
```

開啟 `http://localhost/`。測試通過後,先停止並移除容器:

```bash
docker rm -f webriscv_app
```

**6. 匯出 tar**

```bash
docker save -o webrisc-v-app.tar webrisc-v-app:latest
```

繳交時附上 `webrisc-v-app.tar`、`Dockerfile`,以及你修改的 `www/src/functions.php`。

**注意**:

- 每次修改 `www/` 後都要重新 `docker build`,舊映像檔不會自動更新。
- 不要把 `docker-compose.yml` 的 `volume` 寫法當成交付物;交付物必須是包含程式碼的映像檔。
- 驗證 tar 能用:在另一個目錄執行 `docker load -i webrisc-v-app.tar` 後重新 `docker run`,確認頁面可開啟,而且你的指令可以執行。

**替代方式(僅供開發時使用)**:若只想快速測試、不想每次 build,可以用 volume 掛載 `www/`:

```bash
docker run -d --name webriscv_app -p 80:80 -v "$PWD/www":/var/www/html webrisc-v-app:latest
```

這種方式不能作為繳交的映像檔。

開啟 `http://localhost/`。

### 二、輸入程式

1. 在 **ASSEMBLY EDITOR** 中貼上組合語言(不要加 `ecall`)。
2. 按 **Load into Memory**,程式會載入記憶體並回到流水線頁面。
3. 不要用 **Insert in Textbox**(它只會插入範例程式)或 **Clear Textbox**(它會清空文字框)。

### 三、執行

- **Step Forward**:往前執行一個週期,適合逐週期觀察。
- **Execute ALL**:一次執行到結束。
- **Step Back**:回到前一個週期。

### 四、讀取數值

| 要讀的數值 | 位置 | 說明 |
|---|---|---|
| 目前週期 | 左側面板的 `current cycle: N` | 執行中顯示 |
| 完成週期 | 左側面板的 `EXECUTION COMPLETED IN N CLOCK CYCLES` | 顯示值是 `clock - 1`,與流水線表的 `W` 欄位對照 |
| 逐週期的流水線 | 左側的 **EXECUTION TABLE** 按鈕 | 會開一個 600×400 的小視窗,若被瀏覽器擋住,請允許彈出視窗 |
| 完整表格 | 小視窗中的 **Show Entire Table** | 預設只顯示最後 50 個週期;表格超過 50 週期時才會出現此按鈕 |
| 暫存器值 | 暫存器(Registers)表格 | 結束後檢查 `a0` 等暫存器的值 |

**找最後完成的週期**:在完整表格中找最後一條指令,看它的 `W` 所在欄位,欄位上方的數字就是它完成的週期。

### 五、常見問題

- **`ecall` 會卡住**:WebRISC-V 只支援 a7 = 1、4、5。a7 = 93 會顯示 `SYSCALL ERROR` 並停住,所以程式必須讓指令自然跑完,不要用 `ecall` 結束。
- **表格只顯示最後幾列**:預設只顯示最後 50 個週期,要看前面的週期,請按 **Show Entire Table**。
- **數值對不上**:先確認程式是否已按 **Load into Memory**,再執行;建議每次都重新開啟 `http://localhost/` 再載入,避免上一次的狀態影響結果。
- **暫存器全是 0**:通常是程式還沒執行完,或沒有按 Execute ALL。

## 客製化指令的實作提醒

- 未知 opcode 在兩個模擬器中都會**被靜默當成 NOP**,程式仍會跑完,但結果錯誤。因此每次都要檢查輸出值,不能只看 cycles。
- 在 WebRISC-V 中,新指令需要修改多個位置:解碼、ALU 控制碼、ALU 運算、指令名稱、指令型別、組譯器。漏掉任何一處都可能讓流水線在該指令停止。
- 用 `top2_4 a0, a1` 的範例先確認組譯後的機器碼,再開始做完整程式。

---

## 評分

| 項目 | 配分 | 說明 |
|---|---:|---|
| 功能正確 | 25 | 兩個模擬器中的輸出與黃金模型一致 |
| 數值表 | 20 | 第 1、2 段的數值完整,計數規則正確 |
| 逐週期對照 | 20 | 前 10 週期的流水線表與數值一致 |
| 差異分析 | 20 | 說明 CPI 變化的數量來源(指令數、氣泡數),並描述兩模擬器的差異 |
| AI 揭露 | 15 | 揭露完整,驗證具體 |

**抽查**:教師可能要求現場在模擬器中修改輸入或設定,並預測結果。

---

## 附註

- 本文件不附參考答案。請依自己的設計完成。
