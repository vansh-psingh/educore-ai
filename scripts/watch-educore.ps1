# EducoreAI live-site watchdog - keeps the public URL working.
# Loop every 60s:
#   1. Java backend must listen on :8080 (restart jar if dead)
#   2. cloudflared quick tunnel must run (restart if dead)
#   3. If the tunnel hostname changed: patch api.js, sync deploy/, firebase deploy
# Run hidden at logon (Task Scheduler) or manually: powershell -File scripts\watch-educore.ps1
$ErrorActionPreference = "Continue"
$Root   = "A:\Projects\EducoreAI"
$Jar    = Join-Path $Root "target\educore-ai-1.0.0.jar"
$Cf     = "C:\Program Files (x86)\cloudflared\cloudflared.exe"
$Fb     = "C:\Users\Acer\AppData\Roaming\npm\firebase.cmd"
$JdkBin = "C:\Program Files\Microsoft\jdk-17.0.21.102-hotspot\bin"
$LogDir = Join-Path $Root "data"
$ApiJs  = Join-Path $Root "src\main\resources\static\js\api.js"
New-Item -ItemType Directory -Force $LogDir | Out-Null

function Test-Port8080 {
    return [bool](Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue)
}

while ($true) {
    # --- 1. backend ---
    if (-not (Test-Port8080)) {
        $env:PATH = "$JdkBin;$env:PATH"
        Start-Process -FilePath "java" -ArgumentList '-jar', "`"$Jar`"", 'web', '8080' `
            -WorkingDirectory $Root -WindowStyle Hidden `
            -RedirectStandardOutput (Join-Path $LogDir "server.log") `
            -RedirectStandardError  (Join-Path $LogDir "server-err.log")
        Start-Sleep -Seconds 8
    }

    # --- 2. tunnel ---
    if (-not (Get-Process cloudflared -ErrorAction SilentlyContinue)) {
        Start-Process -FilePath $Cf -ArgumentList 'tunnel', '--url', 'http://localhost:8080' `
            -WindowStyle Hidden `
            -RedirectStandardOutput (Join-Path $LogDir "tunnel-out.log") `
            -RedirectStandardError  (Join-Path $LogDir "tunnel.log")
        Start-Sleep -Seconds 15
    }

    # --- 3. discover URL; patch + redeploy only when it changed ---
    $url = $null
    foreach ($logFile in @((Join-Path $LogDir "tunnel.log"), (Join-Path $LogDir "tunnel-out.log"))) {
        if (Test-Path $logFile) {
            $content = Get-Content $logFile -Raw -ErrorAction SilentlyContinue
            $m = [regex]::Matches($content, 'https://[a-z0-9\-]+\.trycloudflare\.com')
            if ($m.Count -gt 0) { $url = $m[$m.Count - 1].Value }
        }
    }

    if ($url) {
        $js = Get-Content $ApiJs -Raw -ErrorAction SilentlyContinue
        if ($js -and -not ($js -match [regex]::Escape($url))) {
            $js = $js -replace 'https://[a-z0-9\-]+\.trycloudflare\.com', $url
            Set-Content $ApiJs $js -NoNewline

            # sync static into deploy/ and push to Firebase Hosting
            $src = Join-Path $Root "src\main\resources\static"
            $dst = Join-Path $Root "deploy"
            Get-ChildItem (Join-Path $src "*.html") | ForEach-Object {
                Copy-Item $_.FullName (Join-Path $dst $_.Name) -Force
            }
            Copy-Item (Join-Path $src "css"), (Join-Path $src "js") (Join-Path $dst "static") -Recurse -Force
            Push-Location $Root
            & $Fb deploy --only hosting | Out-File (Join-Path $LogDir "firebase-deploy.log") -Append
            Pop-Location
            "$(Get-Date -Format o) tunnel URL changed -> $url ; redeployed" |
                Out-File (Join-Path $LogDir "watchdog.log") -Append
        }
    }

    Start-Sleep -Seconds 60
}
