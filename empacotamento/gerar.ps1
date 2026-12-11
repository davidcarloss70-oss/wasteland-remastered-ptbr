param(
    [Parameter(Mandatory = $true)][string]$Python,
    [Parameter(Mandatory = $true)][string]$Saida
)

$ErrorActionPreference = 'Stop'
$projeto = Split-Path $PSScriptRoot
$pythonExe = (Resolve-Path -LiteralPath $Python).Path
$runtime = Split-Path $pythonExe
$saidaZip = [System.IO.Path]::GetFullPath($Saida)
if (Test-Path -LiteralPath $saidaZip) { throw "A saída já existe: $saidaZip" }
& $pythonExe -c 'import struct,tkinter; assert struct.calcsize("P")==8'
if ($LASTEXITCODE) { throw 'É preciso um CPython x64 com Tkinter.' }
$pasta = Join-Path (Split-Path $saidaZip) ('wasteland-portatil-' + [guid]::NewGuid().ToString('N'))
$runtimeSaida = Join-Path $pasta 'runtime'
New-Item -ItemType Directory -Path $pasta,$runtimeSaida | Out-Null
foreach ($item in @('Lib','DLLs','tcl','python.exe','pythonw.exe','LICENSE.txt')) {
    Copy-Item -LiteralPath (Join-Path $runtime $item) -Destination $runtimeSaida -Recurse
}
Get-ChildItem -LiteralPath $runtime -Filter '*.dll' -File | Copy-Item -Destination $runtimeSaida
New-Item -ItemType Directory -Path (Join-Path $pasta 'aplicativo'),(Join-Path $pasta 'traducao') | Out-Null
foreach ($arquivo in @('editor.py','lote.py','menu.py','recursos.py','terminal.py')) {
    Copy-Item -LiteralPath (Join-Path $projeto "aplicativo\$arquivo") -Destination (Join-Path $pasta 'aplicativo')
}
Copy-Item -LiteralPath (Join-Path $projeto 'traducao\pt-BR.json') -Destination (Join-Path $pasta 'traducao')
$interface = Join-Path $projeto 'traducao\interface-pt-BR.json'
if (Test-Path -LiteralPath $interface) {
    Copy-Item -LiteralPath $interface -Destination (Join-Path $pasta 'traducao')
}
Copy-Item -LiteralPath (Join-Path $projeto 'README.md') -Destination $pasta
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$entrada = Join-Path $PSScriptRoot 'Iniciar.cs'
& $csc /nologo /target:winexe /platform:x64 /codepage:65001 "/out:$pasta\Wasteland-PTBR.exe" $entrada
if ($LASTEXITCODE) { throw 'Falha ao compilar o editor.' }
& (Join-Path $runtimeSaida 'python.exe') -I -c 'import tkinter; root=tkinter.Tk(); root.destroy()'
if ($LASTEXITCODE) { throw 'Falha ao iniciar Tkinter no runtime portátil.' }
Compress-Archive -Path (Join-Path $pasta '*') -DestinationPath $saidaZip
Write-Output $saidaZip
