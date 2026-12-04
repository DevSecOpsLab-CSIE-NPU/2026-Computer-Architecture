# TOP2_4 Web 診斷截圖驗收

一般 Windows PowerShell 補拍已生成 11 張原始 PNG（1300×900），全數解碼通過。補拍腳本原先沒有成功訊息，有既有 results.json 時也會略過量測流程。

| 範圍 | 完成週期／最後 W | 退休 | 圖中輸出覆蓋 |
|---|---:|---:|---|
| 完整 64 筆 | 2,000 週期上限 | 無完整計數 | 未完成，保留上限錯誤 |
| 0–31 | 1223／1223 | 996 | 0x0500–0x057C，32/32 |
| 32–63 | 1216／1216 | 998 | 0x0580–0x05FC，32/32 |

兩張前十週期畫面以三個初始化常數區別兩段，完成及記憶體畫面另有程式名與週期。人工由六張記憶體截圖讀取 64 筆值，按位址與兩段 TSV、官方 expected 核對全部相符。最後 W 和退休數取自保存的退休表。完整 64 筆的上限畫面與原始 HTTP 訊息一致。記憶體畫面有相鄰重疊，範圍外的零值不列入驗收。

- 全程 [上限畫面](top2-web-64-cap.png)
- 第 0–31 筆 [完成與暫存器](top2-web-part-0-completion.png) · [前十週期](top2-web-part-0-first-ten.png) · [輸出 1](top2-web-part-0-output-01.png) · [輸出 2](top2-web-part-0-output-02.png) · [輸出 3](top2-web-part-0-output-03.png)
- 第 32–63 筆 [完成與暫存器](top2-web-part-32-completion.png) · [前十週期](top2-web-part-32-first-ten.png) · [輸出 1](top2-web-part-32-output-01.png) · [輸出 2](top2-web-part-32-output-02.png) · [輸出 3](top2-web-part-32-output-03.png)
- [逐筆比對與圖檔檢查](top2-web-gui-acceptance.log)

分段是診斷證據，官方單次 64 筆全程量測與教師指定基準仍待課程確認。
