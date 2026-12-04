# CP5｜客製 MIN 的流水線量測

學號 1114405029　｜　計算機組織 CP5

## AI 使用揭露

| 日期 | 工具 | 用途 | 提問摘要 | 採用內容與驗證方法 |
|---|---|---|---|---|
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Phase 0 來源準備、環境稽核及需求整理 | 取得課程與固定版本的 WebRISC-V，核對 MIN 與個人輸入步驟，撰寫四份 Phase 0 文件 | 採用官方作業摘要、Git clone 失敗紀錄、工具版本、MIN 編碼來源及下一階段計畫。逐段對照官方 ASSIGNMENT.md 與 HOMEWORK.md 預覽；用 PowerShell 執行 Git、Python、xPack GCC/binutils 版本與 Ripes CLI help，查 WSL、Docker 服務和命名管道，以 Edge headless 對本地測試頁檢查截圖；用 Git log/show 與既有 Ripes patch 核對小組編碼及 signed MIN。克隆、來源比對、生成器原始碼和教師正式 funct 核准尚未取得。本次無模擬測量、作業截圖或既有原始碼改動。 |
| 2026-12-03（Asia/Taipei，登記日） | ChatGPT | 規劃 Phase 0.1／1 | 以 PR #44 核對 MIN、重讀 CP5、驗證個人資料、Ripes 計數及截圖 | 採用本輪任務中提供的檢核清單，包括先核對來源、分離生成檔、驗證 64 筆、保留指定九筆畫面。逐項對照本機 ASSIGNMENT.md、PR 物件與實測產物。規劃對話的獨立時間和逐字提問未提供。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 執行 Phase 0.1／1 與整理證據 | 核對 Git 來源及 MIN，執行生成器、編譯和量測，輸出繁中紀錄及真實截圖 | 查 Git ref/tree 與實際目錄 diff，重跑 PR #44 的兩個檢查器。比對生成器 SHA-256，使用獨立 Python 模型和 Ripes 讀回做 64 筆比對。動態指令數由反組譯與各分支實際條件計算，與正確格式的 CLI 和 GUI 一致。GUI 反向單步核對停止條件並保存真實截圖。初次把 ELF 以 raw binary 載入的數值僅保留作診斷，正式取 GUI ELF 與 objcopy 後的 flat binary。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Phase 1.1 編碼核對、baseline 控制實驗與 Web 規劃 | 沿用使用者確認的 CP3 編碼，稽核官方敘述與實測差異，規劃可比的 MIN 與 Docker | 用 Git 物件、CSV 行號和 GNU as/objdump 核對兩個 MIN 指令字及 THRESHOLD 衝突；實際以 Ripes RV32_5S/RV32_SS 跑六組基準並逐組讀回 64 筆，重現官方 Ripes 校準。重測前記錄 CLI entry 與讀回尾段的失敗並修正；核對原 Phase 1 48 個檔案雜湊。採用 signed unpack 與翻轉符號位的雙黃金模型；唯讀查 Windows 旗標、空間與 port 80，依官方 Docker/WSL 手冊整理後續命令。Web 尚未量測或修改。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Phase 2 前置稽核與乾淨映像準備 | 安裝 WSL2/Docker、驗證官方 WebRISC-V 並校準，保留前期資料 | 查 WSL 三種狀態、管理員權杖、Docker 安裝路徑及 Linux pipe，實際綁定 TCP 80，驗證 Phase 1 48 個雜湊和固定版 www 的 Git 差異。依官方 Dockerfile 修正續行與加入 COPY。官方下載端點的代理探測失敗；安裝與 Web 實測保留為待完成。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 接續 Phase 2 重開機檢查 | 重查 WSL 並使用官方來源取得 Docker，保留校準來源與前期結果 | 執行 WSL 版本與服務查詢、虛擬化旗標、官方 HTTPS 下載探測和 WinGet 版本探測。電腦操作定位 Microsoft Store 官方 Docker, Inc. 安裝頁；重新核對 WebRISC-V 的 www 與固定提交無差異。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Microsoft Store 安裝及後端診斷 | 依當下確認安裝 Docker Desktop 並啟動 | 操作官方 Store 頁，追蹤下載安裝，透過安裝日誌和二進位產品版本確認成功。用 Docker CLI、啟動對話框與後端日誌核對 Linux Engine 尚未就緒。自動切換 WSL 2 遇視窗命中與座標錯誤；尚未實測容器或校準。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 驗證重開機後 Docker 引擎及整理續跑 | 完成乾淨容器和官方 Web 校準 | 在 Docker 自身日誌核對 linux/wsl daemon ready/running，以 CLI 驗證 context 並嘗試最小容器，在命名管道遭拒。登記代理錯誤、重驗 48 個檔案 SHA-256 與 www 無差異，撰寫並做 Python 語法檢查的本機乾淨映像驗證腳本。尚無 Web 校準量測或截圖。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 複查本機 runtime 回報 | 核對 runtime 日誌並執行 Web 校準 | 盤點共享工作區及查驗 localhost HTTP，沒有找到 runtime 資料夾，HTTP 回 WinError 10061。隔離終端 Docker pipe 存取仍被拒。核對 www 與 Git HEAD 無差異，重新驗證 Phase 1 檔案 48/48 PASS。已向使用者索取本機實際輸出，尚未執行 Web 模擬或拍攝。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | 完成 Phase 2 的 runtime 驗收及 Web 校準 | 讀本機成功日誌並實際執行官方程式、量測及保全截圖 | 核對 Docker client/server、pull/build、PHP/GMP、36 筆 lint、save/load image ID、tar tag、2 筆映像 PHP 雜湊及 localhost HTTP 200。用 Edge 載入官方組語並截取設定、程式、執行和表格畫面；獨立 HTTP session 重跑，逐格計 33 個 W，最後為 56，暫存器為 10/0/15。重驗早期檔案 48/48，保留固定來源。 |
| 2026-12-03（Asia/Taipei） | OpenAI Codex | Phase 3 部分：暫定 MIN 實作、獨立基準與測試準備 | 讀 PR #44，保留小組編碼與公開衝突，實作六函式並驗證 | 對照實際 Git 物件、分配表與既有 engine 資料路徑；GNU as 與 Python 反解五個機器碼，用乾淨 WebRISC-V 實際核對九個 RV32I 暫存器值、32 個個人輸出與 64 個邊界輸出。新增 PHP/HTTP 與 Docker 單一驗證腳本。受限 Docker pipe 拒絕存取，修改映像及 MIN 整合仍待本機證據。核對原有 48 與 3 項主要雜湊。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | Phase 3 實測證據覆核與 Phase 4 準備 | 從前晚成功測試接續，重啟容器並量測同 workload | 直接讀取 235 個 PHP、36 個 lint、20 個暫存器檢查與兩版各 96 個輸出結果。核對 image ID、原始碼雜湊、既有差異與 Phase 1、2 檔案雜湊；實際嘗試使用 Docker 原地啟動，命名管道拒絕，localhost 拒絕連線。撰寫並語法核對量測腳本。此步尚無新 GUI／Phase 4 效能數據。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | Phase 3／4 續跑與 GUI 證據稽核 | 保留既有容器，自動補拍並核對交付需求 | 採用既有真實 Edge 畫面與原始 HTML。重新逐格辨識 W、以 signed 位元組模型重算 32 筆輸出並交叉驗證兩版 TSV，用精確分數重算 CPI／IPC、指令及週期減幅；查驗 Phase 1 的 48 個及 Phase 2 的 3 個 SHA-256。對照官方作業逐項登記交付差距。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | GUI 自動補件診斷 | 改用獨立瀏覽器，避免舊視窗辨識錯誤 | 內建瀏覽器主機不可用；實際啟動獨立 Edge 後，Windows Mojo 權限拒絕導致 DevTools 中斷。保留補拍腳本及既有圖片，未把啟動測試當成截圖。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 最終證據驗收與交付準備 | 查驗本機自動補拍、量測與正式交付條件 | 實際開啟七張 PNG 及完成／暫存器／最後 W 的 JPG，核對位址覆蓋、兩版程式名與週期；對照 W 原始表及獨立輸出，依官方作業編寫交付清單。整理原檔副本與 SHA-256；實際嘗試 Docker 匯出，命名管道拒絕，PowerShell 腳本留下重載與回歸驗證流程。 |
| 2026-12-04（登記日） | ChatGPT（使用者提供的檢核摘要） | Docker 驗證 | 由一般 Windows PowerShell 執行匯出與重載驗證 | 採用重載標籤、PHP／GMP、HTTP 與 MIN 回歸檢核。使用者執行腳本後，Codex 核對 load、result 與功能測試日誌。 |
| 2026-12-04（登記日） | ChatGPT（可見的排錯建議及使用者提供的摘要） | 證據驗收 | Edge 崩潰時停止反覆重試，改用其他瀏覽器操作路徑 | 採用停止重試並另尋擷取方式的建議。實際由使用者在一般 PowerShell 執行 Edge 擷取腳本，Codex 核對原圖的程式身分、W 欄與 32 筆輸出。 |
| 2026-12-04（登記日） | ChatGPT（使用者提供的檢核摘要） | 最終交付稽核 | 逐項對照官方作業，區分技術完成與課程確認 | 採用獨立核算 tar 雜湊、核對重載及列出送件檔案。Codex 對照 ASSIGNMENT.md、原始管線表、實際封裝及 SHA-256。 |
| 2026-12-04（登記日） | ChatGPT（本次提供的審閱意見） | 報告審閱 | 修正表格中斷並補登實際採用的指引 | 移除原第 24 行空白。Codex 用 Markdown renderer 驗證表格列欄及最後一筆揭露，並更新受影響的 SHA-256。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 最終交付驗收 | 核對匯出、重載及交付要求 | 從實檔重算 tar SHA-256，核對 OCI 索引及內嵌 PHP，讀取重載日誌並重算 20 個暫存器及兩版各 96 筆輸出，重計 W 與編碼，查核截圖、連結與清單。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 官方共同主體覆核 | 依使用者轉述的獨立審查指引回查官方任務及補量測 | 查 Git tree、比對 35 條機器碼、實測 Web 上限及兩次分段，共 64 筆與官方預期一致。以 Ripes CLI 及獨立讀回核對 32 筆輸出。當時將 GUI 倒退三步的畫面誤讀為主體退休界線；後續稽核確認該圖為 375／245，並以原 ELF 重新定位。審查指引見使用者提供的摘要。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 作業規格與逐週期證據覆核 | 追查 Web 週期上限、對齊 MIN 的指令與週期、核對官方五項規準 | 檢查兩個執行入口及六個 PHP 檔案的 SHA-256。比對 11 個機器字、243 個 Web W、Ripes 前 66 個 WB，並做 32 次迴圈前綴診斷。以原始 HTML 重算 F-only 列、無 W 週期、CPI 與 IPC，依官方作業條文整理證據、驗證範圍與待確認事項。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | TOP2_4 Web 診斷截圖驗收 | 核對一般 Windows PowerShell 執行補拍後的檔案與內容 | 檢視 11 張原始 PNG，將六張記憶體圖中 64 筆值與 TSV 和官方預期逐筆核對；對照兩段最後 W、退休數及全程上限回應，更新交付索引和雜湊。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 正式交付文件整理與一致性審查 | 掃描用語、整合報告與比較表，核對截圖完成狀態及課程限制 | 查對既有量測、診斷截圖與提交清單，重算表內 CPI／IPC，檢查 Markdown 表格、交付文件相對連結及全套 SHA-256。整理範圍限於文件。 |
| 2026-12-04（Asia/Taipei，登記日） | ChatGPT（依使用者轉述的文件與截圖審閱） | 指認 Ripes 證據不一致 | 重新審閱主體停點與既有量測 | 採用使用者提供的審閱摘要，將原圖與報告中的退休數比對。原圖的 IPC 約 0.653 對應 245／375；獨立對話全文與時間未提供。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 獨立唯讀交付稽核 | 從 Git、原始資料與實際畫面驗證提交包 | 直接查看 44 張圖，從原圖確認 375／245，從原始 HTML 重算 Web W；以個人資料重算 TOP2_4 與 MIN 結果，並核對 Docker TAR、內嵌 PHP、343 筆雜湊及報告連結。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | Ripes 主體停點更正與中斷恢復 | 封存原證據，找出第 243 條退休的週期並修訂相依文件 | 用封存清單比對中斷前後，再由原 ELF 的 Ripes GUI 逐週期核對 372／242、373／243、374／244，保存原圖和可存取性數值。獨立重播 ELF 機器字、驗證 32 筆輸出及主體順序，重算指標並檢查修訂後的連結、表格及雜湊。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 官方規格研究 | 比對固定課程提交、公開作業與編碼規則 | 核對公開頁、固定 Git 物件及 PR #44，遠端 HEAD 未取得。依後續使用者指示保留原組編碼。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | TOP2_4 主體與原版上限 | 用組別 MIN 替換 TOP2_4 計算區 | 比對三處程式修改；獨立解譯 64 筆資料與 2401 組邊界；由原版 Web 取得上限訊息及兩段實際輸出。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 隔離診斷與等價閘門 | 保留原映像，只調整上限並量測 | 核對固定來源與雜湊，重測 56／33 及 1126／915。Docker pipe 受限，提供單一續跑腳本；隔離建置及量測由使用者原生 PowerShell 執行。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 最終診斷證據整合 | 獨立驗收原生執行、截圖及交付 | 重解析六組原始 HTML、計 W 並核對記憶體，查看 16 張原圖，查 TAR 內原版上限與 PHP，重算效能及候選雜湊。未重建 Docker 或重跑完整模擬。 |
| 2026-12-04（Asia/Taipei，登記日） | ChatGPT（依本次使用者提供的審閱重點）及 OpenAI Codex | 最終報告審閱與修正 | 核對教師例外證據，將官方 TOP2_4 的全程實驗置於結論首位 | 採用審閱提出的兩項修正。Codex 以 PR #44 原始 Git 物件、公開配置與候選文件核對編碼證據，依保存的 W trace 與輸出核對表確認結論數值，並驗證表格、相對連結及 SHA-256。未提供 ChatGPT 獨立審閱的逐字紀錄。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | GitHub 交付準備與公開前驗證 | 建立獨立提交分支，核對 CP3 歷史、容量限制與敏感資訊 | 依原始清單逐檔核對並複製成果；核對本機 CP3 Git 物件與課程規範；在提交副本遮蔽診斷日誌的本機帳號、主機名與個人路徑，保留測量及建置證據。複核所有 SHA-256、表格與連結；未執行遠端提交或上傳。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | 正式 GitHub 交付與 LFS 續跑準備 | 依使用者在原生 PowerShell 核對的 fork、上游及基準，準備指定提交、保留原 TAR 並核對 PR 說明 | 在獨立副本更新 AI 紀錄及 SHA-256，核對內容、連結與檔案大小，將原版 TAR 指定為唯一 LFS 路徑。Codex 環境的 GitHub 遠端查詢仍受代理阻擋；原生續跑須從遠端下載完整內容並核對 SHA-256 後才建立 PR。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | GitHub Release 交付調整 | 公開 fork 拒收新 LFS 物件後，保留 Docker TAR，改用 Release 附件 | 採用使用者回報的 LFS 失敗紀錄，保留既有本機提交；驗證原 TAR 大小及 SHA-256，更新報告、清單、重現步驟及 PR 草稿。以原生腳本規劃上傳後匿名下載與全套雜湊核對；本次在本機準備階段，遠端結果待續跑。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | V2 交付必要性稽核 | 依官方規範與逐檔依賴找出可省略檔案 | 採用 91 件排除判定。逐頁比對 HTML 記憶體與 TSV、核對近似模板及相同起始頁；以原始 SHA-256 保留原件。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | V3 定向覆核 | 比對固定上游 www 與 C 類衍生證據 | 採用完整 www 和新增 7 件排除。逐檔驗證 186 個上游 blobs、換行與實作 diff，並從完整管線重建前十週期 TSV。 |
| 2026-12-04（Asia/Taipei） | OpenAI Codex | V4 內容與圖片驗收 | 重讀官方規範、重算數值並目視交付圖 | 採用從原始 Web 表重數 W、Ripes ELF 解譯、輸出位址驗證及圖像判讀，據此更正候選清單的固定條目數，並以校準完整圖與 373／243 證據為主。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | V5 正式候選修正 | 解決驗證指令缺陷、確認官方差異、整理核心證據並保全原件 | 採用逐檔驗證程式、精簡報告導覽與五張歷史或重疊圖的封存。複核原始雜湊、正式題目與既有數值、圖像及附檔；實跑清單驗證及拒錯案例。Docker daemon 權限限制下保留既有重載證據，未重建或重測模擬。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | 原生 Docker 驗證與交付審閱 | 修復 PowerShell 5.1 的原生程序啟動，核對獨立載入與回歸結果 | 修正驗證腳本的引數及多重執行檔路徑處理。由學生在一般 PowerShell 執行，Codex 核對 19 條命令的退出碼與輸出、映像及程式雜湊、上限、暫存器、獨立有號模型的四組記憶體輸出及容器清理，將摘要納入報告。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | V5 發布準備 | 以已驗收成果更新既有 PR，保留原始資料及 Docker Release | 採用獨立副本、PR 導覽與驗證流程；以本機雜湊、連結及檔案清單覆核，遠端結果另以獨立 checkout 與匿名下載驗證。 |
| 2026-12-05（Asia/Taipei） | OpenAI Codex | 交付隱私覆核 | 核對公開交付的圖片、原始紀錄與封存檔 | 在獨立候選將診斷日誌第 19、20 行的本機路徑改為工作區相對表示。以逐行差異及 SHA-256 比對證明量測、截圖、程式、Docker TAR 及既有揭露保留，並實跑交付驗證器。 |

ChatGPT 補登依可見的排錯建議與使用者提供的檢核、審閱摘要整理。日期為登記日，部分獨立對話的逐字內容與時間未留存。

## 證據導覽

- [Ripes 設定](evidence/ripes/ripes-config.png) · [Ripes 量測](evidence/ripes/ripes-metrics-full.png) · [64 筆輸出](evidence/ripes/out_buf_verification.tsv)
- [Web 基準首十週期](evidence/diagnostic/full-baseline/pipeline-first-ten.png) · [基準最終 W](evidence/diagnostic/full-baseline/pipeline-final-W.png) · [基準輸出](evidence/diagnostic/full-baseline/outputs.tsv)
- [Web MIN 首十週期](evidence/diagnostic/full-custom/pipeline-first-ten.png) · [MIN 最終 W](evidence/diagnostic/full-custom/pipeline-final-W.png) · [MIN 輸出](evidence/diagnostic/full-custom/outputs.tsv)
- [驗證交付](SUBMISSION_CHECKLIST.md) · [Docker 診斷重現](evidence/diagnostic/REPRODUCE.md)

## 1. 來源與指令

課程來源 `DevSecOpsLab-CSIE-NPU/2026-Computer-Architecture`，本機查核提交 `46c099c29b5bc51fe7b33edc4db2b33c392ac9b1`。作業依 `top2_4_demo/ripes/ASSIGNMENT.md`。Web-RISC-V 上游 `Mariotti94/WebRISC-V` 固定於 `ea0d51f9142775d56925bd46160734771f7aadc9`，實驗分支 `cp5/min-1114405029`。組別歷史來源為課程 PR #44，`ce2b8be3736edc3e200ea60584d964ec892e1b84`，規格見該提交 `instructions/MIN/README.md`；編碼見 `report/CP3.md`。

MIN 是 R-type，有號 32 位元二補數比較，`rd = min(rs1, rs2)`。相等時寫回共同值。兩個來源在寫回前讀取，允許 rd 與來源重疊。x0 讀出 0，寫入無效。組別編碼 opcode=0x0B、funct3=000、funct7=0000000，`min a0,a0,a1` 為 `0x00B5050B`，延續原 CP3 的實作。

`ctrlUnit` 產生 EX 運算及 WB 訊號，`ctrlAlu` 對應 MIN 控制碼，`ALU` 用 GMP 正規化有號 32 位元並比較，`instrType` 指定 R 型欄位，`instrName` 顯示 min，`decInstr` 編碼三個暫存器。IF 取指，ID 解碼並讀 rs1／rs2，EX 選出較小值，MEM 階段無資料存取，WB 寫回 rd。保留原模擬器、forwarding、分支處理與計數行為。 [functions.php](www/src/functions.php) · [Git diff](source/implementation.diff)

## 2. 官方 TOP2_4 Ripes 個人基準

官方生成器以完整學號執行 `python gen_input.py 1114405029`，產生 [原始輸入](inputs/in_buf_1114405029.h) 與 [官方預期](inputs/expected_1114405029.txt)。複本替換個人輸入後以 GCC 15.2.0、`-O2 -march=rv32i -mabi=ilp32 -nostdlib -Wl,-Ttext=0x0,--no-relax` 編譯。Ripes 2.2.6 選 RV32_5S、M/C 關閉、forwarding 開啟。此模型循 PC+4 取指，taken 分支在 EX 轉向並清除較年輕的指令。程式在 GUI 顯示正常退出時記錄（含退出序列） **2696 cycles、1996 retired、CPI 1.350701、IPC 0.740356**。編譯產物含資料相依 bge，故正式記錄使用本批實際計數。64 筆全部符合官方預期，位址 0x000011B0–0x000012AC。 [個人 C 原始碼](source/baseline.c) · [實測 ELF](source/baseline-norelax.elf) · [64 筆比對](evidence/ripes/out_buf_verification.tsv)

![Ripes 五級處理器設定](evidence/ripes/ripes-config.png)

RV32_5S 的分支政策固定於模型。順序取指使用 PC+4，EX 判定 taken 時改取分支目標並清除 IF/ID 與 ID/EX 的較年輕指令。已查閱本機選擇處理器對話框，沒有獨立的 branch policy 設定欄，故以同一模型的分支路徑佐證設定。 [模型原始碼與介面說明](evidence/cross-sim/RIPES_BOUNDARY_CORRECTION.md)

![Ripes 四項量測](evidence/ripes/ripes-metrics-full.png)

[前八筆位址與值](evidence/ripes/ripes-out-0-7.png) · [第 63 筆位址與值](evidence/ripes/ripes-out-63.png)

## 3. Web TOP2_4 全程量測（4096 週期隔離診斷）

### 3.1 共同主體與計數

本節使用官方學號 1114405029 的 64 個 packed words 與原始 expected。Web 基準為從實測 Ripes ELF 衍生的移植版。35 條迴圈指令逐位元相符，教師指定的 Web 來源仍未取得。Web 自訂版在同一迴圈以三條 signed INT32 MIN 取代三組比較／條件搬移。沿用原本 signed INT8 lane 的符號延伸、MAX、輸出打包、資料配置及指標步進。Web 設為 RV32IM、Activated forwarding、Flush Instruction，兩版皆無 ecall。[基準組語](evidence/diagnostic/full-baseline/program.s) · [MIN 組語](evidence/diagnostic/full-custom/program.s) · [程式差異](evidence/diagnostic/top2-min.diff)

隔離容器將 maxCycle 從 2000 改為 4096。應用檔案雜湊只差 src/init.php，functions.php 與原 TAR 位元相同。原、診斷版的校準均為 56 cycles／33 W；同一 TOP2_4 MIN 前段均為 1126 cycles／915 W。兩組比對均包含完整階段事件與 W 界線、32 個暫存器、1024 個可寫記憶體字與執行設定。這是上限以下兩組測試的等價證據。正式 TAR 仍是 2000 週期版本，教師未書面核准 4096 作正式量測。[執行環境及映像 ID](evidence/diagnostic/runtime.json) · [精確差異](evidence/diagnostic/maxCycle.diff) · [等價記錄](evidence/diagnostic/equivalence-pass.json) · [重現步驟](evidence/diagnostic/REPRODUCE.md)

| 64 筆完整執行 | Cycles | 完成指令 | CPI | IPC | Cycles − 完成指令 | 輸出 |
|---|---:|---:|---:|---:|---:|---:|
| Ripes RV32_5S，含退出 | 2696 | 1996 | 1.350701 | 0.740356 | 700 | 64/64 |
| Web 衍生基準，4096 診斷 | 2433 | 1991 | 1.221998995 | 0.818331278 | 442 | 64/64 |
| Web 自訂 MIN，4096 診斷 | 2246 | 1838 | 1.221980413 | 0.818343722 | 408 | 64/64 |

CPI = cycles ÷ 完成指令數，IPC = 完成指令數 ÷ cycles。Web 自訂版少 **187** cycles（**7.685984%**），完成指令少 **153**（**7.684581%**），加速比為 **2433 ÷ 2246 = 1.083259×**。CPI 減少 0.000018582，IPC 增加 0.000012444。獨立解譯的 1991／1838 與從原始 HTML 重數的 W 一致。兩版 0x0500–0x05FC 均逐筆核對官方 expected，另以 signed lane 排序重算 64 筆。 [基準 64 筆](evidence/diagnostic/full-baseline/outputs.tsv) · [MIN 64 筆](evidence/diagnostic/full-custom/outputs.tsv) · [獨立重算](INDEPENDENT_DIAGNOSTIC_CHECK.json)

### 3.2 逐週期證據與差異

前十週期的完整階段事件一致。第一輪迴圈的 bne 在基準第 45 週期、MIN 版第 41 週期到達 W。全程 bge 從 512 減為 320，新增 192 個 MIN，addi 從 583 減為 430；兩版仍各完成 64 個 lw、sw、迴圈 bne。187 個週期的減幅可寫成 **153 個完成指令 + 34 個無 W 週期**。兩版完成指令數與總週期幾乎等比例下降，因此 CPI 幾乎相同。只出現 F 的列由 252 減至 149，這些列可能與其他指令的 W 重疊，不能把列數差當作節省的週期，也不能把所有無 W 週期都當作 hazard stall。

Web 基準與 Ripes 的迴圈同為 1988 條動態指令。Web 有三條初始化、在最後 bne 的 W 停止；Ripes 有五條初始化與三條退出指令，使用 GUI 的正常退出界線。原始總數差 263 cycles／5 條指令，包含不同起訖界線及模擬器時序。現有證據無法據此推算 Ripes 主體週期或分配全部差值。校準為 Ripes 55／33、Web 56／33，不能套用固定一週期補償。

![Web TOP2_4 衍生基準前十週期](evidence/diagnostic/full-baseline/pipeline-first-ten.png)

![Web TOP2_4 MIN 前十週期](evidence/diagnostic/full-custom/pipeline-first-ten.png)

| 版本 | 完成與設定 | 原圖記憶體位址範圍 |
|---|---|---|
| 衍生基準 | [完成／暫存器](evidence/diagnostic/full-baseline/completion-registers.png) · [設定](evidence/diagnostic/full-baseline/settings.png) · [最終 W=2433](evidence/diagnostic/full-baseline/pipeline-final-W.png) | [0500–053C](evidence/diagnostic/full-baseline/output-0500-053c.png) · [0540–057C](evidence/diagnostic/full-baseline/output-0540-057c.png) · [0580–05BC](evidence/diagnostic/full-baseline/output-0580-05bc.png) · [05C0–05FC](evidence/diagnostic/full-baseline/output-05c0-05fc.png) |
| 自訂 MIN | [完成／暫存器](evidence/diagnostic/full-custom/completion-registers.png) · [設定](evidence/diagnostic/full-custom/settings.png) · [最終 W=2246](evidence/diagnostic/full-custom/pipeline-final-W.png) | [0500–053C](evidence/diagnostic/full-custom/output-0500-053c.png) · [0540–057C](evidence/diagnostic/full-custom/output-0540-057c.png) · [0580–05BC](evidence/diagnostic/full-custom/output-0580-05bc.png) · [05C0–05FC](evidence/diagnostic/full-custom/output-05c0-05fc.png) |

最後 W 與兩個完成頁一致，八張記憶體圖共覆蓋兩版各 64 個地址，畫面採十進位 1280–1532。設定頁與保存的 HTML 一致。 [基準完整流水線 TSV](evidence/diagnostic/full-baseline/complete-pipeline.tsv) · [MIN 完整流水線 TSV](evidence/diagnostic/full-custom/complete-pipeline.tsv)


## 4. 補充實驗：32 對 signed INT32 MIN

兩版使用相同 32 對資料、同一輸出位置與迴圈。RV32I 基準用 blt 及條件搬移，自訂版用 min。兩版同為 RV32IM 模式、Activated forwarding、Flush Instruction，無 ecall，自然執行至流水線排空。從完整管線表逐格計有 W 的列，排除被沖刷的指令，最後 W 與完成週期一致。

| 版本 | Cycles | Retired | CPI | IPC | 最後 W | 輸出 |
|---|---:|---:|---:|---:|---:|---:|
| RV32I 基準 | 358 | 243 | 1.473251 | 0.678771 | 358 | 32/32 |
| 自訂 MIN | 294 | 227 | 1.295154 | 0.772109 | 294 | 32/32 |

CPI = cycles ÷ retired，IPC = retired ÷ cycles。週期少 64（64 ÷ 358 = 17.8771%），動態指令少 16（16 ÷ 243 = 6.5844%），週期加速比 358 ÷ 294 = 1.217687。基準在 32 輪中有 16 次搬移實際完成，自訂版每輪完成一條 MIN。兩版最後一條指令皆為迴圈 bne，完成後 x0=0、t0=t2=1280、t1=1408、a0=a1=195295306。

兩版前十週期皆先初始化三個暫存器，再載入兩個來源。比較位置在基準出現 blt 及可能被沖刷的搬移，在自訂版出現 min。cycles 減去完成指令數所得差額從 115 降到 67，涵蓋填充、排空與其它沒有指令完成的週期。總數差額無法單獨辨認各週期的成因。 [基準原始 HTTP 表](evidence/web/baseline-pipeline.html) · [MIN 原始 HTTP 表](evidence/web/custom-pipeline.html) · [離線閱讀說明](evidence/RAW_HTTP_EVIDENCE.md) · [精確重算](evidence/web/acceptance-recheck.log)

![基準版前十週期](evidence/web/baseline-first-ten.png)

![自訂版前十週期](evidence/web/custom-first-ten.jpg)

- 基準版 [完成、設定及暫存器](evidence/web/baseline-completed-registers.jpg) · [最後 W](evidence/web/baseline-final-w.jpg) · [資料 1](evidence/web/baseline-output-01.png) · [資料 2](evidence/web/baseline-output-02.png) · [資料 3](evidence/web/baseline-output-03.png) · [32 筆 TSV](evidence/web/baseline-outputs.tsv)
- 自訂版 [完成、設定及暫存器](evidence/web/custom-registers.jpg) · [最後 W](evidence/web/custom-final-w.jpg) · [資料 1](evidence/web/custom-output-01.png) · [資料 2](evidence/web/custom-output-02.png) · [資料 3](evidence/web/custom-output-03.png) · [32 筆 TSV](evidence/web/custom-outputs.tsv)

各組三張記憶體畫面重疊覆蓋十進位位址 1280–1404，即 0x0500–0x057C。兩版全部 32 筆位元一致，均通過獨立有號黃金模型。PHP lint 36/36，PHP 功能 235/235（ALU 194、編碼與分派 17、無效指令 15、RV32I 9），HTTP 標準暫存器 9/9、重疊及 x0 11/11，兩版另外各有 64/64 邊界輸出通過。 [PHP 功能日誌](evidence/runtime/php-functional.log) · [HTTP 回歸](evidence/runtime/functional-http.log)

## 5. 跨模擬器數值比較

| 實驗 | 模擬器與計數界線 | Cycles | Retired | CPI | IPC | 驗證 |
|---|---|---:|---:|---:|---:|---|
| 官方 TOP2_4 | Ripes RV32_5S，完整 64 筆，含退出 | 2696 | 1996 | 1.350701 | 0.740356 | 64/64 |
| 官方 TOP2_4 | Web 移植，完整 64 筆 | — | — | — | — | 觸及 2,000 週期上限，未完成 |
| TOP2_4 分段診斷 | Web，索引 0–31 | 1223 | 996 | 1.227912 | 0.814391 | 32/32 |
| TOP2_4 分段診斷 | Web，索引 32–63 | 1216 | 998 | 1.218437 | 0.820724 | 32/32 |
| 共同 MIN 主體 | Ripes RV32_5S，主體退休界線 | 373 | 243 | 1.534979 | 0.651475 | 32/32 |
| 共同 MIN 主體 | Ripes RV32_5S，含三條退出指令 | 378 | 246 | 1.536585 | 0.650794 | 32/32 |
| 共同 MIN 主體 | Web RV32IM，最後 W，亦為下列加速基準 | 358 | 243 | 1.473251 | 0.678771 | 32/32 |
| Web MIN 加速 | Web RV32IM，自訂 MIN，最後 W | 294 | 227 | 1.295154 | 0.772109 | 32/32 |
| 共同校準 | Ripes，主體 | 55 | 33 | 1.666667 | 0.600000 | 末值符合校準紀錄 |
| 共同校準 | Web，最後 W | 56 | 33 | 1.696970 | 0.589286 | 末值符合校準紀錄 |

### 5.1 TOP2_4 移植與執行上限

Ripes 實測 TOP2_4 ELF 與 Web 移植版的 35 條迴圈指令逐位元相同。兩個 Web 執行入口均檢查 2,000 週期上限，完整 64 筆未能完成。兩個分段各自初始化及排空，合計 64 筆值皆與官方預期和 Ripes 一致。分段結果用於診斷，原版上限內沒有全程數值；4096 隔離版的不中斷結果見第 3 節。11 張原始截圖已驗收，涵蓋全程上限、兩段首十週期、完成畫面及全部輸出。 [移植與比較紀錄](evidence/cross-sim/CROSS_SIM_REPORT.md) · [診斷截圖與逐筆驗收](evidence/cross-sim/TOP2_WEB_GUI_ACCEPTANCE.md)

### 5.2 同一 MIN 主體與共同校準

共同 MIN 主體在兩個模擬器使用相同的 32 對 signed INT32 輸入、指令字與記憶體配置，輸出逐位元一致。Ripes 以原 ELF 重現含退出的 378／246。回到 372／242 後正向單步，直接觀察到 373／243，再一步為 374／244。主體第 243 條是 PC 0x28 的最後一次 bne，其後為退出序列。Web 的最後 W 是 358，且完成 243 條。官方 TOP2_4 使用四個 signed INT8 lane。MIN 的 1.217687× 週期加速比只使用 Web 的同組基準與自訂版。獨立校準的完成指令數同為 33，週期差為 1，其數值未納入該比值。 [Ripes 主體界線原圖](evidence/cross-sim/min-ripes-cycle-373.jpg) · [停點更正與驗證資料](evidence/cross-sim/RIPES_BOUNDARY_CORRECTION.md) · [Web 校準首十週期](evidence/calibration/web-calibration-first-ten.jpg) · [校準完整表](evidence/calibration/web-calibration-full-pipeline.jpg) · [校準原始 HTTP 管線表](evidence/calibration/web-calibration-pipeline-raw.html)

## 6. Docker 與重現

webrisc-v-app.tar 共 179,524,096 bytes，獨立計算的 SHA-256 為 11144b88b7a104ce04ea45ce052231ba19f4db87080714fb44ba76d83177aebb。TAR 標籤、OCI 索引雜湊、內嵌 functions.php 均核對一致。2026-12-05 在一般 Windows PowerShell 5.1 從獨立目錄載入原 TAR，以映像 ID 啟動獨立 loopback 容器。PHP 8.0.30 CLI、GMP、容器內 functions.php 雜湊與 lint、2000 週期設定和 HTTP 就緒均通過。RV32I 暫存器 9/9、重疊及 x0 11/11，兩版個人 32/32、邊界 64/64。THRESHOLD 助記符依本實作配置遭拒。19 條命令均以 0 結束，臨時容器核對歸屬後已停止。 [本次原生驗證摘要](evidence/docker-native-verification.json) · [Release 映像下載](https://github.com/d14405029-hub/2026-Computer-Architecture/releases/download/cp5-1114405029-docker/webrisc-v-app.tar) · [重載日誌](evidence/docker-reload-2c0ea65755b748669e96c8bf3f195ed1/load.log) · [功能測試](evidence/docker-reload-2c0ea65755b748669e96c8bf3f195ed1/functional-http.log) · [覆核日誌](evidence/final-delivery-verification.log) · [提交清單](SUBMISSION_CHECKLIST.md)

GitHub 版的 TAR 由個人 fork 的 Release 附件提供。請下載原檔名 `webrisc-v-app.tar`（179,524,096 bytes）並放入 `report/CP5_1114405029/`，與 `SHA256SUMS.txt` 同層，再依 [提交清單](SUBMISSION_CHECKLIST.md) 驗證完整交付。

## 7. 實驗結論與適用限制

在兩版 Web 診斷使用相同資料、迴圈及模擬器設定下，MIN 工作負載用較少動態指令完成相同的 64 筆輸出。減少的 187 週期中，153 對應完成指令數減少，34 是無 W 週期的淨差。兩版 CPI 近乎相同，因此主要改善是減少動態指令；32 對 signed INT32 MIN 另列為補充。

教師指定的 Web 原始基準未取得，本文採用已驗證的 ELF 迴圈移植。原本 2000 週期版的完整執行未完成，4096 週期全程量測出自隔離環境。CP3 的 funct3=000 與公開 MIN 的 010 不同，並與公開 THRESHOLD 同碼。三項差異均未有可查核的書面例外。

## 8. 提交清單

| 官方要求 | 驗收狀態 |
|---|---|
| 報告開頭附 AI 揭露與具體驗證 | 已附 |
| 個人輸入、expected、Ripes 設定與量測、輸出 | 已附，Ripes 分支政策以模型紀錄補充 |
| Web 基準與客製版前十週期、完成週期、最後 W、完整數值 | TOP2_4 完整 16 張圖已驗收，使用 4096 隔離版；32 對 MIN 為補充 |
| 可比的跨模擬器主體與差異說明 | 共用 MIN 主體及共同校準均已量測；正式工作負載與配對仍待確認 |
| TOP2_4 Web 全程與診斷 | 保留原版分段原圖；隔離版全程已完成，指定基準與正式流程待確認 |
| 固定上游、個人分支、六處實作、Git diff、PHP lint 與 ALU／組譯檢查 | 已附來源與證據 |
| Dockerfile、functions.php、修改版 webrisc-v-app.tar | Dockerfile 與 functions.php 位於 Git；原 TAR 透過 Release 附件交付，放回本目錄即可驗證。獨立容器重載驗證通過。 |
| 編碼配置與課程確認 | 組別編碼與碰撞已披露；書面例外與配對待確認 |

[逐檔提交清單](SUBMISSION_CHECKLIST.md) · [官方作業原文](evidence/ASSIGNMENT.md) · [檔案雜湊](SHA256SUMS.txt)
