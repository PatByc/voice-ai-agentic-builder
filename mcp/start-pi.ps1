$ErrorActionPreference = "Stop"

$created = @()
$pointers = @()
try {
    foreach ($name in @("VAPI_API_KEY", "LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET")) {
        if (-not (Test-Path "Env:$name")) {
            $secret = Read-Host $name -AsSecureString
            $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
            $value = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
            if (-not [string]::IsNullOrWhiteSpace($value)) {
                Set-Item "Env:$name" $value
                $created += $name
            }
            $pointers += $pointer
        }
    }
    pi mcp list
    if ($LASTEXITCODE -ne 0) { throw "MCP connection check failed." }
    pi
}
finally {
    foreach ($pointer in $pointers) {
        if ($pointer -ne [IntPtr]::Zero) { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer) }
    }
    foreach ($name in $created) { Remove-Item "Env:$name" -ErrorAction SilentlyContinue }
    Remove-Variable secret, value -ErrorAction SilentlyContinue
}
