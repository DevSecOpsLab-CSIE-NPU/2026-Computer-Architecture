# webrisc-v-app 映像檔(分割檔)

原始檔 `webrisc-v-app.tar` 為 172,642,816 bytes(約 172 MB),超過 GitHub 單檔 100 MB 限制,因此以 `split -b 90m` 分割為兩份:

- `webrisc-v-app.tar.part00`(94,371,840 bytes)
- `webrisc-v-app.tar.part01`(78,270,976 bytes)

## 還原

```bash
cat webrisc-v-app.tar.part00 webrisc-v-app.tar.part01 > webrisc-v-app.tar
docker load -i webrisc-v-app.tar
```

## 校驗

還原後的 `webrisc-v-app.tar` SHA-256 應為:

```
8bcf707b7f06cc190c62b15435c00e08c5866341030819cb0bad374dfacdcba2
```

```bash
shasum -a 256 webrisc-v-app.tar
```
