[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [string]$KeyPath,
  [string]$HostName = '147.15.78.16',
  [string]$UserName = 'ubuntu',
  [string]$RemoteRoot = '/home/ubuntu/apps/vira'
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$required = @(
  'dist\index.html',
  'server\main.py',
  'infra\vps\compose.yml',
  'infra\vps\Dockerfile',
  'infra\vps\Dockerfile.api',
  'infra\vps\nginx.conf'
)

foreach ($relativePath in $required) {
  if (-not (Test-Path (Join-Path $projectRoot $relativePath))) {
    throw "Artefato obrigatório ausente: $relativePath"
  }
}
if (-not (Test-Path -LiteralPath $KeyPath)) { throw 'Chave SSH não encontrada.' }

$target = "$UserName@$HostName"
$ssh = @('-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15', '-i', $KeyPath)
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backup = "/home/$UserName/apps/vira-backup-$stamp"
$rollback = "cd '$RemoteRoot' && docker compose -f infra/vps/compose.yml down || true; cd '$backup' && docker compose -p vira up -d --build"

Write-Host '1/5 — Validando o build local'
Push-Location $projectRoot
try {
  npm run build
  docker compose -f infra/vps/compose.yml config --quiet
} finally {
  Pop-Location
}

Write-Host "2/5 — Criando backup remoto em $backup"
& ssh @ssh $target "cp -a '$RemoteRoot' '$backup' && mkdir -p '$RemoteRoot/server' '$RemoteRoot/infra/vps'"
if ($LASTEXITCODE -ne 0) { throw 'Não foi possível criar o backup remoto.' }

Write-Host '3/5 — Enviando build, servidor e infraestrutura'
& scp @ssh -r (Join-Path $projectRoot 'dist') (Join-Path $projectRoot 'server') "$target`:$RemoteRoot/"
if ($LASTEXITCODE -ne 0) { throw 'Falha ao enviar aplicação e servidor.' }
& scp @ssh -r (Join-Path $projectRoot 'infra\vps') "$target`:$RemoteRoot/infra/"
if ($LASTEXITCODE -ne 0) { throw 'Falha ao enviar infraestrutura.' }
& scp @ssh (Join-Path $projectRoot '.dockerignore') "$target`:$RemoteRoot/.dockerignore"
if ($LASTEXITCODE -ne 0) { throw 'Falha ao enviar .dockerignore.' }

Write-Host '4/5 — Construindo e iniciando o stack'
$deploy = "cd '$RemoteRoot' && docker compose -f infra/vps/compose.yml config --quiet && docker compose -f infra/vps/compose.yml up -d --build"
& ssh @ssh $target $deploy
if ($LASTEXITCODE -ne 0) {
  Write-Warning 'Deploy falhou. Restaurando o stack anterior.'
  & ssh @ssh $target $rollback
  throw 'Deploy revertido para o backup.'
}

Write-Host '5/5 — Validando saúde e rota pública'
$verify = @'
for i in $(seq 1 30); do status=$(docker inspect --format='{{.State.Health.Status}}' vira-transcription 2>/dev/null || true); [ x$status = xhealthy ] && break; sleep 2; done; [ x$status = xhealthy ] && curl -fsS https://vira.anmaru.com/api/health
'@
& ssh @ssh $target $verify
if ($LASTEXITCODE -ne 0) {
  & ssh @ssh $target "cd '$RemoteRoot' && docker compose -f infra/vps/compose.yml logs --no-color --tail 100"
  Write-Warning 'Validação falhou. Restaurando o stack anterior.'
  & ssh @ssh $target $rollback
  throw "Validação falhou e o deploy foi revertido. Backup: $backup"
}

Write-Host "Deploy validado. Backup preservado em $backup"
