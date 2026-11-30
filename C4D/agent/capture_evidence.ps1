# C4D 本地推理证据采集：设备信息 + 全屏截图
# 用法：
#   1) 先在控制台跑通 `python local_agent.py doctor` / `chat`，保留窗口在前台
#   2) 运行本脚本：.\capture_evidence.ps1 -Tag doctor
param(
    [string]$Tag = "run",
    [string]$OutDir = (Join-Path $PSScriptRoot "..\output_screenshots")
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

# 1) 设备信息落盘（文本证据，可与截图互证）
$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor
$gpus = Get-CimInstance Win32_VideoController
$memGB = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
$freeGB = [math]::Round($os.FreePhysicalMemory / 1MB, 1)

$info = [ordered]@{
    captured_at = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    os          = $os.Caption
    cpu         = $cpu.Name
    memory_gb   = $memGB
    free_memory_gb = $freeGB
    gpu         = ($gpus | ForEach-Object { $_.Name }) -join "; "
    ollama_model = $env:OLLAMA_MODEL
    ollama_host  = $env:OLLAMA_HOST
}

$infoPath = Join-Path $OutDir ("device_{0}.txt" -f $Tag)
$info.GetEnumerator() | ForEach-Object { "{0}: {1}" -f $_.Key, $_.Value } | Set-Content -Path $infoPath -Encoding UTF8

# 2) 全屏截图保存 PNG（系统级截屏，真实 UI 捕获）
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
$shotPath = Join-Path $OutDir ("{0}_{1}.png" -f $Tag, (Get-Date -Format "yyyyMMdd_HHmmss"))
$bmp.Save($shotPath, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()

Write-Output "device info: $infoPath"
Write-Output "screenshot : $shotPath"
