param(
    [Parameter(Mandatory = $true)][string]$Python,
    [Parameter(Mandatory = $true)][string]$Saida
)
$ErrorActionPreference = 'Stop'
$pythonExe = (Resolve-Path -LiteralPath $Python).Path
$destino = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Saida)
if ([IO.Path]::GetExtension($destino) -ne '.exe') { throw 'Use um destino .exe' }
if (Test-Path -LiteralPath $destino) { throw "O destino existe: $destino" }
& $pythonExe -I -c 'import struct, tkinter; assert struct.calcsize("P")==8; tkinter.Tk().destroy()'
if ($LASTEXITCODE) { throw 'Use CPython x64 com Tkinter.' }
$entrada = Join-Path $PSScriptRoot 'Iniciar.cs'
$zip = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString('N') + '.zip')
try {
    & $pythonExe -I (Join-Path $PSScriptRoot 'pacote.py') $zip
    if ($LASTEXITCODE) { throw 'Falha ao criar pacote.' }
    $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    & $csc /nologo /target:winexe /platform:x64 /codepage:65001 /reference:System.IO.Compression.dll /reference:System.IO.Compression.FileSystem.dll "/resource:$zip,pacote" "/out:$destino" $entrada
    if ($LASTEXITCODE) {throw 'erro'}
} finally {
    if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip }
}
Write-Output $destino
