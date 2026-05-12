# BioAgent - GitHub Repository Creator and Pusher
# Creates repository if needed, then pushes code

$ErrorActionPreference = "Stop"

Write-Host "=" * 60
Write-Host "  [GITHUB SETUP] Repository Creation & Push"
Write-Host "=" * 60

# Step 1: Get credentials from git credential manager
Write-Host "`n[Step 1/4] Getting GitHub credentials..."

$credInput = "host=github.com`nprotocol=https`n`n"
$proc = New-Object System.Diagnostics.Process
$proc.StartInfo.FileName = "git"
$proc.StartInfo.Arguments = "credential fill"
$proc.StartInfo.UseShellExecute = $false
$proc.StartInfo.RedirectStandardInput = $true
$proc.StartInfo.RedirectStandardOutput = $true
$proc.Start()

$proc.StandardInput.Write($credInput)
$proc.StandardInput.Close()
$output = $proc.StandardOutput.ReadToEnd()
$proc.WaitForExit()

$creds = @{}
foreach ($line in $output -split "`n") {
    if ($line -match "^([^=]+)=(.+)$") {
        $creds[$Matches[1]] = $Matches[2]
    }
}

$username = $creds['username']
$token = $creds['password']

if (-not $token) {
    Write-Host "  [ERROR] No credentials found!"
    exit 1
}

Write-Host "  [OK] Credentials obtained for user: $username"

# Step 2: Check/Create repository using GitHub API
Write-Host "`n[Step 2/4] Checking/Creating repository..."

$repoName = "bioagent"
$apiUrl = "https://api.github.com/repos/$username/$repoName"

# Configure proxy for web requests
$proxy = New-Object System.Net.WebProxy("http://127.0.0.1:7897")

try {
    # Check if repo exists
    Write-Host "  Checking if repository exists..."
    
    $headers = @{
        "Authorization" = "token $token"
        "Accept" = "application/vnd.github.v3+json"
        "User-Agent" = "BioAgent-AutoPush"
    }
    
    [System.Net.WebRequest]::DefaultWebProxy = $proxy
    
    try {
        $response = Invoke-RestMethod -Uri $apiUrl -Headers $headers -Method Get
        Write-Host "  [OK] Repository already exists: $($response.full_name)"
        Write-Host "       URL: $($response.html_url)"
        Write-Host "       Description: $($response.description)"
    } catch {
        if ($_.Exception.Response.StatusCode.value__ -eq 404) {
            Write-Host "  [INFO] Repository not found, creating..."
            
            $createUrl = "https://api.github.com/user/repos"
            $body = @{
                name = $repoName
                description = "BioAgent: Multi-Agent System for Bioinformatics Research - Agent for Science Competition"
                private = $false
                has_issues = true
                has_projects = true
                has_wiki = true
            } | ConvertTo-Json
            
            $createResponse = Invoke-RestMethod -Uri $createUrl -Headers $headers -Method Post -Body $body -ContentType "application/json"
            Write-Host "  [SUCCESS] Repository created!"
            Write-Host "           URL: $($createResponse.html_url)"
        } else {
            throw $_
        }
    }
} catch {
    Write-Host "  [ERROR] API call failed: $($_.Exception.Message)"
    Write-Host "  Will attempt push anyway..."
}

# Step 3: Push code
Write-Host "`n[Step 3/4] Pushing code to GitHub..."

Set-Location "d:\openfang\bioagent"

# Ensure we're on master branch
$currentBranch = git branch --show-current
Write-Host "  Current branch: $currentBranch"

if ($currentBranch -ne "master") {
    git checkout master 2>$null
    if ($LASTEXITCODE -ne 0) {
        # If master doesn't exist, rename current branch
        git branch -m master
        Write-Host "  Renamed branch to master"
    }
}

# Stage all changes
git add -A
Write-Host "  [DONE] Files staged"

# Commit
git commit -m "BioAgent - Complete competition submission with all materials" --allow-empty 2>$null
Write-Host "  [DONE] Changes committed"

# Push with verbose output
Write-Host "`n  Pushing to origin/master (via proxy http://127.0.0.1:7897)..."
Write-Host "  " + "-" * 50

$pushOutput = git push -u origin master --verbose 2>&1
Write-Host $pushOutput

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n" + "-" * 50
    Write-Host "`n  [SUCCESS!!!] Code pushed successfully!"
} else {
    Write-Host "`n  [WARNING] Push may have issues (exit code: $LASTEXITCODE)"
    Write-Host "  Output: $pushOutput"
}

# Step 4: Verify
Write-Host "`n[Step 4/4] Verifying remote repository..."

Start-Sleep -Seconds 2

try {
    $verifyResponse = Invoke-RestMethod -Uri $apiUrl -Headers $headers -Method Get
    Write-Host "`n  [VERIFICATION SUCCESS]"
    Write-Host "  Repository: $($verifyResponse.html_url)"
    Write-Host "  Default Branch: $($verifyResponse.default_branch)"
    Write-Host "  Stars: $($verifyResponse.stargazers_count)"
    Write-Host "  Created: $($verifyResponse.created_at)"
    
    # List files in root
    $contentsUrl = "$apiUrl/contents/"
    $files = Invoke-RestMethod -Uri $contentsUrl -Headers $headers -Method Get
    Write-Host "`n  Files in repository root ($(($files | Measure-Object).Count) items):"
    foreach ($file in $files | Select-Object -First 15) {
        Write-Host "    - $($file.name) ($($file.type))"
    }
    if (($files | Measure-Object).Count -gt 15) {
        Write-Host "    ... and $(($files | Measure-Object).Count - 15) more files"
    }
    
} catch {
    Write-Host "  [WARNING] Could not verify: $($_.Exception.Message)"
}

# Final Summary
Write-Host "`n" + "=" * 60
Write-Host "  [COMPLETE] GitHub Setup Finished"
Write-Host "=" * 60
Write-Host "`nRepository: https://github.com/yigenfeng0707/bioagent"
Write-Host "Please visit the URL above to verify all files are present!`n"
