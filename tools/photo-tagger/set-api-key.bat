@echo off
rem Saves your Anthropic API key for your Windows user (as ANTHROPIC_API_KEY), so the photo tagger's
rem Translate buttons can use it. The key is typed hidden and is never written into the repository.
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$s = Read-Host -AsSecureString 'Paste your Anthropic API key (it will not show) and press Enter';" ^
  "$k = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)).Trim();" ^
  "if (-not $k.StartsWith('sk-ant-')) { Write-Host 'That does not look like an Anthropic API key (it should start with sk-ant-). Nothing was saved.' -ForegroundColor Yellow; exit 1 }" ^
  "[Environment]::SetEnvironmentVariable('ANTHROPIC_API_KEY', $k, 'User');" ^
  "Write-Host ('Saved. Key ends in ...' + $k.Substring($k.Length - 4) + '. The Translate buttons work now (reload the tagger page).') -ForegroundColor Green"
pause
