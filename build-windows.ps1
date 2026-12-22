# ParaNoya application build only. Does not create or invoke an installer.
# Usage: powershell -ExecutionPolicy Bypass -File .\build-windows.ps1 -Version 1.2.5.8
[CmdletBinding()]
param([string]$Version)

$ErrorActionPreference = 'Stop'
$repo = $PSScriptRoot
if ((Split-Path -Leaf $repo) -eq 'installer') { $repo = Split-Path -Parent $repo }
$repo = [IO.Path]::GetFullPath($repo)
$generated = Join-Path $repo 'build\generated'
$stage = Join-Path $repo 'build\dist-stage'
$output = Join-Path $repo 'dist'
$tempData = $null
$previousData = [Environment]::GetEnvironmentVariable('PARANOYA_DATA_DIR', 'Process')
$previousQt = [Environment]::GetEnvironmentVariable('QT_QPA_PLATFORM', 'Process')
try {
    # Verify the requested version before installing, testing or building anything.
    if ([string]::IsNullOrWhiteSpace($Version) -or $Version -cnotmatch '^(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*))?$') {
        throw 'Version zorunludur: -Version 1.0.0 veya -Version 1.2.5.8 kullanin (3 veya 4 sayisal bilesen).'
    }
    $parts = @($Version.Split('.') | ForEach-Object { [int64]::Parse($_) })
    if (@($parts | Where-Object { $_ -gt 65535 }).Count -gt 0) {
        throw 'Windows dosya surumu icin her bilesen 0-65535 araliginda olmalidir.'
    }
    $fileParts = @($parts)
    while ($fileParts.Count -lt 4) { $fileParts += [int64]0 }
    foreach ($name in @('src/core/finance_core.py','ailefinans.py','ParaNoya.spec','release-config.json','requirements-build.txt','windows-build.json','release_tools\Test-ParaNoya-Local.ps1')) {
        if (-not (Test-Path -LiteralPath (Join-Path $repo $name) -PathType Leaf)) {
            throw "Kaynak dosya eksik: $name"
        }
    }
    $manifest = Get-Content -LiteralPath (Join-Path $repo 'windows-build.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($manifest.executable -cne 'ParaNoya.exe') { throw 'windows-build.json executable alani ParaNoya.exe olmali.' }
    $config = Get-Content -LiteralPath (Join-Path $repo 'release-config.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($config.repository -cne 'mburakharput/uygulama-guncellemeleri' -or $config.asset_prefix -cne 'ParaNoya' -or $config.tag_prefix -cne 'ParaNoya-v') {
        throw 'ParaNoya guncelleme kimligi kaynak yapida beklenenden farkli.'
    }
    $config.version = $Version

    $launcher = Get-Command py -ErrorAction SilentlyContinue
    if ($launcher) {
        $python = $launcher.Source
        $pythonArgs = @('-3')
    } else {
        $launcher = Get-Command python -ErrorAction SilentlyContinue
        if (-not $launcher) { throw 'Python 3 bulunamadi. Python 3 yukleyin.' }
        $python = $launcher.Source
        $pythonArgs = @()
    }

    # Generated metadata belongs to the build only: installed data and signing keys are untouched.
    if (Test-Path $generated) { Remove-Item -LiteralPath $generated -Recurse -Force }
    if (Test-Path $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    if (Test-Path $output) { Remove-Item -LiteralPath $output -Recurse -Force }
    New-Item -ItemType Directory -Path $generated -Force | Out-Null
    # Windows PowerShell 5.1 Set-Content -Encoding UTF8 adds a BOM; json.loads(utf-8) rejects it.
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [IO.File]::WriteAllText((Join-Path $generated 'release-config.json'), ($config | ConvertTo-Json -Depth 12), $utf8)

    $v = ($fileParts -join ', ')
    $versionText = @"
VSVersionInfo(
  ffi=FixedFileInfo(filevers=($v), prodvers=($v),
    mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'mburakharput'),
      StringStruct('FileDescription', 'ParaNoya'),
      StringStruct('FileVersion', '$Version'),
      StringStruct('InternalName', 'ParaNoya'),
      StringStruct('OriginalFilename', 'ParaNoya.exe'),
      StringStruct('ProductName', 'ParaNoya'),
      StringStruct('ProductVersion', '$Version')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ])
"@
    [IO.File]::WriteAllText((Join-Path $generated 'windows-version.txt'), $versionText, $utf8)

    Push-Location $repo
    try {
        Write-Host "ParaNoya $Version - bagimliliklar hazirlaniyor..."
        & $python @pythonArgs -m pip install -r (Join-Path $repo 'requirements-build.txt')
        if ($LASTEXITCODE -ne 0) { throw "Bagimlilik hazirligi basarisiz: $LASTEXITCODE" }

        Write-Host 'Yerel regresyon testleri...'
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo 'release_tools\Test-ParaNoya-Local.ps1')
        if ($LASTEXITCODE -ne 0) { throw "Testler basarisiz: $LASTEXITCODE" }

        $tempData = Join-Path ([IO.Path]::GetTempPath()) ('paranoya-build-smoke-' + [guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Path $tempData | Out-Null
        [Environment]::SetEnvironmentVariable('PARANOYA_DATA_DIR', $tempData, 'Process')
        [Environment]::SetEnvironmentVariable('QT_QPA_PLATFORM', 'offscreen', 'Process')
        $sourceReport = Join-Path $tempData 'source-smoke.json'
        & $python @pythonArgs (Join-Path $repo 'ailefinans.py') '--smoke-test' $sourceReport
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $sourceReport)) {
            throw 'Kaynak uygulama acilis/saglik kontrolu basarisiz.'
        }

        Write-Host 'PyInstaller uygulama ve guncelleme yardimcisi derleniyor...'
        & $python @pythonArgs -m PyInstaller --noconfirm --clean --distpath $stage --workpath (Join-Path $repo 'build\pyinstaller-work') (Join-Path $repo 'ParaNoya.spec')
        if ($LASTEXITCODE -ne 0) { throw "Uygulama derlemesi basarisiz: $LASTEXITCODE" }
        $built = Join-Path $stage 'ParaNoya'
        $main = Join-Path $built 'ParaNoya.exe'
        $helper = Join-Path $built 'ParaNoyaUpdater.exe'
        if (-not (Test-Path $main) -or -not (Test-Path $helper)) {
            throw 'Ana EXE veya guncelleme yardimcisi derleme ciktisinda eksik.'
        }
        # PyInstaller onedir uses _internal for Analysis datas (the updater
        # is a separate onefile executable with its own embedded config).
        $embeddedConfig = Join-Path $built '_internal\release-config.json'
        if (-not (Test-Path -LiteralPath $embeddedConfig -PathType Leaf)) {
            throw "Surumlu guncelleme yapilandirmasi eksik: $embeddedConfig"
        }
        $embedded = Get-Content -LiteralPath $embeddedConfig -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($embedded.version -cne $Version -or $embedded.repository -cne 'mburakharput/uygulama-guncellemeleri' -or $embedded.asset_prefix -cne 'ParaNoya') {
            throw "Derlenmis guncelleme yapilandirmasi talep edilen surumle veya uygulama kimligiyle uyusmuyor: $Version"
        }

        # Keep the standalone updater self-test and app smoke test from CI.
        $helperReport = Join-Path $tempData 'helper.json'
        & $helper --self-test --self-test-report $helperReport
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path $helperReport)) {
            throw 'Guncelleme yardimcisi saglik kontrolu basarisiz.'
        }
        $helperResult = Get-Content -LiteralPath $helperReport -Raw | ConvertFrom-Json
        if ($helperResult.ok -ne $true) { throw 'Guncelleme yardimcisi raporu gecersiz.' }

        $exeReport = Join-Path $tempData 'compiled-smoke.json'
        & $main --smoke-test $exeReport
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path $exeReport)) {
            throw 'Derlenmis uygulama acilis/saglik kontrolu basarisiz.'
        }
        $exeResult = Get-Content -LiteralPath $exeReport -Raw | ConvertFrom-Json
        if ($exeResult.ok -ne $true) { throw 'Derlenmis uygulama raporu gecersiz.' }

        # Move ALL compiled dependencies next to the main executable, no setup creation.
        Move-Item -LiteralPath $built -Destination $output
        # Optional user-supplied Tesseract runtime. Not downloaded or signed by ParaNoya.
        # Runtime is only embedded if the user explicitly places complete files
        # under packaging/ocr-runtime before invoking the local build.
        $ocrSource = Join-Path $repo 'packaging\ocr-runtime'
        if (Test-Path -LiteralPath $ocrSource -PathType Container) {
            foreach ($required in @('tesseract.exe','tessdata\tur.traineddata','tessdata\eng.traineddata')) {
                if (-not (Test-Path -LiteralPath (Join-Path $ocrSource $required) -PathType Leaf)) {
                    throw "OCR paketleme girdisi eksik: $required"
                }
            }
            $ocrDestination = Join-Path $output 'ocr-runtime'
            if (Test-Path -LiteralPath $ocrDestination) { throw 'OCR hedef klasoru zaten var.' }
            Copy-Item -LiteralPath $ocrSource -Destination $ocrDestination -Recurse
            Write-Host 'Kullanici tarafindan saglanan yerel Tesseract OCR pakete eklendi.'
        } else {
            Write-Host 'OCR calisma dosyalari saglanmadi; sistemde kurulu Tesseract kullanilabilir.'
        }
        Write-Host "BASARILI: $output\ParaNoya.exe (surum $Version)" -ForegroundColor Green
        Write-Host 'Kurulum dosyasi uretilmedi; kuruluma ozel ayarlar paketleme asamasina birakildi.'
    } finally {
        Pop-Location
    }
} catch {
    Write-Error ("ParaNoya Windows derlemesi basarisiz: " + $_.Exception.Message) -ErrorAction Continue
    exit 1
} finally {
    [Environment]::SetEnvironmentVariable('PARANOYA_DATA_DIR', $previousData, 'Process')
    [Environment]::SetEnvironmentVariable('QT_QPA_PLATFORM', $previousQt, 'Process')
    if ($tempData -and (Test-Path -LiteralPath $tempData)) {
        Remove-Item -LiteralPath $tempData -Recurse -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path -LiteralPath $generated) {
        Remove-Item -LiteralPath $generated -Recurse -Force -ErrorAction SilentlyContinue
    }
    if (Test-Path -LiteralPath $stage) {
        Remove-Item -LiteralPath $stage -Recurse -Force -ErrorAction SilentlyContinue
    }
}
