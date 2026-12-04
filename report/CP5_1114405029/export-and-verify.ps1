[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$tar = Join-Path $root 'webrisc-v-app.tar'
$expected = 'sha256:2a498bfbd721dfd971b406dc33abdc4513fa69c3d40fc07d9bf51142a4ac667b'
$sourceTag = 'cp5-webriscv-min:20261203-213908-739848'
$tag = 'webrisc-v-app:latest'
$modified = '4f78ca00edfc'
$dockerCommand = Get-Command docker.exe -ErrorAction SilentlyContinue
$dockerPath = if ($dockerCommand) { $dockerCommand.Source } else {
    Join-Path $env:LOCALAPPDATA 'Programs/DockerDesktop/resources/bin/docker.exe'
}
if (-not (Test-Path -LiteralPath $dockerPath)) { throw 'Docker CLI not found' }
function Invoke-Docker {
    & $dockerPath --context desktop-linux @args
    if ($LASTEXITCODE -ne 0) { throw "Docker command failed: $($args -join ' ')" }
}
function Update-Manifest {
    $manifest = Join-Path $root 'SHA256SUMS.txt'
    Get-ChildItem -LiteralPath $root -Recurse -File |
        Where-Object Name -ne 'SHA256SUMS.txt' |
        Sort-Object FullName | ForEach-Object {
            $relative = $_.FullName.Substring($root.Length + 1).Replace('\','/')
            '{0}  {1}' -f (Get-FileHash -LiteralPath $_.FullName).Hash.ToLowerInvariant(), $relative
        } | Set-Content -LiteralPath $manifest -Encoding ascii
}

if ((Invoke-Docker info --format '{{.OSType}}') -ne 'linux') { throw 'Linux engine required' }
if ((Invoke-Docker image inspect --format '{{.Id}}' $sourceTag) -ne $expected -or
    (Invoke-Docker container inspect --format '{{.Image}}' $modified) -ne $expected) {
    throw 'Tested image or original container identity differs'
}
$existing = @(Invoke-Docker image ls --no-trunc --format '{{.ID}}' --filter "reference=$tag")
if ($existing.Count -gt 0 -and ($existing.Count -ne 1 -or $existing[0] -ne $expected)) {
    throw "$tag already identifies another image"
}
if (Test-Path -LiteralPath $tar) { throw 'Final archive already exists. Preserve it before another export.' }

$nonce = [guid]::NewGuid().ToString('N')
$run = New-Item -ItemType Directory -Path (Join-Path $root "evidence/docker-reload-$nonce")
$staged = Join-Path $run.FullName 'webrisc-v-app.tar.pending'
$created = $null
try {
    Invoke-Docker image tag $expected $tag
    Invoke-Docker image save --output $staged $tag
    $before = (Get-FileHash -LiteralPath $staged).Hash
    Push-Location -LiteralPath $run.FullName
    try {
        Invoke-Docker image load --input $staged | Tee-Object -FilePath './load.log'
    } finally { Pop-Location }
    if ((Invoke-Docker image inspect --format '{{.Id}}' $tag) -ne $expected) { throw 'Reloaded image differs' }

    $created = Invoke-Docker run -d --label "cp5.delivery.verification=$nonce" -p '127.0.0.1::80' $tag
    if ((Invoke-Docker container inspect --format '{{.Image}}' $created) -ne $expected) { throw 'Runtime image differs' }
    $mapped = Invoke-Docker port $created '80/tcp'
    if ($mapped -notmatch '^127\.0\.0\.1:(\d+)$') { throw 'Unexpected port mapping' }
    $url = "http://127.0.0.1:$($Matches[1])/"
    $reportedSource = (Invoke-Docker exec $created sha256sum /var/www/html/src/functions.php) -split '\s+'
    $packagedSource = (Get-FileHash -LiteralPath (Join-Path $root 'www/src/functions.php')).Hash
    if ($reportedSource[0] -ne $packagedSource) { throw 'Packaged PHP differs from reloaded image' }
    $php = (Invoke-Docker exec $created php -v)[0]
    if ($php -notmatch '^PHP 8\.0\.\d+' -or (Invoke-Docker exec $created php -m) -notcontains 'gmp') { throw "Unexpected PHP/GMP: $php" }
    $httpOK = $false
    for ($attempt = 0; $attempt -lt 20; $attempt++) {
        try {
            $reply = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 3
            if ($reply.StatusCode -eq 200 -and $reply.Content -match 'WebRISC-V') {
                $httpOK = $true
                break
            }
        } catch { Start-Sleep -Milliseconds 500 }
    }
    if (-not $httpOK) { throw 'WebRISC-V HTTP smoke test failed' }
    & python (Join-Path $root 'source/test-http.py') $url (Join-Path $run.FullName 'http') |
        Tee-Object -FilePath (Join-Path $run.FullName 'functional-http.log')
    if ($LASTEXITCODE -ne 0) { throw 'Reloaded application functional test failed' }
    if ((Get-FileHash -LiteralPath $staged).Hash -ne $before) { throw 'Archive hash changed' }
    Move-Item -LiteralPath $staged -Destination $tar
    @("PASS image $expected", "PASS PHP/GMP $php", "PASS HTTP and MIN regression $url",
      "SHA256 $($before.ToLowerInvariant())  webrisc-v-app.tar") |
        Tee-Object -FilePath (Join-Path $run.FullName 'result.log')
} finally {
    if ($created -match '^[a-f0-9]{64}$') {
        Invoke-Docker container rm -f $created | Out-Null
    }
    Update-Manifest
}

