# Decision Log

| Data | Decisão | Status | Racional |
| --- | --- | --- | --- |
| 2026-07-17 | Criar o produto como projeto independente, com planejamento dentro do repositório Anmaru e futura implementação em raiz própria. | aceita | Evita misturar documentação corporativa com código de uma aplicação específica. |
| 2026-07-17 | Adotar “Data Converter Online” como nome do produto. | aceita | Nome confirmado pelo responsável pelo projeto. |
| 2026-07-17 | Adotar “Seus dados, no formato que você precisa” como proposta central. | aceita | Expressa autonomia, portabilidade e utilidade sem limitar o produto a um par de formatos. |
| 2026-07-17 | Posicionar o produto como democratização de acesso à transformação de dados. | aceita | O caso real surgiu porque formatos adicionais dependiam de plano pago; a IA torna viável criar e compartilhar uma alternativa legítima. |
| 2026-07-17 | Priorizar JSON, CSV, XLSX e TSV no núcleo do MVP. | proposta | Cobrem o caso de origem e o maior conjunto inicial de usos tabulares. |
| 2026-07-17 | Tratar YAML, XML e NDJSON como complementares do MVP. | proposta | Ampliam utilidade sem começar por formatos binários ou de banco mais complexos. |
| 2026-07-17 | Incluir presets orientados a destinos, começando por Trello para Asana. | proposta | É a diferenciação mais forte frente a conversores puramente sintáticos. |
| 2026-07-17 | Priorizar processamento no navegador. | proposta | Reduz risco de privacidade e custo, sujeito a limites técnicos. |

## Decisões pendentes

- Domínio definitivo.
- Público de entrada: conversão genérica ou migração entre SaaS.
- Limites do plano gratuito.
- Modelo de monetização.
- Stack de implementação e hospedagem.
- Política exata de retenção para processamento no servidor.
- Presença ou ausência de contas no primeiro lançamento.

| 2026-07-23 | Adotar arquitetura híbrida para YouTube → texto, com legendas prioritárias, reconhecimento de áudio como fallback e descarte após entrega. | aceita | A conversão depende de acesso externo e processamento pesado; as conversões de arquivo existentes permanecem locais e a interface informa o modo antes da ação. |
