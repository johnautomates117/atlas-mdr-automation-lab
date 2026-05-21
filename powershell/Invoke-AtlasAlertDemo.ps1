param(
    [string]$AtlasApiBaseUrl = "http://localhost:8000"
)

$Alert = @{
    source = "mock_edr"
    alert = @{
        alert_id = "A-PS-001"
        severity = "medium"
        hostname = $env:COMPUTERNAME
        username = $env:USERNAME
        process_name = "powershell.exe"
        command_line = "powershell.exe -NoP -W Hidden -enc SQBFAFgA..."
        timestamp = (Get-Date).ToUniversalTime().ToString("o")
    }
} | ConvertTo-Json -Depth 5

Invoke-RestMethod `
    -Uri "$AtlasApiBaseUrl/alerts/ingest" `
    -Method Post `
    -Body $Alert `
    -ContentType "application/json"

