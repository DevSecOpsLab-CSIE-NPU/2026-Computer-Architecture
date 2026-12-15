# WebRISC-V image archive

修正編碼後的 Docker 映像已用 WebRISC-V `ea0d51f` 建置，並以 RV32IM / Forwarding Activated 完成 baseline 與加速版測試。完整 tar 為 172 MiB，為符合 GitHub 單檔大小限制，分成兩個檔案提交。

## 還原並載入映像

在此目錄執行：

```bash
cat webrisc-v-app.tar.part-00 webrisc-v-app.tar.part-01 > webrisc-v-app.tar
sha256sum webrisc-v-app.tar
# 預期：e02f161eba9f55ab5bb7ac2752771e94ad4493ff372328c8e33074138bc6ab8a
docker load -i webrisc-v-app.tar
docker run --rm -d --name webriscv_app -p 8081:80 webrisc-v-app:cp5-1114405020
```

開啟 `http://localhost:8081`，選擇 RV32IM 與 Forwarding Activated。完成後移除容器：

```bash
docker rm -f webriscv_app
```

## 從原始碼重建

```bash
git clone https://github.com/Mariotti94/WebRISC-V.git
cd WebRISC-V
git checkout ea0d51f
git switch -c cp5-bitrev-1114405020
git apply /path/to/functions.php.diff
```

接著將 `www/src/init.php` 的 `$_SESSION['maxCycle']` 從 `2000` 改為 `50000`，以 [`Dockerfile`](../04_Dockerfile/Dockerfile) 取代專案根目錄的 Dockerfile，再執行：

```bash
docker build -t webrisc-v-app:cp5-1114405020 .
```

其他修正說明見 [`修改說明.md`](../03_patch/修改說明.md)，完整 patch 見 [`functions.php.diff`](../03_patch/functions.php.diff)。
