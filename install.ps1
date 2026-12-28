# Bộ cài 1 lệnh cho Content Creator (Windows PowerShell)
# 1) Kiểm tra Node >= 18, thiếu thì tự cài Node LTS bằng winget
# 2) Chạy install.mjs (tự cài Python/Git nếu thiếu, tìm bộ Edit, nối skill, kiểm tra lại)
param(
  [Parameter(ValueFromRemainingArguments = $true)]
  [string[]]$ForwardArgs
)
$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function Get-NodeMajor {
  try {
    $v = (& node -v) 2>$null
    if ($v -match '^v(\d+)') { return [int]$Matches[1] }
  } catch {}
  return 0
}

function Update-SessionPath {
  $machine = [Environment]::GetEnvironmentVariable('Path', 'Machine')
  $user = [Environment]::GetEnvironmentVariable('Path', 'User')
  $env:Path = "$machine;$user"
}

$major = Get-NodeMajor
if ($major -lt 18) {
  Write-Host "[bootstrap] Chưa có Node.js >= 18 (hiện: $major) — đang cài Node LTS..."
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    winget install -e --id OpenJS.NodeJS.LTS --source winget --accept-package-agreements --accept-source-agreements
    Update-SessionPath
    $nodeDir = Join-Path $env:ProgramFiles 'nodejs'
    if ((Test-Path (Join-Path $nodeDir 'node.exe')) -and ($env:Path -notlike "*$nodeDir*")) { $env:Path = "$nodeDir;$env:Path" }
  } else {
    Write-Host "[bootstrap] Không có winget. Hãy cài Node LTS tại https://nodejs.org rồi chạy lại install.cmd"
    Write-Host "KẾT QUẢ: CẦN XỬ LÝ: chưa có Node.js, làm theo dòng [bootstrap] ở trên."
    exit 1
  }
  $major = Get-NodeMajor
  if ($major -lt 18) {
    Write-Host "[bootstrap] Cài Node xong nhưng terminal chưa nhận PATH. Mở terminal mới rồi chạy lại install.cmd"
    Write-Host "KẾT QUẢ: CẦN XỬ LÝ: chưa có Node.js, làm theo dòng [bootstrap] ở trên."
    exit 1
  }
}
Write-Host "[bootstrap] Node v$major OK — chạy install.mjs..."
# Kiểu tham số cũ (-Offline, -Platform, -Workspace) vẫn dùng được: đổi sang --offline, --platform, --workspace
$NodeArgs = @($ForwardArgs | Where-Object { $_ } | ForEach-Object { if ($_ -match '^-[A-Za-z]+$') { "-$($_.ToLower())" } else { $_ } })
$Entry = if ($env:SUITE_ENTRY -eq "setup") { "scripts\setup.mjs" } else { "install.mjs" }
node (Join-Path $ScriptDir $Entry) @NodeArgs
exit $LASTEXITCODE
