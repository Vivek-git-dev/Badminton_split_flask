# Heroku Deployment Quick Start for ShuttleSplit
# Run this script in PowerShell to deploy to Heroku quickly

# Color helpers
$Green = @{ ForegroundColor = "Green" }
$Yellow = @{ ForegroundColor = "Yellow" }
$Red = @{ ForegroundColor = "Red" }

Write-Host "`n=== Heroku Deployment Quick Start ===" @Green

# Step 1: Login to Heroku
Write-Host "`n[1] Logging into Heroku..." @Yellow
heroku login

# Step 2: Create Heroku app
Write-Host "`n[2] Creating Heroku application..." @Yellow
Write-Host "Enter a unique app name (e.g., shuttlesplit-badminton-123):" @Yellow
$AppName = Read-Host "App name"

heroku create $AppName
if ($LASTEXITCODE -eq 0) {
    Write-Host "App created: https://${AppName}.herokuapp.com" @Green
} else {
    Write-Host "Failed to create app. Name may already exist." @Red
    exit 1
}

# Step 3: Set environment variables
Write-Host "`n[3] Setting environment variables..." @Yellow

Write-Host "Enter a strong SECRET_KEY (or press Enter for auto-generated):" @Yellow
$Secret = Read-Host "SECRET_KEY"
if (-not $Secret) {
    # Generate a random secret
    $Secret = [Convert]::ToBase64String((1..32 | ForEach-Object { [byte](Get-Random -Min 0 -Max 256) }))
    Write-Host "Generated SECRET: $Secret" @Green
}

heroku config:set SHUTTLESPLIT_SECRET="$Secret" --app $AppName
heroku config:set MAX_MEMBERS="25" --app $AppName
heroku config:set MAX_DURATION="10" --app $AppName
heroku config:set FLASK_ENV="production" --app $AppName

Write-Host "Environment variables set." @Green

# Step 4: Commit and push
Write-Host "`n[4] Committing Procfile and deployment files..." @Yellow
git add Procfile runtime.txt HEROKU_DEPLOYMENT.md
git commit -m "Add Heroku deployment configuration"

Write-Host "`n[5] Deploying to Heroku..." @Yellow
git push heroku main

if ($LASTEXITCODE -eq 0) {
    Write-Host "Deployment successful!" @Green
    Write-Host "Opening app in browser..." @Yellow
    heroku open --app $AppName
} else {
    Write-Host "Deployment failed. Check logs with: heroku logs --tail --app $AppName" @Red
}

Write-Host "`n[6] Monitoring deployment..." @Yellow
heroku logs --tail --app $AppName

Write-Host "`n=== Deployment Complete ===" @Green
Write-Host "App URL: https://${AppName}.herokuapp.com" @Green
Write-Host "Logs: heroku logs --tail --app $AppName" @Green
Write-Host "Restart app: heroku restart --app $AppName" @Green
