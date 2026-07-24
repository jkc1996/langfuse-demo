[CmdletBinding()]
param(
    [ValidateSet("Start", "Stop", "Restart", "Status", "Logs", "Validate")]
    [string]$Action = "Status"
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$ComposeFile = Join-Path $ProjectRoot "compose.yaml"
$SecretFile = Join-Path $ProjectRoot ".langfuse.env"

function New-HexSecret {
    param([int]$Bytes = 32)
    $buffer = [byte[]]::new($Bytes)
    $generator = [Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $generator.GetBytes($buffer)
    }
    finally {
        $generator.Dispose()
    }
    return ([BitConverter]::ToString($buffer) -replace "-", "").ToLowerInvariant()
}

function Ensure-SecretFile {
    if (Test-Path -LiteralPath $SecretFile) {
        return
    }
    @(
        "POSTGRES_PASSWORD=$(New-HexSecret 24)"
        "CLICKHOUSE_PASSWORD=$(New-HexSecret 24)"
        "REDIS_PASSWORD=$(New-HexSecret 24)"
        "MINIO_ROOT_PASSWORD=$(New-HexSecret 24)"
        "NEXTAUTH_SECRET=$(New-HexSecret 32)"
        "LANGFUSE_SALT=$(New-HexSecret 32)"
        "LANGFUSE_ENCRYPTION_KEY=$(New-HexSecret 32)"
    ) | Set-Content -LiteralPath $SecretFile -Encoding Ascii
    Write-Host "Created .langfuse.env with local random secrets."
}

function Invoke-Compose {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Arguments)
    & podman compose --env-file $SecretFile --file $ComposeFile @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "podman compose failed with exit code $LASTEXITCODE"
    }
}

if (-not (Get-Command podman -ErrorAction SilentlyContinue)) {
    throw "Podman was not found on PATH. Start or reinstall Podman Desktop."
}

Ensure-SecretFile

switch ($Action) {
    "Start" {
        Invoke-Compose config --quiet
        Invoke-Compose up --detach
        Write-Host ""
        Write-Host "Langfuse is starting at http://localhost:3000"
        Write-Host "Run '.\scripts\langfuse.ps1 Status' to check readiness."
    }
    "Stop" {
        Invoke-Compose down
        Write-Host "Containers stopped. Persistent volumes were preserved."
    }
    "Restart" {
        Invoke-Compose down
        Invoke-Compose up --detach
    }
    "Status" {
        Invoke-Compose ps
    }
    "Logs" {
        Invoke-Compose logs --tail 200
    }
    "Validate" {
        Invoke-Compose config --quiet
        Write-Host "Compose configuration is valid."
    }
}
