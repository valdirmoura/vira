# Vira na VPS

O deploy usa dois containers privados:

- `vira`: Nginx com o build estático do Vite e proxy de `/api/`.
- `vira-transcription`: API Python com fila unitária, `yt-dlp`, FFmpeg e `faster-whisper`.

O gateway Caddy compartilhado continua responsável pelo HTTPS e deve encaminhar `vira.anmaru.com` para `vira:80` na rede externa `vps_public`. A API não participa dessa rede e só pode ser acessada pelo frontend na rede interna.

## Pré-requisitos

- Docker Compose com suporte a `mem_limit` e `cpus`.
- Pelo menos 3 GB de memória e 2 CPUs disponíveis para o container de transcrição.
- Build frontend atualizado em `dist`.

## Validação e inicialização

```powershell
npm run build
docker compose -f infra/vps/compose.yml config
docker compose -f infra/vps/compose.yml up -d --build
```

Na primeira transcrição por áudio, o modelo `small` é baixado para o volume `vira_models`. Esse volume contém somente o modelo. Os arquivos temporários de mídia ficam em `tmpfs` e são apagados ao fim de cada trabalho.

Antes da publicação, confirme a capacidade real da VPS e faça um teste com um vídeo público com legenda e outro sem legenda.

## Capacidade auditada da VPS

Auditoria somente de leitura em 24/07/2026: host ARM64 com 2 CPUs, 11 GiB de RAM, aproximadamente 9,8 GiB disponíveis, 27 GB livres em disco e carga inferior a 0,20. O serviço de transcrição fica limitado a 1,5 CPU e 3 GiB para preservar capacidade dos demais stacks. A imagem precisa ser construída nativamente na VPS; o primeiro fallback de áudio também baixará o modelo `small` para o volume persistente.

## Deploy com backup e rollback

O script `scripts/vps/deploy-transcription.ps1` valida o build local, cria uma cópia do stack remoto, envia somente os artefatos necessários, reconstrói os containers e verifica `https://vira.anmaru.com/api/health`. Falhas de build ou healthcheck restauram automaticamente o stack anterior.

```powershell
.\scripts\vps\deploy-transcription.ps1 -KeyPath "C:\caminho\para\chave.key"
```
