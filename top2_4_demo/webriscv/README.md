# WebRISC-V 原始碼(乾淨版本,僅 `www/src/`)

本目錄只保存上游 WebRISC-V 的 PHP 原始碼(`www/src/`),**不含 TOP2_4 或任何自訂指令的實作**。來源:[Mariotti94/WebRISC-V](https://github.com/Mariotti94/WebRISC-V) 的 commit `ea0d51f`。

## 使用方式

1. 取得完整的上游原始碼(包含 `www/css`、`www/js`、`www/libs` 等):
   ```bash
   git clone https://github.com/Mariotti94/WebRISC-V.git
   cd WebRISC-V
   git checkout ea0d51f
   ```
2. 把本目錄的 `www/src/` 覆蓋到上游的 `www/src/`(內容相同,此步驟用於確認版本一致)。
3. 依 `ASSIGNMENT.md` 的說明,修改 `www/src/functions.php` 實作你的指令。
4. 在 `WebRISC-V/` 根目錄建立含 `COPY www/ /var/www/html/` 的 `Dockerfile`,建置並匯出 `webrisc-v-app.tar`。

映像檔(`webrisc-v-app.tar`)**不納入 repo**,學生需依上述步驟自行建置。
