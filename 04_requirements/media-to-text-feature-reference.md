# Referência de feature — mídia para texto

## Status e finalidade

Documento de referência para incorporar transcrição de vídeo e áudio ao **Vira**. A primeira entrega será **vídeo do YouTube para texto**. A estrutura deverá permitir outras entradas de mídia no futuro sem apresentar funcionalidades ainda inexistentes como se estivessem disponíveis.

Esta feature amplia o Vira de conversões locais entre arquivos para uma arquitetura híbrida: conversões simples continuam no navegador; operações que dependem de acesso externo ou processamento pesado podem usar o servidor, sempre com aviso explícito.

## Enquadramento do produto

- **Marca:** Vira.
- **Capacidade:** transformar dados e mídias entre formatos úteis.
- **Primeiro conversor de mídia:** vídeo do YouTube → transcrição em texto.
- **Direção futura:** vídeo/áudio → texto e, somente após validação própria, outras conversões entre texto, imagem, áudio e vídeo.
- **Princípio de comunicação:** divulgar cada conversão pelo resultado entregue, sem usar “media-to-media” como promessa genérica na interface pública.

## Escopo do primeiro incremento

### Entrada

- URL pública e válida de um vídeo do YouTube.
- Seleção de idioma: detecção automática, português, inglês ou espanhol.
- Identificação clara de que essa operação usa processamento no servidor.

### Processamento

1. Validar a URL e confirmar que pertence a um domínio aceito do YouTube.
2. Procurar legendas manuais ou automáticas disponíveis para o vídeo.
3. Quando não houver legenda utilizável, extrair apenas o áudio necessário e transcrevê-lo com reconhecimento de fala.
4. Normalizar o resultado em trechos com tempo inicial e texto.
5. Apagar arquivos temporários ao final do processamento, inclusive quando ocorrer erro.

### Resultado

- Título, canal, duração e método utilizado: legenda ou reconhecimento de áudio.
- Texto segmentado com timestamps vinculados ao ponto correspondente do vídeo.
- Busca dentro da transcrição.
- Cópia do texto completo.
- Download em TXT e SRT.
- Mensagem acionável quando o vídeo não puder ser acessado ou não produzir texto reconhecível.

## Integração com a experiência do Vira

- Manter o fluxo único de origem → destino já usado pelo conversor.
- Adicionar **Vídeo do YouTube** como origem e **Texto / transcrição** como destino compatível.
- Trocar a entrada de arquivo pelo campo de URL somente quando essa origem estiver selecionada.
- Manter as conversões atuais no navegador sem alterar seu comportamento.
- Exibir antes da ação: **“Esta conversão é processada no servidor. O conteúdo temporário é apagado ao concluir.”**
- Não afirmar globalmente que todos os dados permanecem no navegador. A comunicação deve distinguir:
  - **Conversão local:** o arquivo não sai do navegador.
  - **Conversão no servidor:** a interface informa envio, finalidade e descarte antes do processamento.

## Requisitos funcionais

- **RF-MT-01:** aceitar somente URLs de hosts do YouTube previstos em lista explícita.
- **RF-MT-02:** permitir seleção de idioma ou detecção automática.
- **RF-MT-03:** priorizar legendas disponíveis antes do reconhecimento de áudio.
- **RF-MT-04:** gerar texto com timestamps preservados.
- **RF-MT-05:** permitir copiar, buscar e baixar a transcrição em TXT e SRT.
- **RF-MT-06:** informar a etapa atual sem prometer tempo exato de conclusão.
- **RF-MT-07:** diferenciar erros de URL, acesso ao vídeo, ausência de fala, limite e falha interna.
- **RF-MT-08:** não contabilizar como concluída uma transcrição que falhar.
- **RF-MT-09:** não armazenar o vídeo, o áudio ou a transcrição por padrão após a resposta.

## Requisitos não funcionais

- **RNF-MT-01 — privacidade:** usar diretório temporário isolado por processamento e removê-lo em bloco de finalização.
- **RNF-MT-02 — logs:** registrar apenas metadados operacionais necessários, nunca o texto transcrito nem o conteúdo da mídia.
- **RNF-MT-03 — segurança:** validar hosts, limitar duração/tamanho, aplicar timeout e impedir que a URL seja usada para acessar destinos internos do servidor.
- **RNF-MT-04 — capacidade:** executar processamento pesado fora do ciclo principal da interface e limitar concorrência conforme os recursos disponíveis.
- **RNF-MT-05 — acessibilidade:** estados de carregamento, sucesso e erro devem ser anunciados por tecnologias assistivas.
- **RNF-MT-06 — transparência:** mostrar quando a origem foi legenda e quando foi reconhecimento de áudio.
- **RNF-MT-07 — uso legítimo:** orientar o usuário a processar apenas conteúdo ao qual tenha acesso legítimo e a respeitar direitos e termos aplicáveis.

## Fluxo de dados

1. O frontend envia URL e idioma ao endpoint de transcrição.
2. O servidor valida origem, limites e disponibilidade de processamento.
3. O servidor tenta obter legendas; se necessário, usa áudio temporário e reconhecimento de fala.
4. O servidor devolve metadados e segmentos normalizados.
5. O frontend mantém o resultado apenas durante a sessão ou no armazenamento local, conforme política explícita.
6. O servidor remove os artefatos temporários e não persiste a transcrição por padrão.

## Tratamento de erros

| Situação | Resposta esperada |
| --- | --- |
| URL ausente ou inválida | Solicitar um link válido do YouTube. |
| Vídeo privado, removido ou bloqueado | Informar que o vídeo não pôde ser acessado. |
| Sem legendas e sem áudio processável | Informar que não foi possível produzir uma transcrição. |
| Duração ou tamanho acima do limite | Exibir o limite antes de sugerir nova tentativa. |
| Serviço ocupado | Informar indisponibilidade temporária sem perder a entrada do usuário. |
| Falha inesperada | Encerrar o processamento, apagar temporários e oferecer nova tentativa. |

## Critérios de aceite

- Um link público do YouTube com legenda gera transcrição com timestamps sem baixar o áudio.
- Um link público sem legenda usa reconhecimento de áudio e identifica esse método no resultado.
- TXT e SRT baixados abrem corretamente e mantêm a ordem dos trechos.
- URL fora dos hosts permitidos é rejeitada antes de qualquer acesso externo.
- Falhas não deixam arquivos temporários nem são apresentadas como conversões concluídas.
- A interface informa o processamento no servidor antes do envio.
- As conversões locais existentes continuam funcionando e permanecem identificadas como locais.
- Testes automatizados cobrem validação de URL, normalização de timestamps, fallback, limpeza e respostas de erro.

## Fora do primeiro incremento

- Upload direto de vídeo ou áudio.
- Transcrição em lote.
- Tradução, resumo, identificação de falantes ou edição colaborativa.
- Texto → vídeo, áudio → vídeo, imagem → áudio ou geração de mídia por IA.
- Cobrança, assinatura ou definição definitiva de cotas.
- Armazenamento de biblioteca ou histórico de transcrições no servidor.

## Evolução para outras conversões de mídia

Cada nova direção deverá ter especificação, riscos e critérios de aceite próprios. A sequência recomendada é:

1. YouTube → texto.
2. Upload de áudio/vídeo → texto.
3. Exportações e tratamentos derivados da transcrição.
4. Outras conversões de mídia somente após validação de demanda, custo, direitos, segurança e qualidade.

Essa progressão mantém o Vira simples no primeiro acesso e evita que uma visão ampla de “media-to-media” transforme a interface em um catálogo de ferramentas desconectadas.
