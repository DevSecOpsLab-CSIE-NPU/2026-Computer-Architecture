$ErrorActionPreference = "Stop"
$webDir = "C:\Users\user\Desktop\SAD\CP5_1114405048\WebRISC-V"
$outTar = "C:\Users\user\Desktop\SAD\CP5_1114405048\webrisc-v-app.tar"

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "[!] Docker is not installed yet on this PC." -ForegroundColor Yellow
    Write-Host "Run the following in an Administrator PowerShell, then reboot and open Docker Desktop:" -ForegroundColor Cyan
    Write-Host "  wsl --install --no-distribution"
    Write-Host "  winget install -e --id Docker.DockerDesktop --accept-source-agreements --accept-package-agreements"
    Write-Host ""
    Write-Host "After Docker Desktop is running, re-run this script to build and verify webrisc-v-app.tar!"
    exit 1
}

Push-Location $webDir
try {
    Write-Host "=== 1. Checking git branch & diff ===" -ForegroundColor Cyan
    git status -s
    git diff --stat ea0d51f -- www/src/functions.php

    Write-Host "=== 2. Building webrisc-v-app:latest ===" -ForegroundColor Cyan
    docker build -t webrisc-v-app:latest .

    Write-Host "=== 3. Smoke-testing container on http://localhost/ ===" -ForegroundColor Cyan
    docker rm -f webriscv_app 2>$null | Out-Null
    docker run -d --name webriscv_app -p 80:80 webrisc-v-app:latest | Out-Null
    Start-Sleep -Seconds 2
    $resp = Invoke-WebRequest -Uri "http://localhost/" -UseBasicParsing
    if ($resp.Content -notmatch "WebRISC-V") {
        throw "Unexpected page content on http://localhost/ — check COPY www/ /var/www/html/!"
    }
    Write-Host "Container HTTP 200 OK (WebRISC-V served)!" -ForegroundColor Green

    Write-Host "=== 4. Cleaning up test container ===" -ForegroundColor Cyan
    docker rm -f webriscv_app | Out-Null

    Write-Host "=== 5. Exporting webrisc-v-app.tar ===" -ForegroundColor Cyan
    docker save -o $outTar webrisc-v-app:latest
    Write-Host "Exported: $outTar ($((Get-Item $outTar).Length) bytes)" -ForegroundColor Green

    Write-Host "=== 6. Verifying tar with docker load ===" -ForegroundColor Cyan
    docker rmi webrisc-v-app:latest | Out-Null
    docker load -i $outTar
    docker run -d --name webriscv_verify -p 8089:80 webrisc-v-app:latest | Out-Null
    Start-Sleep -Seconds 2
    $resp2 = Invoke-WebRequest -Uri "http://localhost:8089/" -UseBasicParsing
    docker rm -f webriscv_verify | Out-Null
    if ($resp2.Content -notmatch "WebRISC-V") {
        throw "Verification after docker load failed!"
    }
    Write-Host "ALL DONE! webrisc-v-app.tar built and verified!" -ForegroundColor Green
} finally {
    Pop-Location
}
