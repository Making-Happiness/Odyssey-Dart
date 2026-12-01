param(
  [ValidateSet('chrome', 'edge', 'windows')]
  [string]$Device = 'chrome',
  [switch]$Debug,
  [switch]$Example,
  [int]$Port = 52374,
  [string]$RoutingProxyUrl = '',
  [string]$RoutingBaseUrl = '',
  [string]$RoutingApiKey = ''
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
  $packageConfig = Join-Path $runDirectory '.dart_tool/package_config.json'
  $needsPackages = !(Test-Path -LiteralPath $packageConfig)
  if (!$needsPackages) { $needsPackages = (Get-Content -Raw -LiteralPath $packageConfig) -notmatch '"name":\s*"geolocator"' }
  if ($needsPackages) {
    & flutter pub get
    if ($LASTEXITCODE -ne 0) { throw 'Flutter dependency setup failed.' }
  }
  $mode = if ($Debug) { '--debug' } else { '--release' }
  $webArguments = if ($Device -in @('chrome', 'edge')) {
    @('--no-web-resources-cdn', "--web-port=$Port")
  } else { @() }
  $defines = @()
  if ($RoutingProxyUrl) { $defines += "--dart-define=ROUTING_PROXY_URL=$RoutingProxyUrl" }
  if ($RoutingBaseUrl) { $defines += "--dart-define=ROUTING_BASE_URL=$RoutingBaseUrl" }
  if ($RoutingApiKey) { $defines += "--dart-define=ROUTING_API_KEY=$RoutingApiKey" }
  & flutter run --no-pub -d $Device $mode @webArguments @defines
  if ($LASTEXITCODE -ne 0) { throw "Flutter exited with code $LASTEXITCODE" }
} finally {
  $env:PUB_CACHE = $previousCache
  Pop-Location
}
