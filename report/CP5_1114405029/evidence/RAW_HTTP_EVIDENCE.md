# 原始 HTTP 證據的離線閱讀方式

evidence/web、evidence/cross-sim、evidence/calibration 與 evidence/docker-reload-* 中的 HTTP HTML 為封存的實際回應。CSS、圖片、互動連結及表單可能要在原網站路由下才能解析。保留原始回應以便核查，主要閱讀證據使用原始截圖、TSV 和報告數值表。

- [Web MIN 基準退休資料](web/baseline-retired.tsv) · [自訂 MIN 退休資料](web/custom-retired.tsv)
- [TOP2_4 Web 診斷截圖](cross-sim/TOP2_WEB_GUI_ACCEPTANCE.md)
- [校準完整管線圖](calibration/web-calibration-full-pipeline.jpg) · [校準封存 HTTP](calibration/web-calibration-pipeline-raw.html)

校準的原局部末 W 截圖保留，該圖沒有週期欄頭。確認末 W 時使用完整管線圖和原始 HTML；HTML 的最後一個 W 為 cycle 56，指令是 addi a2, a0, 5。無需另行重跑或補拍。
