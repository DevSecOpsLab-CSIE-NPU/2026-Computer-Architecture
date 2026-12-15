# Docker Image

原始 Docker 映像檔因 GitHub 單檔容量限制，分割為多個檔案。

## 還原映像檔

在本資料夾執行：

    cat webrisc-v-app.tar.part-* > webrisc-v-app.tar

## SHA-256 完整性驗證

    shasum -a 256 webrisc-v-app.tar

Expected SHA-256:

    91fc2f84c9081adb54f35a9121f84571eb41a9a68d0f6459f354aaf7938bae43

## 載入 Docker 映像檔

    docker load -i webrisc-v-app.tar

## 啟動 WebRISC-V

    docker run -d --name webriscv_cp5 -p 8080:80 webrisc-v-app:latest

開啟 http://localhost:8080/
