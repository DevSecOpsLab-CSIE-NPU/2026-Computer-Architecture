# CP5 程式

| 檔案 | 用途 |
|---|---|
| `baseline_bitrev_1114405020.s` | WebRISC-V 的 RV32I baseline，不含 `ecall` |
| `accel_bitrev_1114405020.s` | WebRISC-V 的 BITREV 加速版，使用課程指定編碼 |
| `ripes_baseline_bitrev_1114405020.s` | Ripes 量測用 baseline；結尾以 `ecall` 替代 nop，使用 `--reginit 17=93` |

WebRISC-V baseline 與加速版只在內層位元反轉工作上不同。Ripes 版保持相同迴圈主體與動態指令數，以允許的 `ecall` 結束模擬。
