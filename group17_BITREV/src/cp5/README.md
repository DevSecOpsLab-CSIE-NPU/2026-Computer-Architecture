# BITREV CP5 成品與重現方式

- 個人輸入產生器：`gen_cp5_input.py`
- 個人輸入／黃金輸出：`in_buf_1114405042.h`、`expected_1114405042.txt`
- Ripes RV32I baseline：`ripes_baseline.S`、`ripes_baseline.elf`
- Ripes correctness-only harness：`ripes_verify.S`
- WebRISC-V baseline／加速版：`webriscv_baseline.S`、`webriscv_bitrev.S`
- CP5 來源與測資一致性檢查：`verify_cp5_sources.py`
- Dockerfile：`WebRISC-V/Dockerfile`
- WebRISC-V 修改差異：`functions.php.diff`
- 完整報告：[`../../report/CP5.md`](../../report/CP5.md)

## 個人測資

```bash
python3 gen_cp5_input.py 1114405042
```

產生 64 組可重現 BITREV 輸入，種子使用完整學號。黃金輸出由 Python 逐位元參考函式計算；另以 CP1 C baseline 交叉驗證。CP5 報告列出 `out_buf[0..7]` 與 `out_buf[63]` 的預期／Ripes 實際值，並由 correctness harness 比對 64/64 筆。

## Ripes baseline

```bash
riscv64-elf-gcc -march=rv32i -mabi=ilp32 -nostdlib \
  -Wl,-Ttext=0x0 -Wl,-e,_start -Wl,--no-relax \
  ripes_baseline.S -o ripes_baseline.elf
```

`--no-relax` 避免 linker 將資料位址縮成依賴未初始化 `gp` 的相對載入。量測用 ELF 以 Ripes `RV32_5S`、RV32I 執行；Ripes CLI telemetry 存在 `ripes_baseline_telemetry.json`。正確性另以 `ripes_verify.S` 執行，成功條件是 exit code 0 且 `t5/x30=64`，此 harness 不用於 cycle/CPI 量測。

## WebRISC-V

baseline 與加速版外層迴圈、64 筆資料、載入／儲存、指標更新、計數器、分支及結尾 `nop` 相同；只將 23 條 RV32I 計算指令換成一條 `bitrev a0, a0`。Ripes 輸出區由 `out_buf=0x11C4` 起，WebRISC-V 輸出區由位址 1284 起。

本機實作以 WebRISC-V commit `ea0d51f`、分支 `my-custom-isa` 修改 `WebRISC-V/www/src/functions.php`。版本固定的 source snapshot 保留於本目錄供檢查；Docker build context 是 `WebRISC-V/`，使用其中含 `COPY www/` 的 Dockerfile；上游 bind-mount compose 不作為交付物。本機映像名稱為 `webrisc-v-app:latest`，Docker tar 路徑列於 CP5 報告。

重新建置與 HTTP 測試（從課程 repo 根目錄執行）：

```bash
python3 group17_BITREV/src/cp5/verify_cp5_sources.py
docker build -t webrisc-v-app:latest group17_BITREV/src/cp5/WebRISC-V
docker run -d --name cp5_web -p 8080:80 webrisc-v-app:latest
python3 group17_BITREV/src/cp5/test_webriscv_http.py \
  group17_BITREV/src/cp5/webriscv_baseline.S bitrev-baseline.s \
  group17_BITREV/src/cp5/expected_1114405042.txt
python3 group17_BITREV/src/cp5/test_webriscv_http.py \
  group17_BITREV/src/cp5/webriscv_bitrev.S bitrev-custom.s \
  group17_BITREV/src/cp5/expected_1114405042.txt
docker rm -f cp5_web
```

WebRISC-V 前 10 週期流水線、完成訊息、最後 `W` 與 Data Memory 證據，以及 Ripes 統計／處理器設定截圖均整理在 `report/figures/`。Ripes branch handling 沒有獨立選項，使用 `RV32_5S` 固定模型並在 CP5 報告說明其預設行為。
