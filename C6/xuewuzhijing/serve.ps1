# 学无止境 ENDLESS · 本地静态服务
# 用法：powershell -ExecutionPolicy Bypass -File serve.ps1
# 作用：把当前目录用 http://localhost:8080 提供出去，语音识别在 localhost 下更稳定。

$ErrorActionPreference = 'Stop'
$port = 8080
if ($env:PORT) { $port = [int]$env:PORT }

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$prefix = "http://localhost:$port/"

Write-Host ""
Write-Host "  学无止境 ENDLESS · 本地服务" -ForegroundColor Cyan
Write-Host "  目录：$root"
Write-Host "  地址：http://localhost:$port/"
Write-Host "  停止：Ctrl + C"
Write-Host ""

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add($prefix)
try { $listener.Start() }
catch {
  Write-Host "端口 $port 被占用，可在启动前设置环境变量 PORT 换一个端口。" -ForegroundColor Yellow
  exit 1
}

$types = @{
  '.html' = 'text/html; charset=utf-8'
  '.htm'  = 'text/html; charset=utf-8'
  '.js'   = 'application/javascript; charset=utf-8'
  '.css'  = 'text/css; charset=utf-8'
  '.json' = 'application/json; charset=utf-8'
  '.png'  = 'image/png'
  '.jpg'  = 'image/jpeg'
  '.svg'  = 'image/svg+xml'
  '.ico'  = 'image/x-icon'
  '.md'   = 'text/markdown; charset=utf-8'
  '.txt'  = 'text/plain; charset=utf-8'
}

try {
  while ($listener.IsListening) {
    $ctx = $listener.GetContext()
    $req = $ctx.Request
    $res = $ctx.Response
    $res.Headers.Add('Cache-Control', 'no-store')

    $rel = [Uri]::UnescapeDataString($req.Url.AbsolutePath).TrimStart('/')
    if ([string]::IsNullOrWhiteSpace($rel)) { $rel = '学无止境-AI面试陪练官.html' }

    $full = Join-Path $root $rel
    if (-not (Test-Path -LiteralPath $full -PathType Leaf)) {
      $res.StatusCode = 404
      $bytes = [Text.Encoding]::UTF8.GetBytes('404 Not Found')
      $res.ContentType = 'text/plain; charset=utf-8'
      $res.ContentLength64 = $bytes.Length
      $res.OutputStream.Write($bytes, 0, $bytes.Length)
      $res.OutputStream.Close()
      Write-Host "404  $rel" -ForegroundColor DarkYellow
      continue
    }

    $ext = [IO.Path]::GetExtension($full).ToLower()
    if ($types.ContainsKey($ext)) { $res.ContentType = $types[$ext] } else { $res.ContentType = 'application/octet-stream' }

    $bytes = [IO.File]::ReadAllBytes($full)
    $res.ContentLength64 = $bytes.Length
    $res.OutputStream.Write($bytes, 0, $bytes.Length)
    $res.OutputStream.Close()
    Write-Host "200  $rel"
  }
}
finally {
  $listener.Stop()
  $listener.Close()
}
