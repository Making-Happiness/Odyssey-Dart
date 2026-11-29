param([int]$DebugPort = 0)
$ErrorActionPreference = 'Stop'
if (!$DebugPort) {
  $browser = Get-CimInstance Win32_Process | Where-Object {
    $_.Name -eq 'chrome.exe' -and $_.CommandLine -like '*--headless*static/index.html?managerUrl=*'
  } | Sort-Object CreationDate -Descending | Select-Object -First 1
  if (!$browser -or $browser.CommandLine -notmatch '--remote-debugging-port=(\d+)') {
    throw 'Start the Flutter Chrome tests first, then run this helper.'
  }
  $DebugPort = [int]$Matches[1]
}
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../build/web/canvaskit'))
if (!(Test-Path -LiteralPath $root)) { throw 'Build local web renderer first.' }
$tabs = Invoke-RestMethod "http://localhost:$DebugPort/json/list"
$tab = $tabs | Where-Object { $_.url -match '^http://localhost:\d+/static/index.html\?managerUrl=' } | Select-Object -First 1
if (!$tab) { throw 'No Flutter browser test page at this port.' }
$socket = [Net.WebSockets.ClientWebSocket]::new()
$timeout = [Threading.CancellationTokenSource]::new(180000)
$script:messageId = 0
function Send-Protocol($method, $parameters) {
  $script:messageId++
  $message = @{id=$script:messageId;method=$method;params=$parameters} | ConvertTo-Json -Depth 12 -Compress
  $bytes = [Text.Encoding]::UTF8.GetBytes($message)
  $null = $socket.SendAsync([ArraySegment[byte]]::new($bytes),[Net.WebSockets.WebSocketMessageType]::Text,$true,$timeout.Token).GetAwaiter().GetResult()
}
try {
  $null = $socket.ConnectAsync([Uri][string]$tab.webSocketDebuggerUrl,$timeout.Token).GetAwaiter().GetResult()
  Send-Protocol 'Fetch.enable' @{patterns=@(@{urlPattern='*/canvaskit/*';requestStage='Request'})}
  Send-Protocol 'Runtime.evaluate' @{expression='document.querySelector("iframe").contentWindow.location.reload()'}
  $buffer = [byte[]]::new(65536)
  while (!$timeout.IsCancellationRequested) {
    try { $received = $socket.ReceiveAsync([ArraySegment[byte]]::new($buffer),$timeout.Token).GetAwaiter().GetResult() } catch { break }
    if ($received.MessageType -eq [Net.WebSockets.WebSocketMessageType]::Close) { break }
    $message = [Text.Encoding]::UTF8.GetString($buffer,0,$received.Count) | ConvertFrom-Json
    if ($message.method -ne 'Fetch.requestPaused') { continue }
    $uri = [Uri]$message.params.request.url
    $relative = $uri.AbsolutePath.Substring('/canvaskit/'.Length)
    $file = [IO.Path]::GetFullPath((Join-Path $root $relative))
    if (!$file.StartsWith($root + [IO.Path]::DirectorySeparatorChar) -or !(Test-Path -LiteralPath $file -PathType Leaf)) {
      throw 'Unexpected renderer asset request.'
    }
    $type = if ($file.EndsWith('.wasm')) { 'application/wasm' } else { 'application/javascript' }
    Send-Protocol 'Fetch.fulfillRequest' @{
      requestId=$message.params.requestId;responseCode=200
      responseHeaders=@(@{name='Content-Type';value=$type})
      body=[Convert]::ToBase64String([IO.File]::ReadAllBytes($file))
    }
    Write-Output "Supplied local renderer: $relative"
  }
} finally { $socket.Dispose();$timeout.Dispose() }
