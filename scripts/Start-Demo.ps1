param([switch]$NoBuild)
$ErrorActionPreference = 'Stop'
$repositoryPath = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repositoryPath
$demoEnvPath = Join-Path $repositoryPath '.env.demo'

function New-DemoSecret {
    $bytes = New-Object byte[] 32
    $generator = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $generator.GetBytes($bytes) } finally { $generator.Dispose() }
    return ([BitConverter]::ToString($bytes)).Replace('-', '').ToLowerInvariant()
}

if (-not (Test-Path -LiteralPath $demoEnvPath)) {
    $existingDemoVolume = & docker volume ls --filter 'name=^nexostock-demo_postgres-data$' --format '{{.Name}}'
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar Docker. Inicia Docker Desktop y vuelve a intentarlo.' }
    if ($existingDemoVolume) { throw 'Ya existe la base de demostración. Copia el archivo .env.demo de la carpeta donde la iniciaste antes de continuar.' }
    @(
        'PUBLIC_ORIGIN=http://127.0.0.1:8081'
        "POSTGRES_PASSWORD=$(New-DemoSecret)"
        "JWT_SECRET=$(New-DemoSecret)"
        "INTERNAL_API_KEY=$(New-DemoSecret)"
        'SUPER_ADMIN_EMAIL=superadmin@nexostock.local'
        'SUPER_ADMIN_PASSWORD=SuperAdmin123!'
        'REGISTRATION_ENABLED=true'
        'JWT_EXPIRES_IN=15m'
    ) | Set-Content -LiteralPath $demoEnvPath -Encoding ascii
}

$composeArgs = @('compose', '--env-file', $demoEnvPath, '-p', 'nexostock-demo', '-f', 'docker-compose.prod.yml', '-f', 'docker-compose.demo.yml')
if (-not $NoBuild) {
    foreach ($serviceName in @('auth-service','products-service','inventory-service','sales-service','reports-service','api-gateway','frontend')) {
        & docker @composeArgs build $serviceName
        if ($LASTEXITCODE -ne 0) { throw "No se pudo construir $serviceName" }
    }
}
& docker @composeArgs up -d --no-build --wait --wait-timeout 240
if ($LASTEXITCODE -ne 0) { throw 'La demostración no inició. Consulta los registros de Docker Compose.' }
Write-Output 'Demostración lista: http://127.0.0.1:8081 — elige un rol en el inicio de sesión.'
