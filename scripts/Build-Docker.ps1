[CmdletBinding()]
param(
    [ValidateSet('auth-service', 'products-service', 'inventory-service', 'sales-service', 'reports-service', 'api-gateway', 'insights-service')]
    [string[]]$Services = @('auth-service', 'products-service', 'inventory-service', 'sales-service', 'reports-service', 'api-gateway', 'insights-service')
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$composeFile = Join-Path $repositoryRoot 'docker-compose.yml'

foreach ($service in $Services) {
    Write-Host "Construyendo $service..."
    & docker compose --project-directory $repositoryRoot -f $composeFile --progress plain build $service
    if ($LASTEXITCODE -ne 0) {
        throw "La construccion de $service fallo. Revisa la ultima etapa que aparece en el registro."
    }
}

Write-Host 'Imagenes locales listas. Para iniciar: docker compose up -d --no-build'
