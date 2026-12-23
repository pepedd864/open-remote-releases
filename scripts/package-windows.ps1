param(
    [Parameter(Mandatory)][string]$BundleDir,
    [Parameter(Mandatory)][string]$OutputDir,
    [Parameter(Mandatory)][string]$AppIcon,
    [string]$InnoSetupInstaller
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$bundle = (Resolve-Path -LiteralPath $BundleDir).Path
$icon = (Resolve-Path -LiteralPath $AppIcon).Path
$output = (New-Item -ItemType Directory -Path $OutputDir -Force).FullName
$required = @(
    'OpenRemote.exe',
    'open-remote.exe',
    'OpenRemoteDesktopHelper.exe',
    'flutter_windows.dll',
    'openremote_native_plugin.dll',
    'webview_windows_plugin.dll',
    'ffmpeg\avcodec-62.dll',
    'ffmpeg\avutil-60.dll',
    'ffmpeg\licenses\COPYING.LGPLv2.1',
    'ffmpeg\licenses\README.txt',
    'data\app.so',
    'data/flutter_assets/AssetManifest.bin',
    'vdd/MttVDD.dll'
)
foreach ($file in $required) {
    if (!(Test-Path -LiteralPath (Join-Path $bundle $file) -PathType Leaf)) {
        throw "Missing $file from the Windows bundle"
    }
}

$version = (Get-Item -LiteralPath (Join-Path $bundle 'OpenRemote.exe')).VersionInfo
if ($version.ProductVersion -notmatch '^(\d+\.\d+\.\d+)(?:\+\d+)?$') {
    throw "Invalid Windows product version $($version.ProductVersion)"
}
$appVersion = $Matches[1]
$fileVersion = '{0}.{1}.{2}.{3}' -f $version.FileMajorPart, $version.FileMinorPart, $version.FileBuildPart, $version.FilePrivatePart

if ($env:SOURCE_VERSION -and ($appVersion -ne ($env:SOURCE_VERSION -split '[+]')[0] -or
    $fileVersion -ne $env:SOURCE_VERSION.Replace('+', '.'))) {
    throw "Windows product or file version does not match $env:SOURCE_VERSION"
}

$language = Join-Path $PSScriptRoot 'ChineseSimplified.isl'
if ((Get-FileHash -LiteralPath $language -Algorithm SHA256).Hash -ne 'dceca9fea16ea057a64012ac8744a1eca7dc6ce3187d0c8991accbb539f2d4a0') {
    throw 'Unexpected Inno Setup Chinese translation. See BUILD.md.'
}

$compilerVersion = '6.4.3'
$compilerChecksum = 'f3c42116542c4cc57263c5ba6c4feabfc49fe771f2f98a79d2f7628b8762723b'
$tag = 'is-' + $compilerVersion.Replace('.', '_')
$url = "https://github.com/jrsoftware/issrc/releases/download/$tag/innosetup-$compilerVersion.exe"
$workspace = Join-Path ([IO.Path]::GetTempPath()) ('openremote-package-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $workspace | Out-Null
try {
    $bootstrap = Join-Path $workspace 'inno-setup.exe'
    if ($InnoSetupInstaller) {
        Copy-Item -LiteralPath $InnoSetupInstaller -Destination $bootstrap
    } else {
        Invoke-WebRequest -Uri $url -OutFile $bootstrap -UseBasicParsing
    }
    if ((Get-FileHash -LiteralPath $bootstrap -Algorithm SHA256).Hash -ne $compilerChecksum) {
        throw 'Inno Setup download did not match the pinned SHA-256'
    }
    $compilerDir = Join-Path $workspace 'inno'
    $arguments = @('/PORTABLE=1', '/CURRENTUSER', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', "/DIR=`"$compilerDir`"")
    $bootstrapProcess = Start-Process -FilePath $bootstrap -ArgumentList $arguments -Wait -PassThru
    if ($bootstrapProcess.ExitCode -ne 0) {
        throw "Inno Setup extraction exited with code $($bootstrapProcess.ExitCode)"
    }

    $installer = Join-Path $workspace 'open-remote-windows-x64-setup.exe'
    & (Join-Path $compilerDir 'ISCC.exe') "/DBundleDir=$bundle" "/DAppVersion=$appVersion" "/DFileVersion=$fileVersion" "/DAppIcon=$icon" "/O$workspace" (Join-Path $PSScriptRoot 'open-remote.iss')
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $installer -PathType Leaf)) {
        throw 'OpenRemote installer compilation failed'
    }
    Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
    $zip = Join-Path $workspace 'open-remote-windows-x64.zip'
    $archive = [IO.Compression.ZipFile]::Open($zip, [IO.Compression.ZipArchiveMode]::Create)
    try {
        $prefixLength = $bundle.TrimEnd('\').Length + 1
        Get-ChildItem -LiteralPath $bundle -File -Recurse -Force | ForEach-Object {
            # ZIP paths must use forward slashes on Windows PowerShell as well.
            $name = $_.FullName.Substring($prefixLength).Replace('\', '/')
            [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive, $_.FullName, $name) | Out-Null
        }
    } finally {
        $archive.Dispose()
    }
    Move-Item -LiteralPath $installer, $zip -Destination $output -Force
} finally {
    Remove-Item -LiteralPath $workspace -Recurse -Force
}
