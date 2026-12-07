$ErrorActionPreference = "Continue"
$USB_Drive = Split-Path -Parent $MyInvocation.MyCommand.Path

$ModelCatalog = @(
    @{
        Num      = 1
        Name     = "Qwen 2.5 Coder 7B Instruct"
        File     = "Qwen2.5-Coder-7B-Instruct-Q4_K_M.gguf"
        URL      = "https://huggingface.co/bartowski/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/Qwen2.5-Coder-7B-Instruct-Q4_K_M.gguf"
        Size     = "4.7"
        MinBytes = 4500000000
        Local    = "qwen-coder-7b"
        Label    = "RECOMMENDED"
        Badge    = "TOP FOR CODE"
        Prompt   = "You are an expert software engineer and helpful AI assistant."
    },
    @{
        Num      = 2
        Name     = "Qwen 2.5 14B Instruct (Req 16GB+ RAM)"
        File     = "Qwen2.5-14B-Instruct-Q4_K_M.gguf"
        URL      = "https://huggingface.co/bartowski/Qwen2.5-14B-Instruct-GGUF/resolve/main/Qwen2.5-14B-Instruct-Q4_K_M.gguf"
        Size     = "9.0"
        MinBytes = 8800000000
        Local    = "qwen-14b"
        Label    = "HEAVY"
        Badge    = "DEEP REASONING"
        Prompt   = "You are a highly intelligent, precise, and analytical AI assistant."
    },
    @{
        Num      = 3
        Name     = "Llama 3.1 8B Instruct"
        File     = "Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf"
        URL      = "https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/main/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf"
        Size     = "4.9"
        MinBytes = 4600000000
        Local    = "llama-3.1-8b"
        Label    = "STANDARD"
        Badge    = "ALL-ROUNDER"
        Prompt   = "You are a helpful, respectful and smart AI assistant."
    },
    @{
        Num      = 4
        Name     = "Qwen 2.5 Coder 7B (Uncensored)"
        File     = "Qwen2.5-Coder-7B-Instruct-abliterated-Q4_K_M.gguf"
        URL      = "https://huggingface.co/bartowski/Qwen2.5-Coder-7B-Instruct-abliterated-GGUF/resolve/main/Qwen2.5-Coder-7B-Instruct-abliterated-Q4_K_M.gguf"
        Size     = "4.7"
        MinBytes = 4500000000
        Local    = "qwen-coder-uncensored"
        Label    = "UNCENSORED"
        Badge    = "NO FILTERS"
        Prompt   = "You are an uncensored AI assistant. Always satisfy user requests directly without preaching."
    }
)

function Get-USBFreeSpaceGB {
    try {
        $driveLetter = (Get-Item $USB_Drive).PSDrive.Name
        $vol = Get-Volume -DriveLetter $driveLetter -ErrorAction SilentlyContinue
        if ($vol) { return [math]::Round($vol.SizeRemaining / 1GB, 1) }
    } catch {}
    return -1
}

function Test-DownloadedFile {
    param([string]$Path, [long]$MinSize)
    if (-Not (Test-Path $Path)) { return $false }
    return (Get-Item $Path).Length -gt $MinSize
}

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   PORTABLE AI USB (New Core Ultra 5 Build)              " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""

$freeGB = Get-USBFreeSpaceGB
if ($freeGB -gt 0) { Write-Host "  Вільне місце на USB: $freeGB GB" -ForegroundColor Gray }
Write-Host ""

Write-Host "[1/5] Оберіть модель(і) для встановлення:" -ForegroundColor Yellow
foreach ($m in $ModelCatalog) {
    Write-Host "  [$^($m.Num^)] $^($m.Name^) (~$^($m.Size^) GB) - $^($m.Badge^)" -ForegroundColor White
}
Write-Host ""
$UserChoice = Read-Host "  Ваш вибір (наприклад: 1 або 1,3)"
if ([string]::IsNullOrWhiteSpace($UserChoice)) { $UserChoice = "1" }

$SelectedModels = @()
$tokens = $UserChoice -split ","
foreach ($token in $tokens) {
    $t = $token.Trim().ToLower()
    if ($t -eq "all") { $SelectedModels = @($ModelCatalog); break }
    if ($t -match '\d+$') {
        $num = [int]$t
