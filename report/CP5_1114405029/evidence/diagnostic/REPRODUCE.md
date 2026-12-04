# TOP2_4 全程診斷重現

正式交付的 webrisc-v-app.tar 保留 2000 上限。本附錄的 4096 為獨立診斷，無教師書面核准。測試映像、容器、埠和 functions.php SHA-256 見 [runtime.json](runtime.json)。原版與診斷版應用目錄雜湊的唯一差異是 src/init.php。本次建置的精確差異見 [maxCycle.diff](maxCycle.diff)。

1. 在一般 Windows PowerShell 使用 Docker Desktop Linux backend。先將 [Release 原始 TAR](https://github.com/d14405029-hub/2026-Computer-Architecture/releases/download/cp5-1114405029-docker/webrisc-v-app.tar) 放入提交目錄，依 [提交清單](../../SUBMISSION_CHECKLIST.md) 確認雜湊，再於提交目錄執行 docker load -i webrisc-v-app.tar。docker image inspect 的原版 ID 須為 sha256:2a498bfbd721dfd971b406dc33abdc4513fa69c3d40fc07d9bf51142a4ac667b。
2. 若已有原版容器，使用其本機 URL，並以 docker inspect 核對其 image ID。需要另開時，使用獨立名稱與可用 loopback 埠，例如 docker run -d --name cp5-2000-repro -p 127.0.0.1:18081:80 webrisc-v-app:latest。
3. 將 build 資料夾複製到工作區以外的獨立重現目錄。其 Dockerfile 使用原標籤為基底，只覆蓋 init.php。執行 docker build --pull=false -t cp5-webriscv-diagnostic:repro <build目錄>，再執行 docker run -d --name cp5-4096-repro -p 127.0.0.1:18082:80 cp5-webriscv-diagnostic:repro。若範例埠被佔用，改用其它可用 loopback 埠。不要覆蓋原容器名稱、映像標籤或 TAR。
4. 用 docker exec 分別對兩個容器的 /var/www/html 中所有檔案計算 SHA-256，核對唯一差異是 init.php。與 [原版清單](original-tree.sha256)、[診斷清單](diagnostic-tree.sha256) 對照。新版 init.php 應僅有 maxCycle 的一處數字差異。functions.php 須為 e3ab7e25847dde55412161077ffdfe4970f0a442c700f5838eea4354d2f4c246。
5. 建立全新輸出目錄，例如 C:/Temp/cp5-repro。候選根目錄執行以下命令。環境須有 Python 3 與 beautifulsoup4。自動擷取原畫面另需 Microsoft Edge 與 websocket-client。
   
   ```powershell
   python -B .\evidence\diagnostic\measure.py http://127.0.0.1:18081/ http://127.0.0.1:18082/ C:/Temp/cp5-repro
   ```

程式先雙側執行校準與 TOP2_4 MIN 前半段。唯有完整事件、W、暫存器、可寫記憶體及設定一致才會執行全程兩版。比對全程輸出與獨立參考值，交叉核對 1991／1838 條 W。重新建置的診斷 image ID 可能不同，請保留新建置日誌。截圖若出現錯誤，請先讀 screenshot-error.txt。各組 pipeline.html.gz 是原始 HTTP 的無損壓縮。離線時以 TSV 與原始 PNG 為主要閱讀資料。

[全程結果](full-summary.json) · [原版等價紀錄](equivalence-pass.json) · [基準組語](full-baseline/program.s) · [MIN 組語](full-custom/program.s) · [迴圈修改](top2-min.diff)
