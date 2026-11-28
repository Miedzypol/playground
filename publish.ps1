<#
.SYNOPSIS
Builds and publishes the epo-playground package.

.PARAMETER Repository
Target index: testpypi or pypi.

.PARAMETER PyPI
Shortcut to publish directly to real PyPI (sets -Repository pypi).

.PARAMETER Python
Python executable to use. Defaults to "python".

.PARAMETER BuildOnly
Build and run twine check without uploading.

.PARAMETER Force
Skip the final publish confirmation prompt.
#>
[CmdletBinding()]
param(
    [ValidateSet('testpypi', 'pypi')]
    [string]$Repository = 'testpypi',

    [switch]$PyPI,

    [string]$Python = 'python',

    [switch]$BuildOnly,

    [switch]$Force
)

if ($PyPI) {
    $Repository = 'pypi'
}

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PyprojectPath = Join-Path $Root 'pyproject.toml'
$InitPath = Join-Path $Root 'src\epo_playground\__init__.py'
$DistPath = Join-Path $Root 'dist'
$BuildPath = Join-Path $Root 'build'

function Invoke-Python {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments,

        [Parameter(Mandatory = $true)]
        [string]$FailureMessage
    )

    $previousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & $Python @Arguments 2>&1 | ForEach-Object { Write-Host "$_" }
        $exitCode = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $previousErrorActionPreference
    }

    if ($exitCode -ne 0) {
        throw $FailureMessage
    }
}

if (-not (Test-Path -LiteralPath $PyprojectPath)) {
    throw "Could not find pyproject.toml at $PyprojectPath"
}

if (-not (Test-Path -LiteralPath $InitPath)) {
    throw "Could not find package __init__.py at $InitPath"
}

if (-not (Get-Command $Python -ErrorAction SilentlyContinue)) {
    throw "Python executable not found: $Python"
}

$previousErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
& $Python -c "import build, twine" > $null 2>&1
$importExitCode = $LASTEXITCODE
$ErrorActionPreference = $previousErrorActionPreference
if ($importExitCode -ne 0) {
    throw "Missing build or twine. Install them with: $Python -m pip install --upgrade build twine"
}

$pyproject = Get-Content -LiteralPath $PyprojectPath -Raw
if ($pyproject -notmatch '(?m)^name\s*=\s*"([^"]+)"') {
    throw "Could not read the package name from pyproject.toml"
}
$PackageName = $Matches[1]

if ($pyproject -notmatch '(?m)^version\s*=\s*"([^"]+)"') {
    throw "Could not read the version from pyproject.toml"
}
$Version = $Matches[1]

$initContent = Get-Content -LiteralPath $InitPath -Raw
if ($initContent -notmatch '__version__\s*=\s*"([^"]+)"') {
    throw "Could not read __version__ from $InitPath"
}
$InitVersion = $Matches[1]

if ($InitVersion -ne $Version) {
    throw "Version mismatch: pyproject.toml has $Version but __init__.py has $InitVersion"
}

if (Test-Path -LiteralPath $DistPath) {
    Remove-Item -LiteralPath $DistPath -Recurse -Force
}
New-Item -ItemType Directory -Path $DistPath | Out-Null

if (Test-Path -LiteralPath $BuildPath) {
    Remove-Item -LiteralPath $BuildPath -Recurse -Force
}

Push-Location $Root
try {
    Write-Host "Building $PackageName $Version..." -ForegroundColor Cyan
    Invoke-Python -Arguments @('-m', 'build') -FailureMessage 'Build failed'

    $distFiles = @(Get-ChildItem -LiteralPath $DistPath -File | Select-Object -ExpandProperty FullName)
    if ($distFiles.Count -eq 0) {
        throw "Build produced no distribution files"
    }

    Write-Host "Checking distributions..." -ForegroundColor Cyan
    Invoke-Python -Arguments (@('-m', 'twine', 'check') + $distFiles) -FailureMessage 'twine check failed'

    Write-Host "Artifacts:" -ForegroundColor Green
    foreach ($file in $distFiles) {
        Write-Host "  $file"
    }

    if ($BuildOnly) {
        Write-Host "Build-only mode selected. Nothing was uploaded." -ForegroundColor Yellow
        return
    }

    if (-not $Force) {
        $answer = Read-Host ("Publish {0} {1} to {2}? [Y/n]" -f $PackageName, $Version, $Repository)
        if ($answer.Trim().ToLowerInvariant() -in @('n', 'no')) {
            Write-Host "Publish cancelled." -ForegroundColor Yellow
            return
        }
    }

    $secureToken = Read-Host "Enter the $Repository API token" -AsSecureString
    $bstr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureToken)
    try {
        $token = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)
    }
    finally {
        [System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    }

    $token = ($token -replace '\s', '')
    if ([string]::IsNullOrWhiteSpace($token)) {
        throw "No API token was provided"
    }

    if (-not $token.StartsWith('pypi-')) {
        Write-Warning "The token does not start with pypi-. Continuing anyway."
    }

    $previousUsername = $env:TWINE_USERNAME
    $previousPassword = $env:TWINE_PASSWORD
    $env:TWINE_USERNAME = '__token__'
    $env:TWINE_PASSWORD = $token

    try {
        Write-Host "Uploading to $Repository..." -ForegroundColor Cyan
        Invoke-Python -Arguments (@('-m', 'twine', 'upload', '--repository', $Repository) + $distFiles) -FailureMessage 'Upload failed'
    }
    finally {
        if ($null -eq $previousUsername) {
            Remove-Item Env:TWINE_USERNAME -ErrorAction SilentlyContinue
        }
        else {
            $env:TWINE_USERNAME = $previousUsername
        }

        if ($null -eq $previousPassword) {
            Remove-Item Env:TWINE_PASSWORD -ErrorAction SilentlyContinue
        }
        else {
            $env:TWINE_PASSWORD = $previousPassword
        }

        $token = $null
    }

    Write-Host "Published $PackageName $Version to $Repository." -ForegroundColor Green

    if ($Repository -eq 'testpypi') {
        Write-Host "Test install:"
        Write-Host "  $Python -m pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ $PackageName==$Version"
    }
    else {
        Write-Host "Install:"
        Write-Host "  $Python -m pip install --upgrade $PackageName==$Version"
    }
}
finally {
    if (Test-Path -LiteralPath $BuildPath) {
        Remove-Item -LiteralPath $BuildPath -Recurse -Force -ErrorAction SilentlyContinue
    }
    Pop-Location
}
