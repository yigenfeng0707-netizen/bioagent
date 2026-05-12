# BioAgent - Complete Auto Push with Proxy Detection
# This script automatically detects proxy and pushes to GitHub

$ErrorActionPreference = "Stop"

Write-Host "=" * 60
Write-Host "  [AUTO-PUSH] BioAgent GitHub Push System"
Write-Host "=" * 60

# Step 1: Detect Proxy
Write-Host "`n[Step 1/4] Detecting System Proxy..."

$proxyUrl = $null

# Method 1: Check Windows Registry
try {
    $regOutput = reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyServer 2>$null
    if ($regOutput -match "ProxyServer.*REG_SZ\s+(.+)") {
        $proxyServer = $Matches[1].Trim()
        Write-Host "  [FOUND] Registry Proxy: $proxyServer"
        
        # Parse proxy format (e.g., http=127.0.0.1:7897;https=127.0.0.1:7897)
        if ($proxyServer -match "=") {
            $parts = $proxyServer -split ";"
            foreach ($part in $parts) {
                if ($part -match "^http=(.+)$") {
                    $proxyUrl = "http://$($Matches[1])"
                    break
                }
            }
            if (-not $proxyUrl) {
                $proxyUrl = "http://$(($parts[0] -split '=')[1])"
            }
        } else {
            $proxyUrl = "http://$proxyServer"
        }
    }
} catch {
    Write-Host "  [INFO] No registry proxy found"
}

# Method 2: Check Environment Variables
if (-not $proxyUrl) {
    $envProxies = @('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY')
    foreach ($var in $envProxies) {
        $val = [Environment]::GetEnvironmentVariable($var)
        if ($val) {
            Write-Host "  [FOUND] Env $var=$val"
            $proxyUrl = $val
            break
        }
    }
}

# Method 3: Try common ports
if (-not $proxyUrl) {
    Write-Host "  [SCAN] Scanning common proxy ports..."
    $ports = @(7890, 7897, 1080, 8080, 10809)
    foreach ($port in $ports) {
        try {
            $tcp = New-Object System.Net.Sockets.TcpClient
            $result = $tcp.BeginConnect("127.0.0.1", $port, $null, $null)
            $wait = $result.AsyncWaitHandle.WaitOne(500, $false)
            if ($wait -and $tcp.Connected) {
                Write-Host "  [OPEN] Port $port is active"
                $proxyUrl = "http://127.0.0.1:$port"
                $tcp.Close()
                break
            }
            $tcp.Close()
        } catch {}
    }
}

# Final Proxy Decision
if ($proxyUrl) {
    Write-Host "`n  [SUCCESS] Using Proxy: $proxyUrl"
} else {
    Write-Host "`n  [WARNING] No proxy detected, will try direct connection"
}

# Step 2: Configure Git Proxy
Write-Host "`n[Step 2/4] Configuring Git..."

if ($proxyUrl) {
    git config --global http.proxy $proxyUrl
    git config --global https.proxy $proxyUrl
    Write-Host "  [DONE] Git proxy configured"
} else {
    git config --global --unset http.proxy 2>$null
    git config --global --unset https.proxy 2>$null
    Write-Host "  [DONE] Git proxy cleared (direct mode)"
}

# Show current config
Write-Host "`n  Current Git Config:"
git config --global --get http.proxy 2>$null | ForEach-Object { Write-Host "    HTTP Proxy: $_" }
git config --global --get https.proxy 2>$null | ForEach-Object { Write-Host "    HTTPS Proxy: $_" }

# Step 3: Prepare and Push
Write-Host "`n[Step 3/4] Preparing repository..."

Set-Location "d:\openfang\bioagent"

# Initialize git if needed
if (-not (Test-Path ".git")) {
    git init
    Write-Host "  [DONE] Git initialized"
}

# Add all files
git add -A
Write-Host "  [DONE] Files staged"

# Commit changes
$commitMsg = "BioAgent - Final submission with all competition materials"
git commit -m $commitMsg --allow-empty 2>$null
Write-Host "  [DONE] Committed changes"

# Step 4: Push to GitHub
Write-Host "`n[Step 4/4] Pushing to GitHub..."
Write-Host "  Repository: https://github.com/yigenfeng0707/bioagent"

$remoteUrl = "https://github.com/yigenfeng0707/bioagent.git"

# Check if remote exists
$remoteExists = git remote -v | Select-String "origin"
if (-not $remoteExists) {
    git remote add origin $remoteUrl
    Write-Host "  [DONE] Remote added"
}

# Try push with verbose output
Write-Host "`n  Attempting push (this may take a moment)..."
Write-Host "  " + "-" * 50

try {
    $pushOutput = git push -u origin main --verbose 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n" + "-" * 50
        Write-Host "`n  [SUCCESS!!!] Code pushed successfully!"
        
        # Verify
        Write-Host "`n[Verification] Checking remote..."
        $lsRemote = git ls-remote origin 2>&1
        if ($lsRemote) {
            $commitCount = ($lsRemote | Measure-Object).Count
            Write-Host "  Remote commits found: $commitCount"
        }
    } else {
        Write-Host "`n  [ERROR] Push failed with exit code: $LASTEXITCODE"
        Write-Host "  Output: $pushOutput"
        
        # Try alternative: push to master branch
        Write-Host "`n  Trying master branch..."
        $pushOutput2 = git push -u origin master --verbose 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  [SUCCESS] Pushed to master branch"
        }
    }
} catch {
    Write-Host "`n  [EXCEPTION] $($_.Exception.Message)"
    
    # Fallback: try without proxy
    Write-Host "`n  [FALLBACK] Trying without proxy..."
    git config --global --unset http.proxy
    git config --global --unset https.proxy
    $fallbackOutput = git push -u origin main 2>&1
    Write-Host "  Fallback result: $fallbackOutput"
}

# Final Summary
Write-Host "`n" + "=" * 60
Write-Host "  [COMPLETE] Auto Push Process Finished"
Write-Host "=" * 60
Write-Host "`nRepository URL: https://github.com/yigenfeng0707/bioagent"
Write-Host "Please verify at: https://github.com/yigenfeng0707/bioagent`n"
