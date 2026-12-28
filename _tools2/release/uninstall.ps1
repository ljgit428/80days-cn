# 80 Days 汉化补丁卸载（Steam 版）：从 80 Days_Data\_cn_backup 恢复原版，删除汉化自带的文件
param([string]$Game, [switch]$NoPause)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$F = Join-Path $here 'files'
Write-Host '==== 80 Days 汉化补丁（Steam 版）卸载（恢复英文原版） ====' -ForegroundColor Cyan
if (-not $Game) {
    $cands = @(
        'C:\Program Files (x86)\Steam\steamapps\common\80 Days',
        'D:\Program Files (x86)\Steam\steamapps\common\80 Days',
        'D:\SteamLibrary\steamapps\common\80 Days',
        'E:\SteamLibrary\steamapps\common\80 Days',
        'C:\GOG Games\80 Days',
        'D:\GOG Games\80 Days',
        'C:\Program Files (x86)\GOG Galaxy\Games\80 Days'
    )
    try {
        $steamPath = (Get-ItemProperty -Path 'HKCU:\Software\Valve\Steam' -Name 'SteamPath' -ErrorAction SilentlyContinue).SteamPath
        if ($steamPath) { $cands = @((Join-Path ($steamPath -replace '/', '\') 'steamapps\common\80 Days')) + $cands }
    } catch {}
    $Game = $cands[0]
    foreach ($c in $cands) { if (Test-Path (Join-Path $c '80 Days.exe')) { $Game = $c; break } }
    $in = Read-Host "游戏目录（直接回车使用 $Game）"
    if ($in) { $Game = $in.Trim('"') }
}
$bk = Join-Path $Game '80 Days_Data\_cn_backup'
if (-not (Test-Path $bk)) {
    Write-Host "没有找到备份 $bk；可在 Steam 右键游戏 -> 属性 -> 已安装文件 -> “验证游戏文件的完整性”恢复原版。" -ForegroundColor Red
    if (-not $NoPause) { Read-Host '按回车退出' }
    exit 1
}
Get-ChildItem -LiteralPath $bk -Recurse -File | ForEach-Object {
    $rel = $_.FullName.Substring($bk.Length + 1)
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $Game $rel) -Force
    Write-Host "已恢复：$rel"
}
$man = Join-Path $F 'manifest.txt'
if (Test-Path $man) {
    Get-Content $man -Encoding UTF8 | Where-Object { $_ -and -not $_.StartsWith('#') } | ForEach-Object {
        $a = $_ -split "`t"
        if ($a[1] -eq '-') {
            $p = Join-Path $Game $a[0]
            if (Test-Path -LiteralPath $p) { Remove-Item -LiteralPath $p -Force; Write-Host "已删除：$($a[0])" }
        }
    }
}
Get-ChildItem -LiteralPath $Game -Filter 'cn_prewarm_missing_*.txt' -File -ErrorAction SilentlyContinue | Remove-Item -Force
foreach ($n in @('cn_untranslated.txt')) { $p = Join-Path $Game $n; if (Test-Path $p) { Remove-Item $p -Force } }
Remove-Item -LiteralPath $bk -Recurse -Force
Write-Host '已恢复英文原版。' -ForegroundColor Green
if (-not $NoPause) { Read-Host '按回车退出' }
