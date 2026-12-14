# CP5｜客製 MIN 的流水線量測

學號 1114405029　｜　計算機組織 CP5

## AI 使用揭露

| 日期 | 工具 | 用途 | 提問摘要 | 採用內容與驗證方法 |
|---|---|---|---|---|
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 來源與環境 | 核對官方規範、固定來源與 MIN | 採用來源摘要及工具版本，以官方文件、工具查詢與 Git／Ripes patch 核對。來源比對、生成器及教師編碼核准當時未取得，未量測。 |
| 2026-12-03（Asia/Taipei，登記日） | ChatGPT | 基準規劃 | 依 PR #44 與 CP5 規範規劃個人資料及 Ripes 證據 | 採用來源、64 筆輸出及截圖檢核清單，對照作業、PR 物件及產物。對話時間與逐字內容未提供。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Ripes 基準與證據 | 核對 Git 與 MIN，生成、編譯及量測個人基準 | 以 Git ref/tree、diff、PR #44 檢查器及生成器摘要核對來源；以 Python 和 Ripes 逐筆比對 64 筆，反組譯計數與 CLI/GUI 交叉驗證，GUI 單步確認停點。初次 raw ELF 載入僅供診斷，正式採 GUI ELF 與 objcopy 後的 flat binary。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 編碼核對與控制實驗 | 沿用學生確認的 CP3 編碼，規劃可比的 MIN 與 Docker | 以 Git、CSV 與 GNU as/objdump 核對兩個指令字及 THRESHOLD 衝突。Ripes 兩模型六組各讀回 64 筆，修正 CLI 入口與讀回問題；採 signed unpack 與符號位雙模型，完成校準及環境核對，Web 尚未量測。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 映像準備 | 核對固定上游並準備 Docker 校準 | 採 Dockerfile COPY 修正，核對固定 www。當次未量測。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 環境複核 | 確認 Docker 來源與環境 | 採官方來源，Git 比對固定 www 無差異。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Docker 環境 | 確認 Docker 可用性 | 以日誌／版本確認安裝；CLI 顯示引擎未就緒，未校準。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 校準準備 | 確認容器可執行並準備校準 | 查引擎與固定 www，語法檢查驗證腳本；未取得量測。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 校準可行性 | 核對本機執行資料 | 核對工作區、HTTP 與 Git HEAD，缺執行證據，向學生索取。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Web 校準 | 從本機執行紀錄驗證環境並量測官方校準 | 核對 Docker 建置及重載、映像 ID、PHP/GMP、36 筆 lint、映像檔摘要與 HTTP。擷取設定與流水線，獨立 HTTP session 計 33 個 W，末 W=56，暫存器 10/0/15。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | MIN 實作與回歸準備 | 依 PR #44 保留歷史編碼及公開衝突，實作六函式 | 對照 Git、配置、engine 與 GNU as/Python 五個機器碼；乾淨 Web 版核對 9 個暫存器及 32／64 筆輸出。新增 PHP/HTTP 與 Docker 驗證腳本；隔離終端無法完成整合量測。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 實測覆核 | 驗證同一工作負載的既有結果 | 核對 235 筆 PHP、36 筆 lint、20 筆暫存器、兩版各 96 筆輸出及映像與來源，語法查驗量測腳本。未新增效能數據。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | GUI 證據稽核 | 沿用既有容器及核對 GUI 交付 | 採既有畫面及原始 HTML，逐格計 W，以 signed 模型對照兩版 32 筆 TSV，重算 CPI/IPC 與指令、週期減幅，對照官方交付要求。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | GUI 證據 | 檢查補拍能否取得可靠原圖 | 補拍未成；沿用既有原圖及腳本，測試畫面未作證據。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 截圖核對 | 確認本機截圖與交付條件 | 核對原圖位址、程式、週期、W 表與獨立輸出。原生重載及回歸仍須另行驗證。 |
| 2026-12-04（登記日） | ChatGPT（使用者提供的檢核摘要） | Docker 驗證 | 規劃原始映像的匯出與重載核對 | 採用標籤、PHP／GMP、HTTP 與 MIN 核對。學生執行腳本，Codex 查重載及功能日誌。 |
| 2026-12-04（登記日） | ChatGPT（可見的排錯建議及使用者提供的摘要） | 截圖驗證 | 改用可取得可靠畫面的方式 | 採用替代擷取流程，學生執行截圖腳本，Codex 核對程式身分、W 與 32 筆輸出。 |
| 2026-12-04（登記日） | ChatGPT（使用者提供的檢核摘要） | 交付核對 | 比對作業要求與實際證據 | 採用匯出／重載及附檔檢核，查官方作業、原始管線、封裝與摘要。 |
| 2026-12-04（登記日） | ChatGPT（本次提供的審閱意見） | 報告表格 | 修正揭露表並補登採用指引 | 採用表格修正，以 Markdown 渲染確認列欄及末列。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | Docker 與量測覆核 | 確認匯出、重載與評分證據 | 核對 TAR、OCI 及內嵌 PHP，查重載日誌，重算暫存器、輸出、W 與編碼。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 官方共同主體覆核 | 依使用者轉述的獨立審查指引回查官方任務及補量測 | 查 Git tree、比對 35 條機器碼、實測 Web 上限及兩次分段，共 64 筆與官方預期一致。以 Ripes CLI 及獨立讀回核對 32 筆輸出。當時將 GUI 倒退三步的畫面誤讀為主體退休界線；後續稽核確認該圖為 375／245，並以原 ELF 重新定位。審查指引見使用者提供的摘要。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 作業規格與逐週期證據覆核 | 追查 Web 週期上限、對齊 MIN 的指令與週期、核對官方五項規準 | 檢查兩個執行入口及六個 PHP 檔案的 SHA-256。比對 11 個機器字、243 個 Web W、Ripes 前 66 個 WB，並做 32 次迴圈前綴診斷。以原始 HTML 重算 F-only 列、無 W 週期、CPI 與 IPC，依官方作業條文整理證據、驗證範圍與待確認事項。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | TOP2_4 診斷截圖 | 核對學生補拍的原圖 | 以截圖逐筆核對 64 筆與官方預期，查分段最後 W、退休數與原版上限。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 報告整理 | 統整表格、證據入口及課程限制 | 沿用實測與原圖，重算 CPI／IPC，核對表格及相對連結。 |
| 2026-12-04（Asia/Taipei，登記日） | ChatGPT（依使用者轉述的文件與截圖審閱） | 指認 Ripes 證據不一致 | 重新審閱主體停點與既有量測 | 採用使用者提供的審閱摘要，將原圖與報告中的退休數比對。原圖的 IPC 約 0.653 對應 245／375；獨立對話全文與時間未提供。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 證據覆核 | 由原始資料查交付結果 | 由原圖確認 375／245，從 HTML 重算 W，以個人資料驗證 TOP2_4 與 MIN，核對原 TAR 及內嵌 PHP。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | Ripes 主體停點更正與中斷恢復 | 封存原證據，找出第 243 條退休的週期並修訂相依文件 | 用封存清單比對中斷前後，再由原 ELF 的 Ripes GUI 逐週期核對 372／242、373／243、374／244，保存原圖和可存取性數值。獨立重播 ELF 機器字、驗證 32 筆輸出及主體順序，重算指標並檢查修訂後的連結、表格及雜湊。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 官方規格研究 | 比對固定課程提交、公開作業與編碼規則 | 核對公開頁、固定 Git 物件及 PR #44，遠端 HEAD 未取得。依後續使用者指示保留原組編碼。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | TOP2_4 主體與原版上限 | 用組別 MIN 替換 TOP2_4 計算區 | 比對三處程式修改；獨立解譯 64 筆資料與 2401 組邊界；由原版 Web 取得上限訊息及兩段實際輸出。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 隔離診斷 | 保留原映像，只調整上限 | 核對固定來源，重測 56／33 與 1126／915。學生在原生環境建置與量測隔離版。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 最終診斷證據整合 | 獨立驗收原生執行、截圖及交付 | 重解析六組原始 HTML、計 W 並核對記憶體，查看 16 張原圖，查 TAR 內原版上限與 PHP，重算效能及候選雜湊。未重建 Docker 或重跑完整模擬。 |
| 2026-12-04（Asia/Taipei，登記日） | ChatGPT（依本次使用者提供的審閱重點）及 OpenAI Codex | 最終報告審閱與修正 | 核對教師例外證據，將官方 TOP2_4 的全程實驗置於結論首位 | 採用審閱提出的兩項修正。Codex 以 PR #44 原始 Git 物件、公開配置與候選文件核對編碼證據，依保存的 W trace 與輸出核對表確認結論數值，並驗證表格、相對連結及 SHA-256。未提供 ChatGPT 獨立審閱的逐字紀錄。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 交付準備 | 核對 CP3 歷史、附件與公開範圍 | 以 Git 物件及清單核對來源及副本；診斷日誌遮蔽個資，核對原量測及建置證據保留。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 附件規劃 | 依學生核對的 fork 及上游準備交付 | 採原 TAR 配置，以容量和連結核對副本；該次未核實遠端。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 映像交付 | 改用 Release 隨附原 TAR | 採 Release 及下載指引，以原 TAR 大小及摘要核對；該次未驗證遠端下載。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 附檔取捨 | 依官方交付與依賴評估附檔 | 以 HTML、TSV、模板與起始頁的逐項對照支持排除判定，保全原件。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 來源與附檔覆核 | 確認上游檔案及衍生證據 | 查 Git blobs、換行及 diff，從完整管線重建首十 TSV，保留 www。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 量測覆核 | 核對數值、位址與原圖 | 重數 Web W、解譯 Ripes ELF，查位址及原圖，採用校準圖與 373／243。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | 交付驗證 | 修正驗證與證據索引 | 採用逐檔驗證與精簡索引，以原件和既有量測核對，查驗缺檔或變更的拒錯行為；沿用 Docker 重載證據。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | Docker 重載驗證 | 核對原始映像獨立載入與回歸 | 採用修正後的驗證腳本，學生執行；Codex 核對退出碼、映像、程式、上限、暫存器與四組記憶體輸出。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | 交付副本 | 準備既有 PR 的報告與原映像配置 | 採用交付副本及導覽，以清單、獨立 checkout 與匿名下載核對。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | 交付隱私 | 核對公開紀錄及封裝 | 採用相對路徑，以逐行差異及摘要核對量測、程式、圖像及 TAR 保留。 |
| 2026-12-14（Asia/Taipei） | OpenAI Codex | 唯讀精簡稽核 | 對照官方要求、原 ZIP 及可見 PR 資料，定位重複內容與必要證據 | 採用需求對照、逐檔盤點與保全結果。以官方作業頁核對配分，計算 ZIP 與成員摘要，並由既有 TSV 核對三組各 64 筆輸出與 Web W；PR #52 與原 TAR 未取得。 |
| 2026-12-14（Asia/Taipei） | OpenAI Codex | 精簡候選與交付驗證 | 縮短歷史敘述，保留證據，分開驗證 ZIP 與外部 TAR | 採用精簡文字、候選 ZIP 及雙階段驗證。核對原 ZIP 摘要、未改內容逐位元比對、相對鏈結、AI 欄位與效能表，實跑包內驗證及錯誤案例。學生提供精簡範圍與教師公告摘要，候選待審；未重跑模擬、建置或下載 TAR。 |
| 2026-12-14（Asia/Taipei） | OpenAI Codex | 最終文字精簡 | 依官方 CP5 與教師公告縮短補充實驗、跨模擬器比較與操作史 | 採用精簡報告、同步揭露與更新索引。比對量測表和原有限制、確認未改成員位元組及相對連結，並驗證 ZIP 和包內清單；沿用既有實測。 |
| 2026-12-14（Asia/Taipei） | OpenAI Codex | 交付品質稽核 | 依 CP5 規範核對數值、圖證、依賴與封裝 | 採用重整報告及兩張補充圖的私用封存。對讀官方規範，獨立重算個人預期、核對 608 筆紀錄與 Web 原始 W，檢視 58 張圖，核對相對連結及包內驗證；沿用既有模擬和 Docker 紀錄。 |
| 2026-12-14（Asia/Taipei） | OpenAI Codex | 正式交付檔案精整 | 按 CP5 與教師公告逐檔檢查，整合報告與必需證據 | 採用逐檔取捨、私用封存、單一 AI 表及精簡重現流程；核對 467 檔、www 原容器樹摘要、保留的輸出與流水線 TSV、封裝與驗證器。沿用 Phase 4 原始圖與 HTTP 查核，未重新量測。 |
| 2026-12-14?Asia/Taipei? | OpenAI Codex | ??????????? | ??????? Chrome ????? Release TAR???????????? PR ?? | ?????????Codex ??????? SHA-256???? TAR ??????????????????????Codex ? GitHub ???????????? PowerShell ?????????? |

ChatGPT 的部分使用日期為登記日，獨立對話時間及逐字紀錄未留存。相關列保留當時可核對的採用及驗證資訊。

## 1. 目的與輸入

比較個人 TOP2_4 在五級流水線的基準及 MIN。以完整學號 1114405029 作隨機種子，每字含四個有號 INT8 lane，取前兩高值並打包。[生成器](source/gen_input.py) · [個人標頭](inputs/in_buf_1114405029.h) · [64 筆 expected](inputs/expected_1114405029.txt)

## 2. Ripes RV32I 基準

將個人資料置入 [baseline.c](source/baseline.c)。實測以 GCC 15.2.0 和 `-O2 -march=rv32i -mabi=ilp32 -nostdlib -Wl,-Ttext=0x0,--no-relax` 建置 [ELF](source/baseline-norelax.elf)。Ripes 2.2.6 選 RV32_5S，M／C 關閉，forwarding 開啟，taken 分支在 EX 轉向。正常 `ecall` 退出後記錄 2696 週期及 1996 條退休指令，含退出序列。此實測 ELF 含資料相依 bge，計數對應本批輸入。

| 原圖 | 證據 |
|---|---|
| [處理器設定](evidence/ripes/ripes-config.png) | RV32I 五級、forwarding |
| [統計同框](evidence/ripes/ripes-metrics-full.png) | cycles、retired、CPI、IPC |
| [out_buf[0–7]](evidence/ripes/ripes-out-0-7.png) · [out_buf[63]](evidence/ripes/ripes-out-63.png) | 位址及值；[全部 64 筆](evidence/ripes/out_buf_verification.tsv)符合預期 |

## 3. Web-RISC-V 基準與 MIN

上游 Mariotti94/WebRISC-V `ea0d51f9142775d56925bd46160734771f7aadc9`，個人分支 `cp5/min-1114405029`。教師指定的 Web 基準未取得，採由實測 Ripes ELF 移植、[逐字核對 35 條迴圈指令](evidence/cross-sim/top2-loop-verification.log)的[基準程式](evidence/diagnostic/full-baseline/program.s)。[自訂版](evidence/diagnostic/full-custom/program.s)只將迴圈內三組比較／搬移改為 MIN，保留符號延伸、MAX、打包及資料步進。[迴圈差異](evidence/diagnostic/top2-min.diff)設定 RV32IM、Activated forwarding、Flush Instruction；載入程式後 Execute ALL，兩版無 ecall，自然結束。

MIN 是 R-type 有號 INT32 取小，rd 可與來源重疊，x0 行為沿用。歷史 opcode=0x0B、funct3=000、funct7=0000000，`min a0,a0,a1` 為 0x00B5050B。解碼、執行、寫回、型態、名稱及組譯見 [functions.php](www/src/functions.php) 和 [Git diff](source/implementation.diff)。既有 [PHP lint](evidence/runtime/php-lint.log) 36/36 與 [CLI 功能檢核](evidence/runtime/php-functional.log) 235/235。

| 64 筆 TOP2_4 | Cycles | Retired | CPI | IPC | 正確輸出 |
|---|---:|---:|---:|---:|---:|
| Ripes，含退出 | 2696 | 1996 | 1.350701 | 0.740356 | 64/64 |
| Web 基準，4096 隔離 | 2433 | 1991 | 1.221998995 | 0.818331278 | 64/64 |
| Web MIN，4096 隔離 | 2246 | 1838 | 1.221980413 | 0.818343722 | 64/64 |

CPI=cycles／retired，IPC=retired／cycles。Web cycles 取末條 bne 的 W 並與完成訊息對照。兩版各 64 個輸出逐地址與個人 expected 相符。

## 4. Web 原始圖與逐週期紀錄

| 版本 | 設定、首十、完成與最後 W | 記憶體位址及值 |
|---|---|---|
| 基準 | [設定](evidence/diagnostic/full-baseline/settings.png) · [首十](evidence/diagnostic/full-baseline/pipeline-first-ten.png) · [完成](evidence/diagnostic/full-baseline/completion-registers.png) · [W=2433](evidence/diagnostic/full-baseline/pipeline-final-W.png) · [完整 trace](evidence/diagnostic/full-baseline/complete-pipeline.tsv) | [0500–053C](evidence/diagnostic/full-baseline/output-0500-053c.png) · [0540–057C](evidence/diagnostic/full-baseline/output-0540-057c.png) · [0580–05BC](evidence/diagnostic/full-baseline/output-0580-05bc.png) · [05C0–05FC](evidence/diagnostic/full-baseline/output-05c0-05fc.png) · [64 筆 TSV](evidence/diagnostic/full-baseline/outputs.tsv) |
| MIN | [設定](evidence/diagnostic/full-custom/settings.png) · [首十](evidence/diagnostic/full-custom/pipeline-first-ten.png) · [完成](evidence/diagnostic/full-custom/completion-registers.png) · [W=2246](evidence/diagnostic/full-custom/pipeline-final-W.png) · [完整 trace](evidence/diagnostic/full-custom/complete-pipeline.tsv) | [0500–053C](evidence/diagnostic/full-custom/output-0500-053c.png) · [0540–057C](evidence/diagnostic/full-custom/output-0540-057c.png) · [0580–05BC](evidence/diagnostic/full-custom/output-0580-05bc.png) · [05C0–05FC](evidence/diagnostic/full-custom/output-05c0-05fc.png) · [64 筆 TSV](evidence/diagnostic/full-custom/outputs.tsv) |

## 5. 差異與適用範圍

Web 首十事件一致；首輪 bne 到 W 為 45／41。MIN 版少 187 週期（7.685984%）及 153 條退休指令（7.684581%），加速 1.083259×。差額為少 153 條退休及少 34 個無 W 週期（442→408），CPI 近似，週期改善主要來自退休指令減少。bge 由 512 減至 320、addi 由 583 減至 430，新增 192 條 MIN。無 W 的細部歸因留待 CP6。

TOP2_4 基準迴圈皆執行 1988 條指令。Ripes 有五條初始化及三條退出，Web 有三條初始化並停在最後 W。原始差 263 週期／5 條退休，包含界線及模擬器時序差異。

32 對共同 MIN 基準的首輪 blt 在 Ripes 第 11、Web 第 12 週期到 W，首輪 bne 均為 17。[逐指令對齊](evidence/rubric/min-alignment.tsv)直接涵蓋 66 次 Ripes W。Ripes 在 [373／243](evidence/cross-sim/min-ripes-cycle-373.jpg) 達主體界線，正常退出為 [378／246](evidence/cross-sim/min-ripes.json)；Web 基準 [358／243](evidence/web/baseline-retired.tsv)、自訂 [294／227](evidence/web/custom-retired.tsv)，兩版[基準輸出](evidence/web/baseline-outputs.tsv)與[客製輸出](evidence/web/custom-outputs.tsv)各 32/32。Ripes 的[共同輸出](evidence/cross-sim/min-ripes-outputs.tsv)亦符合預期。此分支差只適用該觀測點，不改變同一 Web 設定下的比較。

[原 Web 映像](evidence/cross-sim/top2-web-64-cap.png)的 2000 週期上限使完整 64 筆基準未完成。原版分段 0–31 [1223／996](evidence/cross-sim/top2-web-part-0-retired.tsv)、32–63 [1216／998](evidence/cross-sim/top2-web-part-32-retired.tsv)各自初始化及排空，不相加為全程。隔離版只改 maxCycle 為 4096；低於上限的[校準與前段 MIN 等價檢查](evidence/diagnostic/equivalence-pass.json)為 56／33、1126／915。教師指定基準、隔離流程及歷史 MIN 例外均無可查核的書面採認。公開 MIN funct3=010，原 000 與公開 THRESHOLD 同碼。

## 6. 交付與重現

[原始 Docker TAR Release](https://github.com/d14405029-hub/2026-Computer-Architecture/releases/download/cp5-1114405029-docker/webrisc-v-app.tar) 另附 `webrisc-v-app.tar`，179,524,096 bytes，SHA-256 為 `11144b88b7a104ce04ea45ce052231ba19f4db87080714fb44ba76d83177aebb`。先以 Python 3.11+ 執行 `python -B verify_delivery.py`；取得 TAR 後放在 `SHA256SUMS.txt` 同層，執行 `python -B verify_delivery.py --require-tar`。通過後以 `docker load -i webrisc-v-app.tar` 載入。[既有獨立重載紀錄](evidence/docker-native-verification.json)含 PHP／GMP、HTTP、原上限與 signed MIN 回歸；此候選未重新取得 TAR。

[Dockerfile](Dockerfile) 複製完整 `www/`。來源複驗可用 `docker build -t webrisc-v-app:latest .`、`docker run --rm -p 127.0.0.1:18081:80 webrisc-v-app:latest`；修改 www 後須重建。重現診斷時使用原 TAR 載入的標籤，不覆蓋它。於根目錄執行 `docker build --pull=false -t cp5-webriscv-diagnostic:repro evidence/diagnostic/build`，以獨立 loopback port 18082 啟動。`build/init.php` 與原版只有 maxCycle 值不同。裝有 BeautifulSoup 的環境可用 `python -B evidence/diagnostic/measure.py http://127.0.0.1:18081/ http://127.0.0.1:18082/ <獨立輸出目錄>` 重現校準等價閘門與全程數值，正式截圖可沿用前節原件。
