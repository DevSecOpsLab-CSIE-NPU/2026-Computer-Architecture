# CP5 報告：10_CLIP 客製化指令的 Cycles 與 CPI 比較

- **學號 / 姓名**：`1114405035` 賴彥廷（所屬題目：`10_CLIP`）
- **對應檢查點**：CP5（Pipeline 基礎，W13；Hazard 與 Forwarding 原因分析留至 CP6）

---

## AI 使用揭露（必交）

| 日期 | 工具 | 用途 | 提問內容摘要 | 採用的部分與你如何驗證 |
|---|---|---|---|---|
| 2026/12/04 | Google Gemini / Antigravity | 整理 CP5 作業流程、修改 WebRISC-V `functions.php`、撰寫無 `ecall` 測試組語與報告框架 | 依 `top2_4_demo/ripes/ASSIGNMENT.md` 產生學號 `1114405035` 測資、在 WebRISC-V 加入 `clip` 指令並建立 `Dockerfile` 與比較組語 | 採用 `functions.php` 6 處修改（`ALU`、`ctrlUnit`、`ctrlAlu`、`decInstr`、`instrName`、`instrType`）與組語骨架；驗證方式：（1）於容器內以 `php -l` 檢查語法通過（`No syntax errors detected`），並以 PHP CLI 單獨測試 `ALU("01100", ...)`（`200 -> 127`、`128 -> 127`、`127 -> 127`、`50 -> 50`、`0 -> 0`、`-50 -> -50`、`-128 -> -128`、`-200 -> -128`）與 `decInstr("clip a0, a1", 32) -> 0x0205850B`、`decInstr("clip a0, a0", 32) -> 0x0205050B`（對應教師分配表 `funct3=000`、`funct7=0000001`）；（2）於 Ripes 實測核對 `out_buf[0..7]` 與 `out_buf[63]` 與 `expected_1114405035.txt` 完全一致（`2682` cycles、`2010` retired）；（3）修正組語資料位址至 WebRISC-V Static Data 可寫區段 `1024..1124`（`0x400..0x464`），於 WebRISC-V 實測核對兩版 `s0 = 124`、記憶體 `1088..1124` 輸出值為 `-128, -128, -127, -50, 0, 50, 126, 127, 127, 127`，且 `EXECUTION COMPLETED IN N` 與流水線表最後 `W` 欄完全吻合（Baseline `194`、Custom `137`）。 |
| 2026/12/13 | Google Antigravity | 產生個人 ELF、找出 `out_buf` 位址、寫 Ripes 版 CLIP 組語、用模型預測 cycles | 本機沒有 RISC-V gcc，請 AI 解析教師提供的 `baseline.elf`，把 `.data` 裡的 `in_buf`（`0x10B0`，256 bytes）換成學號資料；並寫 Python 版 RV32I 模擬器，依 Ripes（分支在 EX 決定）與 WebRISC-V `engine.php`（分支在 ID 決定）的 hazard 規則預測 cycles | 採用 `baseline_1114405035.elf`、`clip_ripes_baseline.s`，以及預測值（只拿來對照，不當成實測值）；驗證方式：（1）確認 patch 前的 `in_buf` 64 個 word 和 `baseline.c` 完全相同，patch 後只有 `0x10B0..0x11AF` 這 255 bytes 有變；（2）模擬器算出的 `out_buf[0..7]`、`[63]` 和 `expected_1114405035.txt` 一致；（3）CLIP 程式的 instrs 算出 141 / 104，和手算相同；（4）以 `Ripes.exe --mode cli --proc RV32_5S` 實測核對：`baseline_1114405035.elf` 實測 `instrs.retired = 2010`、`cycles = 2682`（與預測值 `2680` 僅差 `ecall` 排空流水線之 2 週期）；`clip_ripes_baseline.s` 實測 `instrs.retired = 141`、`cycles = 189`、`x8 (s0) = 124`，與模型預測值 **100% 完全吻合** |
| 2026/12/13 | Google Antigravity | 修正 WebRISC-V Static Data 位址（`1024..1124`）、建置 Docker 映像檔並自動化瀏覽器載入與截圖驗證 | 檢查 `engine.php` 確認可寫入資料記憶體起點為 `1024`（`0x400`），執行 `docker build`、`php -l` 與單元測試，並於瀏覽器 `http://localhost/`（設定 `RV32IM`、`Forwarding: Activated`、`Flush Instruction`）執行 Baseline 與 Custom `CLIP` | 採用更新位址後之兩份組語與 `webrisc-v-app.tar`；驗證方式：（1）瀏覽器畫面核對 Baseline 顯示 `EXECUTION COMPLETED IN 194 CLOCK CYCLES`、`s0/fp = 124`，最後一條 `bne` 之 `W` 位於第 `194` 欄；（2）Custom 版顯示 `EXECUTION COMPLETED IN 137 CLOCK CYCLES`、`s0/fp = 124`，流水線表第 26 列正確反組譯顯示 `clip a0, a0, x0`（`F=26, -=27, D=28, X=29, M=30, W=31`），最後一條 `bne` 之 `W` 位於第 `137` 欄；（3）以 `docker load -i webrisc-v-app.tar` 重新載入驗證映像檔可獨立運作 |

---

## 1. 本次目標
本階段（CP5）分為兩段量測與比較：
1. **第 1 段（Ripes）**：以學號 `1114405035` 產生個人輸入資料，於 Ripes 5-stage 流水線量測 RV32I baseline 的 `cycles`、`instrs.retired`、`CPI`、`IPC`，並核對 `out_buf` 輸出正確性。
2. **第 2 段（WebRISC-V）**：於上游 `Mariotti94/WebRISC-V`（`ea0d51f`）自建分支 `my-custom-isa` 加入 `10_CLIP` 指令，封裝為 `webrisc-v-app.tar`，比較 `10_CLIP` baseline 與自訂指令版的執行週期與 `CPI`，並與 Ripes 結果對照。

---

## 2. 第 1 段：Ripes Baseline 量測（學號 `1114405035`）

### 2.1 個人輸入資料與預期輸出
已執行 `python3 gen_input.py 1114405035`，產出：
- 輸入陣列：[in_buf_1114405035.h](../top2_4_demo/ripes/in_buf_1114405035.h)（已整合至 [baseline_1114405035.c](../top2_4_demo/ripes/baseline_1114405035.c)）
- 預期輸出：[expected_1114405035.txt](../top2_4_demo/ripes/expected_1114405035.txt)

必檢核位址對應值（`out_buf[0..7]` 與 `out_buf[63]`）：

ELF 符號表裡的位址：`in_buf = 0x000010B0`（`.data`），`out_buf = 0x000011B0`（`.bss`），`out_buf[i]` 的位址是 `0x11B0 + 4i`。

| Index | 位址 | `in_buf[i]` | `expected_out_buf[i]` | Ripes 實測記憶體值 | 比對結果 |
|---:|---|---|---|---|---|
| 0 | `0x000011B0` | `0x637CF1B4` | `0x0000637C` | `0x0000637c` | **PASS** |
| 1 | `0x000011B4` | `0x026B167C` | `0x00006B7C` | `0x00006b7c` | **PASS** |
| 2 | `0x000011B8` | `0x4C706E3A` | `0x00006E70` | `0x00006e70` | **PASS** |
| 3 | `0x000011BC` | `0x183B4493` | `0x00003B44` | `0x00003b44` | **PASS** |
| 4 | `0x000011C0` | `0xF05E1767` | `0x00005E67` | `0x00005e67` | **PASS** |
| 5 | `0x000011C4` | `0x0718E10B` | `0x00000B18` | `0x00000b18` | **PASS** |
| 6 | `0x000011C8` | `0xAE3E81AC` | `0x0000AE3E` | `0x0000ae3e` | **PASS** |
| 7 | `0x000011CC` | `0x656C9FE3` | `0x0000656C` | `0x0000656c` | **PASS** |
| 63 | `0x000012AC` | `0x78269534` | `0x00003478` | `0x00003478`（`x15` / `0x12AC`） | **PASS** |

### 2.2 Ripes 模擬器設定與數值表
- **編譯指令**：
  ```bash
  riscv64-elf-gcc -march=rv32i -mabi=ilp32 -nostdlib -Wl,-Ttext=0x0 baseline_1114405035.c -o baseline_1114405035.elf
  ```
  > 本機沒有安裝 RISC-V gcc，所以 `baseline_1114405035.elf` 是拿教師的 `baseline.elf` 改出來的：只把 `.data` 裡 `in_buf` 的 64 個 word 換成 `in_buf_1114405035.h` 的值，`.text` 一個 byte 都沒動。因為兩份 `.c` 只差在 `in_buf` 的初始值，用 gcc 重新編譯會得到相同的指令，這個做法等價。日後如果裝了 gcc，請用上面的指令重編一次再確認。
- **處理器設定**：`RISC-V 5-Stage Processor`（CLI 代號 `RV32_5S`，ISA = `RV32I`，啟用 Forwarding 與 Hazard Detection；分支於 EX 階段解析，Taken 沖刷 2 個氣泡）

| 指標 | Ripes Baseline 實測值 | 模型預測值 | 計算式 / 說明 |
|---|---:|---:|---|
| `cycles` | **`2682`** | 2680 (+2 `ecall`) | 執行至 `ecall` 完成時之總週期數 |
| `instrs.retired` | **`2010`** | 2010 | 執行至 `ecall` 之退休指令數（含結尾 `li a7, 93`、`li a0, 0`、`ecall`） |
| `CPI` | **`1.3343`** | 1.3333 | `2682 / 2010 = 1.334328...` |
| `IPC` | **`0.7494`** | 0.7500 | `2010 / 2682 = 0.749440...` |

> 實測週期拆解：`2010`（退休指令）+ `4`（流水線填充）+ `64`（每次迴圈 `lw a3` 後緊接 `slli` 之 load-use stall）+ `301 × 2`（條件分支跳轉沖刷氣泡）+ `2`（`ecall` 排空週期）= **`2682`**，與實測完全吻合；結尾暫存器 `x15 = 0x00003478` 亦與 `out_buf[63]` 預期值一致。

> [!NOTE]
> 反組譯 `baseline.elf` 後發現，`imax` / `imin` 被 gcc 編成「`bge` 跳過一條 `mv`」，迴圈裡有 8 個**會依資料跳或不跳**的 `bge`。所以 cycles 其實會隨輸入改變：用教師的原始資料，模型預測 1989 條指令、2701 cycles；用我的學號資料是 2010 條、2680 cycles。這和 `ASSIGNMENT.md` 寫的「cycles 不會因輸入資料而改變」不同，以實測為準。

### 2.3 第 1 段必附截圖
- [x] **設定截圖**：Ripes 流水線、Forwarding、分支處理設定（`5-stage processor`、`RV32I`，啟用 Hazard Detection 與 Forwarding）
  ![Ripes Processor Config](figures/cp5_ripes_config.png)
- [x] **統計截圖**：同一張圖中同時顯示完成後 `cycles = 2682`、`instrs.retired = 2010`、`CPI = 1.33`、`IPC = 0.749`
  ![Ripes Execution Stats](figures/cp5_ripes_stats.png)
- [x] **輸出截圖**：Memory 視窗同時顯示 `out_buf` 位址與數值，完整涵蓋 `out_buf[0..7]`（`0x000011B0..0x000011CC`）以及 `out_buf[63]`（`0x000012AC = 0x00003478`）
  ![Ripes Memory out_buf 0..15](figures/cp5_ripes_outbuf.png)
  ![Ripes Memory out_buf 46..63](figures/cp5_ripes_outbuf_63.png)

---

## 3. 第 2 段：WebRISC-V 自訂指令實作與比較（`10_CLIP`）

### 3.1 WebRISC-V 修改內容（基於 `ea0d51f`，分支 `my-custom-isa`）
我們依教師分配表 `before-mid-term/custom0_encoding_plan.csv`，在 `WebRISC-V/www/src/functions.php` 修改以下 6 處以支援一元自訂指令 `clip rd, rs1`（`opcode = 0x0B`、`funct3 = 000`、`funct7 = 0000001`、`rs2 = x0`）：
1. `ALU()`：新增 ALU 控制碼 `"01100"`，將 `rs1` 低 32 位元以有號二補數裁切至 `[-128, 127]`。
2. `ctrlUnit()`：新增 `case hexdec('0B')`，設定 `EX = "100000"`、`MEM = "00000"`、`WB = "10"`。
3. `ctrlAlu()`：於 `case "10"` 辨識 `opcode == 0x0B`、`funct3 == 0`、`funct7 == 1` 時回傳 `"01100"`。
4. `decInstr()`：新增 `case 'clip'`，以 R-type 編碼（`funct3 = 0`、`funct7 = 1`）；若採 2 運算元語法 `clip rd, rs1` 則自動補上 `$rs2 = 'x0'`。
5. `instrName()`：新增 `0x0B`（`funct3 = 0`、`funct7 = 1`）反組譯顯示名稱 `'clip'`。
6. `instrType()`：將 `hexdec('0B')` 歸類為 `'R'` 型指令，避免流水線停住。

完整 `git diff`（亦存於 [functions.php.diff](../instructions/10_CLIP/cp5/functions.php.diff)，完整檔案見 [functions.php](../instructions/10_CLIP/cp5/functions.php) 與 [Dockerfile](../instructions/10_CLIP/cp5/Dockerfile)）：
```diff
diff --git a/www/src/functions.php b/www/src/functions.php
index baa2df0..c37b7cb 100644
--- a/www/src/functions.php
+++ b/www/src/functions.php
@@ -359,6 +359,20 @@ function ALU($controllo,$dato1,$dato2)
       $risultato=$HI_val;
       break;
 
+    case "01100": //CLIP (custom-0): rd = min(max(signed32(rs1), -128), 127)
+      $xlen=isset($_SESSION['XLEN'])?$_SESSION['XLEN']:32;
+      $val32=BinToGMP(substr(GMPToBin($dato1,$xlen,0),$xlen-32,32),0);
+      if (gmp_cmp($val32,"127")>0) {
+        $risultato="127";
+      }
+      else if (gmp_cmp($val32,"-128")<0) {
+        $risultato="-128";
+      }
+      else {
+        $risultato=$val32;
+      }
+      break;
+
     default:
       $risultato="0";
       break;
@@ -506,6 +520,11 @@ function ctrlUnit($instruction)
       $mem="00000";
       $wb="10";
       break;
+    case hexdec('0B'): //custom-0 (CLIP)
+      $ex="100000";
+      $mem="00000";
+      $wb="10";
+      break;
 
     //type I
     case hexdec(13):
@@ -752,6 +771,16 @@ function ctrlAlu($ctrl,$funct7,$funct3,$op)
             break;
         }
       }
+      else if ($op==hexdec('0B'))
+      {
+        switch($funct3)
+        {
+          case hexdec(0):
+            if ($funct7==hexdec(1)) //clip (funct7=0000001)
+              $function_ret="01100";
+            break;
+        }
+      }
       else if ($op==hexdec(13))
       {
         switch ($funct3)
@@ -839,6 +868,18 @@ function decInstr($istr,$XLEN)
       decTypeR($a,$rd,$rs1,$rs2);
       break;
 
+    case 'clip':
+      $tipo='R';
+      $op=hexdec('0B');
+      $funct3=hexdec(0);
+      $funct7=hexdec(1);
+      decTypeR($a,$rd,$rs1,$rs2);
+      if ($rs2=='ERR' || $rs2=='')
+      {
+        $rs2='x0';
+      }
+      break;
+
     case 'addw':
       if ($XLEN==64) {
         $tipo='R';
@@ -2477,6 +2518,16 @@ function instrName($op,$funct3,$funct7,$rs2)
         break;
     }
   }
+  else if ($op==hexdec('0B'))
+  {
+    switch ($funct3)
+    {
+      case hexdec(0):
+        if ($funct7==hexdec(1))
+          $function_ret='clip';
+        break;
+    }
+  }
   else if ($op==hexdec('3B'))
   {
     switch ($funct3)
@@ -2704,7 +2755,7 @@ function instrType($op)
   $op=intval($op);
   $type='';
 
-  if (($op==hexdec(33))||($op==hexdec('3B')))
+  if (($op==hexdec(33))||($op==hexdec('3B'))||($op==hexdec('0B')))
   {
     $type='R';
   }
```

### 3.2 測試程式與功能驗證
兩份測試程式主體完全相同、皆不含 `ecall`，僅替換迴圈內計算區段（輸入置於 Static Data 區段起始位址 `1024..1060` 即 `0x400..0x424`，輸出置於 `1088..1124` 即 `0x440..0x464`，同時符合 WebRISC-V 可寫範圍 `[1024, 5120]` 與 Ripes 記憶體配置）：
- Baseline：[clip_webriscv_baseline.s](../instructions/10_CLIP/rv32im/clip_webriscv_baseline.s)（`instrs.retired = 141`，可於 WebRISC-V 與 Ripes 直接共用執行）
- 自訂指令版：[clip_webriscv_custom.s](../instructions/10_CLIP/rv32im/clip_webriscv_custom.s)（`instrs.retired = 104`）
- **PHP CLI 單獨驗證結果**：
  - `php -l /var/www/html/src/functions.php`：`No syntax errors detected`
  - `ALU('01100', ...)`：`200 -> 127`、`128 -> 127`、`127 -> 127`、`50 -> 50`、`0 -> 0`、`-50 -> -50`、`-127 -> -127`、`-128 -> -128`、`-200 -> -128`
  - `decInstr('clip a0, a1', 32)` -> `00000010000001011000010100001011` (`0x0205850B`)；`decInstr('clip a0, a0', 32)` -> `0x0205050B`
- **輸出正確性驗證**：兩版執行完畢後，暫存器 `s0 (x8)` 皆為 **`124`**（`0x7C`），且記憶體 `1088..1124`（`0x440..0x464`）依序皆為 **`-128, -128, -127, -50, 0, 50, 126, 127, 127, 127`**，與黃金模型完全一致。

### 3.3 WebRISC-V 實測數值比較表

| 版本 | `EXECUTION COMPLETED IN N` | 流水線表最後 `W` 欄 | `instrs.retired` | `CPI` (`cycles / instrs`) | `IPC` (`instrs / cycles`) | `s0` 輸出檢查 |
|---|---:|---:|---:|---:|---:|:---:|
| RV32I Baseline | **`194`** | **`194`** | **`141`** | **`1.3759`** | **`0.7268`** | **`124` (PASS)** |
| Custom `CLIP` | **`137`** | **`137`** | **`104`** | **`1.3173`** | **`0.7591`** | **`124` (PASS)** |
| **變化量 / 加速比** | **-57 週期 (-29.38% / 加速 `1.416×`)** | **-57 週期 (`1.416×`)** | **-37 條 (-26.24%)** | **-0.0586 (-4.26%)** | **+0.0323 (+4.45%)** | **完全一致** |

**週期組成拆解核對**（與 WebRISC-V `ea0d51f` 實測值 `194` / `137` 完全吻合）：

| 版本 | 指令數 | 填充 | Stall 氣泡 | Flush 氣泡 | 預測 cycles（W 欄） | CPI | IPC |
|---|---:|---:|---:|---:|---:|---:|---:|
| RV32I Baseline | 141 | 4 | 27 | 22 | **194** | 1.376 | 0.727 |
| Custom `CLIP` | 104 | 4 | 20 | 9 | **137** | 1.317 | 0.759 |
| 差值 | -37 | 0 | -7 | -13 | **-57（加速 1.416×）** | -0.059 | +0.032 |

> 依 `ASSIGNMENT.md` 的說法，頁面上的 `EXECUTION COMPLETED IN N` 應該和最後一條指令的 `W` 欄位相同（頁面顯示的是 `clock - 1`）。前 10 個週期都還在「初始化輸入資料」那段，沒有任何 hazard，所以兩個版本的前 10 週期流水線表應該一模一樣：第 k 條指令在第 k 週期進 IF、第 k+4 週期到 W；到第 10 週期為止，第 1～6 條已經完成 W。

### 3.4 與 Ripes 數值對照及分支週期差異說明

將**同一支** [clip_webriscv_baseline.s](../instructions/10_CLIP/rv32im/clip_webriscv_baseline.s)（141 條動態指令，資料位址 `1024` / `1088` 同時相容兩模擬器）分別於 Ripes `RV32_5S` 與 WebRISC-V 預設組態（Forwarding 啟用、Branch Resolution in ID）執行對照（Custom 版因 Ripes 不支援自訂 opcode `0x0B` 會當成 NOP，僅於 WebRISC-V 執行）：

| CLIP Baseline（141 條） | Ripes 實測（`RV32_5S`） | WebRISC-V 實測 | 實測差距（WebRISC-V − Ripes） |
|---|---:|---:|---:|
| `cycles` | **`189`** | **`194`** | **`+5` 週期** |
| `instrs.retired` | **`141`** | **`141`** | `0` |
| `CPI` | **`1.3404`** | **`1.3759`** | `+0.0355` |
| `IPC` | **`0.7460`** | **`0.7268`** | `-0.0192` |
| `s0 (x8)` 檢查 | **`124` (`0x7c`)** | **`124` (`0x7c`)** | 一致 (PASS) |

**兩個模擬器的分支模型不同**（整理自 Ripes 校準紀錄和 WebRISC-V `engine.php` 第 417–465、692–701 行）：
- **Ripes**：分支和 `jal` 在 EX 決定，有跳就 flush 2 條（+2），沒跳 +0；分支的運算元可以用 forwarding 拿到，所以不會因為分支而 stall。
- **WebRISC-V**：分支和 `jal` 在 ID 決定，有跳只 flush 1 條（+1）。可是如果分支要讀的暫存器剛好是前一條 ALU 指令寫的，不管跳不跳都要先 stall 1 週期。

把 CLIP baseline 的分支依這兩個條件分類（預測）：

| 分支類別 | 出現的指令 | 次數 | Ripes 每次 | WebRISC-V 每次 | 差距小計（WebRISC-V − Ripes） |
|---|---|---:|---:|---:|---:|
| 有 RAW、有跳 | `bge`（輸入 ≥ 127）×3、`blt`（-200）×1、`bne` ×9 | 13 | 2 | 1+1 | 0 |
| 有 RAW、沒跳 | `bge` ×7、`blt` ×6、最後一次 `bne` ×1 | 14 | 0 | 1 | **+14** |
| 沒有 RAW、有跳 | `jal x0, clip_done` ×9 | 9 | 2 | 1 | **−9** |
| 合計 | | | 44 | 49 | **+5** |

- **觀察到的現象**：實測 WebRISC-V 為 **`194` 週期**、Ripes 為 **`189` 週期**，WebRISC-V 比 Ripes 多出 **`5` 個週期**（與上表逐條分支推算之 `+14 - 9 = +5` 完全吻合）。教師校準程式 `calib` 只差 1 個週期，是因為它只有最後一次不跳的 `bne` 會造成差距；而 CLIP baseline 的計算區段裡，每個條件分支（`bge`、`blt`）與迴圈結尾 `bne` 前面都緊接著寫入比較暫存器的 `addi`（不跳轉時共產生 14 次 `+1` 週期差距），另外 9 次無相依的無條件跳轉 `jal` 則在 WebRISC-V 各少 1 週期（`-9`），淨差距正好為 `+5` 週期。
- **對結論的影響**：這個差距來自兩個模擬器固定的分支模型，沒有改變「自訂 `CLIP` 會變快」的結論。Custom 版把整段含 2～3 個分支 / 跳轉的計算區段收成一條沒有分支的 `clip`，這段的差距來源也就整個消失了。（hazard 和 stall 的詳細機制留到 CP6 分析。）

### 3.5 CPI 變化的數量來源（WebRISC-V 實測拆解）

$$\text{cycles} = \text{指令數} + 4 + \text{stall 氣泡} + \text{flush 氣泡}$$

- **Baseline**：194 = 141 + 4 + 27（`bge` ×10、`blt` ×7、`bne` ×10，每次都是分支讀到前一條 `addi` 寫的暫存器）+ 22（有跳的 `bge` ×3、`blt` ×1、`jal` ×9、`bne` ×9）。
- **Custom**：137 = 104 + 4 + 20（`lw a0` 後面馬上接 `clip a0, a0` 的 load-use ×10、`bne` ×10）+ 9（`bne` 有跳 ×9）。
- **結論**：cycles 少了 57，其中 37 來自指令變少，20 來自氣泡變少（stall 少 7、flush 少 13）。CPI 只從 1.376 降到 1.317，因為 Custom 版自己又多了 10 次 load-use stall，把「少了分支氣泡」的好處抵掉一部分。要看加速效果，應該看總 cycles（加速 1.416×），不是只看 CPI。

### 3.6 第 2 段必附截圖與交付檔
- [x] **流水線表截圖（Baseline：前 10 個週期 ＋ 最後一條指令 `W` 所在欄位標示）**
  - 前 10+ 個週期（涵蓋週期 `1..10` 及第 1 輪迴圈分支 stall/flush 軌跡）：
    ![WebRISC-V Baseline Pipeline Table (First 10+ Cycles)](figures/cp5_webriscv_base_pipe10.png)
  - 結尾最後一條指令 `bne t3, x0, -112` 之 `W` 所在欄位（紅框標示第 **`194`** 欄，與完成週期一致）：
    ![WebRISC-V Baseline Pipeline Table Final W Column 194](figures/cp5_webriscv_base_lastw.png)
- [x] **流水線表截圖（Custom `CLIP`：前 10 個週期 ＋ 最後一條指令 `W` 所在欄位標示）**
  - 前 10+ 個週期（涵蓋週期 `1..10`，並於週期 `26..31` 清楚顯示自訂指令 `clip a0, a0, x0` 之 `F - D X M W` 執行軌跡）：
    ![WebRISC-V Custom CLIP Pipeline Table (First 10+ Cycles & clip instruction)](figures/cp5_webriscv_custom_pipe10.png)
  - 結尾最後一條指令 `bne t3, x0, -56` 之 `W` 所在欄位（紅框標示第 **`137`** 欄，與完成週期一致）：
    ![WebRISC-V Custom CLIP Pipeline Table Final W Column 137](figures/cp5_webriscv_custom_lastw.png)
- [x] **完成週期與暫存器截圖（`EXECUTION COMPLETED IN N CLOCK CYCLES` 與 `s0/fp = 124`）**
  - RV32I Baseline（`EXECUTION COMPLETED IN 194 CLOCK CYCLES`、`s0/fp = 124`）：
    ![WebRISC-V Baseline Completion](figures/cp5_webriscv_base_end.png)
  - Custom `CLIP`（`EXECUTION COMPLETED IN 137 CLOCK CYCLES`、`s0/fp = 124`）：
    ![WebRISC-V Custom CLIP Completion](figures/cp5_webriscv_custom_end.png)
- [x] **輸出記憶體截圖（`Data Memory` 同時顯示 `out_buf` 位址 `1088..1124` 與 10 筆數值 `-128, -128, -127, -50, 0, 50, 126, 127, 127, 127`）**
  - RV32I Baseline `Data Memory`（`Addr. 1088..1124`）：
    ![WebRISC-V Baseline Data Memory out_buf](figures/cp5_webriscv_base_datamem.png)
  - Custom `CLIP` `Data Memory`（`Addr. 1088..1124`）：
    ![WebRISC-V Custom CLIP Data Memory out_buf](figures/cp5_webriscv_custom_datamem.png)
- [x] **匯出並驗證之 Docker 映像檔與設定檔**：`webrisc-v-app.tar`（`171.2 MB`，位於 `WebRISC-V/webrisc-v-app.tar`，因映像檔超過 100 MB 依課程規定不納入 Git repo）、[Dockerfile](../instructions/10_CLIP/cp5/Dockerfile)、[functions.php](../instructions/10_CLIP/cp5/functions.php) 與 [functions.php.diff](../instructions/10_CLIP/cp5/functions.php.diff)

---

## 4. 本機建置與驗證指令備忘

```powershell
# 1. 建置 WebRISC-V Docker 映像檔（在 WebRISC-V/ 目錄下）
docker build -t webrisc-v-app:latest .

# 2. 於容器內檢查 PHP 語法並單獨測試 ALU() 與 decInstr()
docker run --rm webrisc-v-app:latest php -l /var/www/html/src/functions.php
docker run --rm webrisc-v-app:latest php -r "require '/var/www/html/src/functions.php'; \$_SESSION['XLEN']=32; var_dump(ALU('01100','200','0'), ALU('01100','-200','0'), ALU('01100','50','0'), decInstr('clip a0, a1', 32));"

# 3. 啟動測試網頁（http://localhost/）
docker run -d --name webriscv_app -p 80:80 webrisc-v-app:latest

# 4. 測試完畢後停止並匯出 webrisc-v-app.tar
docker rm -f webriscv_app
docker save -o webrisc-v-app.tar webrisc-v-app:latest
```
