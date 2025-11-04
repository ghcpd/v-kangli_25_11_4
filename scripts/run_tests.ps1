Param(
    [string]$VenvPath = ".venv"
)

if (Test-Path "$VenvPath/Scripts/Activate.ps1") {
    . "$VenvPath/Scripts/Activate.ps1"
}

pytest --maxfail=1 --disable-warnings -q @Args
