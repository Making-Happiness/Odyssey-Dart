param(
  [ValidateSet('chrome', 'edge', 'windows')]
  [string]$Device = 'chrome',
  [switch]$Debug,
  [switch]$Example,
  [int]$Port = 52374
)
$ErrorActionPreference = 'Stop'
$projectRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$manifestPath = Join-Path $projectRoot 'Maps/assets/offline/manifest.json'
if (!(Test-Path -LiteralPath $manifestPath)) { throw 'The offline map pack is missing.' }
Get-Command flutter -ErrorAction Stop | Out-Null
$previousCache = $env:PUB_CACHE
$runDirectory = if ($Example) { Join-Path $projectRoot 'Maps/example' } else { $projectRoot }
Push-Location -LiteralPath $runDirectory
try {
  if ((Get-Location).Path -ne $runDirectory) { throw 'Unexpected run directory' }
  $env:PUB_CACHE = Join-Path $projectRoot '.pub-cache'
  if (!(Test-Path -LiteralPath (Join-Path $runDirectory '.dart_tool/package_config.json'))) {
    & flutter pub get
    if ($LASTEXITCODE -ne 0) { throw 'Flutter dependency setup failed.' }
  }
  $mode = if ($Debug) { '--debug' } else { '--release' }
  $webArguments = if ($Device -in @('chrome', 'edge')) {
    @('--no-web-resources-cdn', "--web-port=$Port")
  } else { @() }
  & flutter run --no-pub -d $Device $mode @webArguments
  if ($LASTEXITCODE -ne 0) { throw "Flutter exited with code $LASTEXITCODE" }
} finally {
  $env:PUB_CACHE = $previousCache
  Pop-Location
}
