# Arquitetura de transcrição

## Escopo implementado

O primeiro fluxo de mídia do Vira aceita uma URL pública do YouTube e devolve uma transcrição segmentada. As conversões de arquivos existentes permanecem locais; somente YouTube → texto usa o servidor.

## Componentes

- `src/TranscriptionPanel.tsx`: entrada, idioma, estados, busca, cópia e downloads.
- `server/main.py`: API HTTP de criação e consulta de trabalhos.
- `server/jobs.py`: fila em memória com uma única execução pesada concorrente.
- `server/transcriber.py`: metadados, legendas e fallback por reconhecimento de áudio.
- `server/domain.py`: validação de URL, timestamps, TXT e SRT.

## Fluxo

1. O frontend valida a presença do link e envia URL e idioma.
2. A API valida HTTPS, host, porta e identificador do vídeo antes de criar o trabalho.
3. O serviço verifica duração e rejeita vídeos acima de 30 minutos.
4. Legendas manuais ou automáticas em JSON3 são priorizadas.
5. Sem legenda utilizável, somente o áudio é baixado e processado pelo `faster-whisper`.
6. O resultado fica em memória somente até ser entregue; trabalhos abandonados expiram em uma hora.
7. O diretório temporário é removido em `finally`, inclusive em falha.

## Operação e privacidade

- Concorrência pesada inicial: 1.
- CPU configurada: 2 núcleos; memória: 3 GB; temporários: `tmpfs` de 512 MB.
- O modelo `small` fica no volume `vira_models`; vídeo, áudio e texto não são gravados nesse volume.
- O access log da API é desativado para reduzir exposição de metadados.
- O texto da transcrição nunca deve entrar em logs ou analytics.
- Trabalhos concluídos são removidos após a primeira entrega. Trabalhos abandonados expiram em uma hora e são perdidos em reinício.

## Limitações do piloto

- Sem persistência, retomada após reinício, cancelamento ou múltiplas réplicas.
- A primeira transcrição sem legenda baixa o modelo e pode demorar mais.
- O suporte depende da acessibilidade pública do vídeo e das mudanças do YouTube.
- A publicação exige confirmar que a VPS possui pelo menos os recursos configurados.

## Validação

- Backend: `python -m unittest discover -s server -p "test_*.py"`
- Frontend: `npm test`
- Qualidade: `npm run lint`
- Produção: `npm run build`
- Containers: `docker compose -f infra/vps/compose.yml config`


## Verificação integrada local

Em 23/07/2026, as duas imagens foram construídas e o stack foi validado via proxy Nginx. Um vídeo público com legenda produziu 60 segmentos pelo método caption; uma segunda consulta ao mesmo trabalho retornou 404, confirmando o descarte após a entrega. Imagens observadas: frontend 74 MB e API 1,46 GB, antes do download do modelo small.
