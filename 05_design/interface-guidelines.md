# Interface Guidelines — Data Converter Online

Status: padrão inicial de interface baseado no MVP 0.1.

Este documento traduz `brand-guidelines.md` em regras para telas, componentes e estados. A marca define identidade; este guia define comportamento e consistência de produto.

## Princípios

- **Local por padrão:** deixe claro quando o processamento ocorre no navegador.
- **Prévia antes da exportação:** o usuário deve enxergar a estrutura antes de baixar.
- **Perdas explícitas:** achatamento, serialização e coerções precisam gerar avisos compreensíveis.
- **Uma decisão principal por etapa:** upload, seleção, revisão e download devem ter ações dominantes distintas.
- **Progressão sem surpresa:** cada etapa explica o que aconteceu e o que virá depois.
- **Mobile-first:** upload, mensagens e ações essenciais devem funcionar em telas pequenas.
- **Acessibilidade estrutural:** semântica, teclado, contraste e foco fazem parte do componente.

## Arquitetura de tokens

Use três níveis:

1. **Primitivos:** valores brutos de cor, espaço, tipo e movimento.
2. **Semânticos:** fundo, texto, borda, ação, foco e feedback.
3. **Componente:** upload, botão, tabela, aviso, seletor e painel de resultado.

Os nomes atuais do CSS (`--ink`, `--paper`, `--green`) são válidos no MVP, mas novos componentes devem preferir tokens semânticos. A migração pode ser gradual, sem alterar a aparência aprovada.

## Tokens recomendados

```css
:root {
  color-scheme: light;

  --color-bg-page: #f4f0e6;
  --color-bg-surface: #fbf9f3;
  --color-bg-subtle: #f2efe7;
  --color-bg-success: #e8efe8;
  --color-bg-warning: #fff1d8;
  --color-bg-error: #f8ded6;

  --color-text-primary: #191a17;
  --color-text-secondary: #65665f;
  --color-text-inverse: #ffffff;
  --color-text-success: #143f32;
  --color-text-warning: #583414;
  --color-text-error: #7b2516;

  --color-action-primary: #1d5f4a;
  --color-action-primary-strong: #143f32;
  --color-accent-attention: #e85d2a;
  --color-border-primary: #191a17;
  --color-border-secondary: #bbb7aa;
  --color-focus: #1d5f4a;

  --font-family-body: "Aptos", "Segoe UI", sans-serif;
  --font-family-display: Georgia, "Times New Roman", serif;
  --font-family-mono: "Cascadia Mono", "IBM Plex Mono", Consolas, monospace;

  --font-size-xs: 0.75rem;
  --font-size-sm: 0.875rem;
  --font-size-base: 1rem;
  --font-size-md: 1.125rem;
  --font-size-lg: 1.35rem;
  --font-size-xl: 1.7rem;
  --font-size-2xl: 2.4rem;
  --font-size-display: clamp(3rem, 7vw, 6.6rem);

  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-5: 1.5rem;
  --space-6: 2rem;
  --space-7: 3rem;
  --space-8: 4rem;
  --space-9: 6rem;

  --radius-control: 0;
  --radius-pill: 999px;
  --shadow-action: 4px 4px 0 #143f32;
  --shadow-panel: 10px 10px 0 #143f32;
  --focus-ring: 0 0 0 3px #f4f0e6, 0 0 0 6px #1d5f4a;

  --duration-fast: 120ms;
  --duration-normal: 180ms;
  --easing-default: ease;

  --content-max: 1180px;
  --breakpoint-mobile: 720px;
}
```

## Tema escuro preparado, não implementado

O MVP usa somente tema claro. Se o tema escuro for priorizado, ele deve preservar a sensação quente e editorial, não apenas inverter cores.

```css
[data-theme="dark"] {
  color-scheme: dark;
  --color-bg-page: #171c19;
  --color-bg-surface: #202822;
  --color-bg-subtle: #293129;
  --color-text-primary: #f4f0e6;
  --color-text-secondary: #c6c2b7;
  --color-action-primary: #78b89f;
  --color-action-primary-strong: #a3d4c0;
  --color-border-primary: #f4f0e6;
  --color-border-secondary: #6f756e;
  --color-focus: #78b89f;
  --shadow-action: 4px 4px 0 #0d110f;
  --shadow-panel: 10px 10px 0 #0d110f;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    /* Aplicar os mesmos overrides somente quando o tema escuro existir no produto. */
  }
}
```

Não ativar automaticamente esse tema antes de validar todos os componentes e estados.

## Estrutura de página

- Largura máxima: `1180px`.
- Margem lateral mínima: `16px` por lado.
- O header apresenta produto à esquerda e garantia de privacidade à direita.
- Seções editoriais podem usar duas colunas no desktop e uma coluna abaixo de `720px`.
- Ferramentas e tabelas podem ocupar a largura total disponível dentro do limite da página.
- O fundo quadriculado é identidade de suporte; mantenha opacidade baixa.

## Tipografia de interface

- H1 editorial: Georgia, peso regular, entrelinha compacta.
- H2 de ferramenta: Aptos, peso forte e tracking negativo discreto.
- Corpo: Aptos, mínimo recomendado de `16px` em textos principais.
- Labels e status: fonte mono, caixa alta e tracking positivo.
- Dados tabulares: corpo compacto; cabeçalho em mono.
- Linhas de leitura longa devem ficar entre aproximadamente `60ch` e `75ch`.

## Componentes

### Header

- Monograma e nome do produto formam um único link para o início.
- A garantia de processamento local deve permanecer visível no fluxo de entrada.
- Em mobile, os elementos podem empilhar sem esconder a garantia de privacidade.

### Área de upload

- Deve aceitar seletor e arrastar e soltar.
- Toda a região precisa reagir visualmente durante o arraste.
- Informe formato aceito, limite e processamento local antes da seleção.
- O botão `Escolher arquivo` é a ação primária.
- Dados de exemplo são ação terciária e não devem competir com o upload.
- Erro de arquivo deve aparecer junto à área e explicar como corrigir.

### Botão primário

- Fundo verde utilitário, texto branco e sombra sólida verde profunda.
- Altura mínima de `48px`.
- Hover desloca botão e reduz a sombra, simulando pressão.
- Foco deve ser claramente visível sem depender do hover.
- Um grupo visual deve ter apenas uma ação primária.

### Botão secundário

- Fundo transparente, texto e borda em tinta.
- Altura mínima de `44px`.
- Use para trocar arquivo, voltar ou ajustar configuração.

### Ação textual

- Use para exemplos, ajuda e ações de baixa prioridade.
- Deve manter alvo mínimo de `44px`, mesmo quando visualmente parecer um link.

### Status

- Use texto curto, fonte mono e borda visível.
- Estado nunca depende somente de cor.
- `FUNCIONAL` descreve o estágio atual; produtos futuros devem preferir estados canônicos como `Pronto`, `Processando` e `Erro` quando representarem operação.

### Avisos

- Aparecem antes da ação de download.
- Explicam transformação ou possível perda em linguagem comum.
- Alertas não bloqueantes usam fundo quente e borda âmbar.
- Erros bloqueantes explicam o problema e a ação de recuperação.
- Não use modal para avisos que cabem no fluxo.

### Seletor de coleção

- Label acima do campo.
- Altura mínima de `44px`.
- Opções mostram caminho e quantidade de registros.
- A troca de coleção atualiza prévia, contagem e avisos antes do download.

### Tabela de prévia

- Exibe amostra limitada, nunca sugere que linhas não mostradas foram descartadas.
- Cabeçalho permanece visível durante rolagem vertical.
- Células longas usam truncamento visual, preservando o conteúdo exportado.
- Rolagem horizontal deve ser possível pelo teclado e por toque.
- Linhas alternadas podem usar variação sutil do papel.
- Em mobile, priorize rolagem horizontal; uma futura visão em cards exige teste com dados reais.

### Download

- Só fica disponível depois de uma conversão válida.
- Nome do formato deve aparecer no rótulo, como `Baixar CSV`.
- Avisos relevantes permanecem visíveis antes da ação.
- O arquivo original nunca deve ser alterado.

## Estados obrigatórios

- **Inicial:** instrução, formato aceito, limite e ação de upload.
- **Arrastando:** destaque da área de destino.
- **Lendo:** indicador de processamento para arquivos que não terminem imediatamente.
- **Inválido:** motivo e correção esperada.
- **Vazio:** explicar que não foi encontrada coleção utilizável.
- **Pronto:** nome, linhas, colunas, coleção e prévia.
- **Com avisos:** consequências mostradas antes do download.
- **Download concluído:** confirmação discreta recomendada para evolução.
- **Memória insuficiente:** mensagem específica e orientação para tentar arquivo menor.

## Responsividade

- Breakpoint principal atual: `720px`.
- Abaixo dele, header, seções editoriais, resumo do resultado e rodapé empilham.
- Botões essenciais devem permanecer fáceis de tocar; em celulares estreitos podem ocupar a largura disponível.
- A sombra do painel reduz de `10px` para `6px` em telas pequenas.
- Não dependa de hover para descobrir ações ou conteúdo.
- Validar larguras de `320px`, `375px`, `720px`, `1024px` e `1440px`.

## Acessibilidade

- Fluxos principais devem mirar WCAG 2.2 AA.
- Controles devem ter nome acessível e foco visível.
- Alvo de toque prático: pelo menos `44px` para ações principais.
- Texto normal: contraste mínimo de `4.5:1`; texto grande: `3:1`.
- A tabela deve ter cabeçalhos semânticos e região rolável identificada.
- Mensagens de erro usam `role="alert"`; atualizações não críticas podem usar `aria-live="polite"`.
- Respeite `prefers-reduced-motion`.
- Não use cor como único indicador de sucesso, alerta ou erro.

## Movimento

- Use transições entre `120ms` e `180ms` para hover, foco e arraste.
- Movimento deve confirmar uma interação, nunca atrasar a conversão.
- Desative animações e reduza transições quando o usuário preferir menos movimento.
- Evite loaders contínuos se uma mensagem de progresso determinada for possível.

## Escrita de interface

- Botões começam com verbo: `Escolher`, `Trocar`, `Baixar`.
- Mensagens informam o que ocorreu e o que fazer.
- Explique termos como `coleção`, `objeto aninhado` e `serialização` quando aparecerem para público geral.
- Use `arquivo`, `linhas`, `colunas` e `formato` de maneira consistente.
- Não descreva conversão parcial como sucesso completo.

## Checklist de interface

- Existe uma ação principal clara na etapa atual?
- O usuário sabe se o arquivo sai ou não do navegador?
- Formato e limite aparecem antes do upload?
- A coleção selecionada está explícita?
- A prévia representa corretamente o conteúdo exportado?
- Perdas e coerções aparecem antes do download?
- Erros orientam recuperação?
- Teclado, foco e rolagem funcionam?
- A tela continua utilizável a partir de `320px`?
- Valores visuais novos foram adicionados como tokens?
- Tema escuro continua desativado até validação completa?

