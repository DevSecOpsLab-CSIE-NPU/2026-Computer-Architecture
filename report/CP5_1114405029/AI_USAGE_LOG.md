# AI 使用紀錄

學號 1114405029，CP5 MIN。以下資料可併入正式報告開頭的揭露表。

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
