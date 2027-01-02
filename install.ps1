# Installs or updates labor-scope for the current user, on Windows:
#   irm https://raw.githubusercontent.com/Chri5thian/labor-scope-firmware/main/install.ps1 | iex
# $env:LABOR_SCOPE_VERSION = 'v2.0.0-beta.2' takes that version.
& {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'
    $file = 'labor-scope-setup.exe'
    $releases = 'https://github.com/Chri5thian/labor-scope-firmware/releases'
    $from = if ($env:LABOR_SCOPE_VERSION) { "$releases/download/$env:LABOR_SCOPE_VERSION" } else { "$releases/latest/download" }
    # Only for the test of this file.
    if ($env:LABOR_SCOPE_FROM) { $from = $env:LABOR_SCOPE_FROM }
    # The setup would close it, in the middle of a recording too.
    if (Get-Process labor-scope -ErrorAction SilentlyContinue | Where-Object Path -Like '*\Labor Scope\*') {
        throw 'Labor Scope is running. Close it first, and the AI assistants that use it.'
    }
    $new = Join-Path ([IO.Path]::GetTempPath()) "labor-scope-$([guid]::NewGuid())"
    $null = New-Item -ItemType Directory $new
    try {
        Write-Host "Downloading $file"
        foreach ($name in $file, 'SHA256SUMS') {
            Invoke-WebRequest "$from/$name" -OutFile (Join-Path $new $name) -UseBasicParsing
        }
        $line = Get-Content (Join-Path $new 'SHA256SUMS') | Where-Object { $_ -match "^(\w{64}) [ *]$([regex]::Escape($file))$" }
        $found = (Get-FileHash (Join-Path $new $file) -Algorithm SHA256).Hash
        if (-not $line -or ($line -split ' ')[0] -ne $found) { throw 'The checksum is wrong. Nothing was installed.' }
        $setup = Start-Process (Join-Path $new $file) '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -Wait -PassThru
        if ($setup.ExitCode) { throw "The setup ended with code $($setup.ExitCode)." }
        Write-Host 'Installed. Connect the Scope and open "Labor Scope" in the Start menu.'
        Write-Host 'To remove it: Settings, Apps, Labor Scope.'
    } finally {
        Remove-Item $new -Recurse -Force
    }
}
