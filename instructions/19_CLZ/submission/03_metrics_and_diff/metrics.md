# CP5 數值表與計數方式

## 第 1 段：Ripes RV32I baseline

| 測資筆數 | cycles | `instrs.retired` | cycles − retired | CPI | IPC |
|---:|---:|---:|---:|---:|---:|
| 64 | 2229 | 1345 | 884 | 1.657 | 0.603 |

Ripes 的 M、C extensions 關閉，使用 5-stage processor。程式以三條指令的 exit
序列（`addi a7, ...`、`addi a0, ...`、`ecall`）結束，三條都計入 retired。

## 第 2 段：WebRISC-V baseline 與 custom CLZ

| 版本 | 測資筆數 | cycles | `instrs.retired` | cycles − retired | CPI | IPC |
|---|---:|---:|---:|---:|---:|---:|
| RV32I baseline | 32 | 1135 | 667 | 468 | 1.702 | 0.588 |
| custom CLZ | 32 | 328 | 229 | 99 | 1.432 | 0.698 |

兩個版本使用相同個人資料的前 32 筆、RV32IM 模型（程式只用 RV32I 指令）、
啟用 forwarding，並以 Flush Instruction 處理分支。程式不含 `ecall`，執行至最後
指令自然結束。`instrs.retired` 是完整 pipeline table 中到達 W stage 的動態指令數。

## 公式與比較

- `CPI = cycles / instrs.retired`
- `IPC = instrs.retired / cycles`
- `cycles − retired` 計算沒有指令在該 cycle 退休的 cycle 數，包含 4-cycle pipeline
  fill 以及 hazard / branch flush 引起的等待；不是所有 stage 空格的總數。
- 相同測資的 WebRISC-V 比較：custom 少 438 條退休指令及 369 個非退休 cycle，
  共減少 807 cycles（71.1%）；retired 指令減少 65.7%。扣除兩次共同的 4-cycle
  pipeline fill 後，非退休 cycle 為 baseline 464、custom 95。
- Ripes 用 64 筆且有 exit 序列，WebRISC-V 用 32 筆且自然結束，因此不直接比較兩個
  模擬器的 cycles / retired；本次亦未配對量測作業提及的分支 1-cycle 差異。
