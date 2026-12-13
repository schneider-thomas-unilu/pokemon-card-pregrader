#Requires -Version 5.1

$ErrorActionPreference = 'Stop'

Push-Location -LiteralPath $PSScriptRoot
try {
    docker compose up --build --wait
    if ($LASTEXITCODE -ne 0) {
        throw 'Docker Compose could not start PokéView.'
    }

    $bindings = docker compose port frontend 80
    if ($LASTEXITCODE -ne 0) {
        throw 'Docker Compose could not report the published frontend port.'
    }
    $binding = [string]($bindings | Select-Object -First 1)
    $portMatch = [regex]::Match($binding, ':(\d+)$')
    if (-not $portMatch.Success) {
        throw 'The frontend has no published port.'
    }
    $port = $portMatch.Groups[1].Value
} finally {
    Pop-Location
}

Write-Output "PokéView on this PC: http://localhost:$port"

$phoneLinks = foreach ($adapter in [System.Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces()) {
    if ($adapter.OperationalStatus -ne 'Up' -or $adapter.NetworkInterfaceType -notin 'Ethernet', 'Wireless80211') {
        continue
    }

    $properties = $adapter.GetIPProperties()
    if ($properties.GatewayAddresses.Count -eq 0) {
        continue
    }

    foreach ($address in $properties.UnicastAddresses) {
        if ($address.Address.AddressFamily -eq 'InterNetwork') {
            "On your phone ($($adapter.Name)): http://$($address.Address):$port"
        }
    }
}

if ($phoneLinks) {
    $phoneLinks
    Write-Output 'Connect your phone to the same network as this PC.'
} else {
    Write-Output "Find your PC's IPv4 address with ipconfig and open http://<IPv4-address>:$port on your phone."
}
