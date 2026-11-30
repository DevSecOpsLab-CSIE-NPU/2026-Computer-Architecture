# WebRISC-V vs Ripes 校準紀錄

目的:確認 WebRISC-V 的 cycle 計數與 Ripes 一致,之後才能用 WebRISC-V 比較 TOP2_4。

## 測試程式(純 RV32I,無記憶體存取)

主體(33 條動態指令):

```
addi a0, x0, 0
addi a1, x0, 10
loop:
addi a0, a0, 1
addi a1, a1, -1
bne  a1, x0, loop
addi a2, a0, 5
```

- 對應檔案:`calib_body.elf`(Ripes 用,無 `ecall`,breakpoint 設在 `0x00000018`)
- 完整版 `calib.s` / `calib.elf` 額外含 `addi a7, x0, 93` 與 `ecall`(動態 35 條)
- WebRISC-V 用的組語:`calib/calib_webriscv.txt`(scratchpad,不含 exit)

## 結果

| 指標 | WebRISC-V | Ripes(body-only) | Ripes(完整,含 exit) |
|---|---:|---:|---:|
| cycles | 56(頁面顯示 `clock-1`) | 55 | 59 |
| instrs.retired | 33 | 33 | 35 |
| CPI | 1.70 | 1.67 | 1.69 |
| IPC | 0.589 | 0.600 | 0.593 |
| clock rate | 不適用 | 10.08 | 10.41 |

## 注意事項

- Ripes 的 clock rate 是介面顯示值,不能與 WebRISC-V 的週期模型直接比較。
- WebRISC-V 的 `ecall` 只支援 a7 = 1、4、5,a7 = 93 會進入 `SYSCALL ERROR` 並停住,所以 WebRISC-V 版本不含 exit。
- 目前 cycles 差 1。未確定是 WebRISC-V 的 `clock-1` 顯示造成的 off-by-one,還是兩邊 cycle 定義不同。

## 逐週期對照(已完成)

| instrs.retired | Ripes cycle | WebRISC-V W 欄 | 結果 |
|---:|---:|---:|---|
| 1 | 5 | 5 | 一致 |
| 2 | 6 | 6 | 一致 |
| 3 | 7 | 7 | 一致 |
| 4 | 8 | 8 | 一致 |
| 5(第一次 bne,跳轉) | 9 | 9 | 一致 |
| 6(跳轉後第一條) | 12 | 12 | 一致(跳轉代價 2 週期) |
| 32(最後一次 bne,不跳轉) | 54 | 55 | **差 1** |
| 33(addi a2) | 55 | 56 | 差 1(由前一條延續) |

- Ripes 模型:33 條 + 4 週期流水線填充 + 9 次跳轉 × 2 週期代價 = 55,與 Ripes 吻合。
- WebRISC-V 多出的 1 週期來自最後一次不跳轉的 `bne`(它的 W 在第 55 欄)。
- 結論:第一次跳轉前後兩邊完全一致;差距只在不跳轉的 `bne` 處理上,與 TOP2_4 的計算無關。
- 比較時,WebRISC-V 的 cycles 對這類迴圈可能多估 1 週期,報告時需說明。

## 差距來源(已確認)

WebRISC-V 的 hazard 單元(`www/src/engine.php` 第 453 行起,"hazard: R,I->SB")會在 `bne` 讀取的暫存器剛被前一條 ALU 指令寫入時 stall 1 週期,不論跳不跳轉。分支判斷在 EX 階段,只有跳轉才會 flush(第 701 行 `IF_scarta`)。因此:

- WebRISC-V:跳轉代價 = stall 1 + flush 1 = 2;不跳轉 = stall 1。
- Ripes:跳轉代價 = 2;不跳轉 = 0。

測試程式(`bne_nt_hazard.elf` / `bne_nt_nohazard.elf`,WebRISC-V 組語在 `*_webriscv.txt`):

| 程式 | 動態指令 | WebRISC-V | Ripes | 結果 |
|---|---:|---:|---:|---|
| bne_nt_hazard(RAW 冒險,不跳轉) | 4 | 9 | 8 | 差 1(WebRISC-V 的 stall) |
| bne_nt_nohazard(無冒險,不跳轉) | 5 | 9 | 9 | 一致 |

整體校準的數字也一致:Ripes = 33 + 4 + 9×2 = 55;WebRISC-V = 33 + 4 + 9×2 + 1 = 56。

## 後續

- 比較 TOP2_4 時,WebRISC-V 的 cycles 對這類迴圈會多估 1 週期(最後一次不跳轉的 `bne`)。
- 若要 WebRISC-V 與 Ripes 完全對齊,需要修改 WebRISC-V 的 hazard 單元,讓不跳轉的 `bne` 不 stall;目前沒有修改。
