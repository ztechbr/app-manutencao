---
name: "Maximo Lock — Design System"
description: "Sistema de design industrial sóbrio em verde floresta para registro documental de bloqueios elétricos, mecânicos e cartões FORCE."
---

## Overview

O **Maximo Lock** é uma aplicação industrial de uso diário para registro documental de bloqueios elétricos, bloqueios mecânicos e cartões FORCE. Sua estética é **corporativa, sóbria, limpa e de alto contraste**, centrada no verde floresta para transmitir rigor operacional e confiabilidade à Diretoria Industrial, eletricistas, operadores e solicitantes autorizados.

- **Diretriz fundamental:** Nenhum registro autoriza intervenção ou liberação física; o software não controla máquinas.
- **Acessibilidade e campo:** Alvos de toque mínimos de 48 px, botão primário de 56 px, contraste WCAG AA em todos os pares texto/superfície e nenhuma informação transmitida apenas por cor (sempre acompanhada de ícone, rótulo textual ou faixa lateral).
- **Restrições visuais:** Sem glassmorphism (`backdrop-blur`), sem gradientes, sem sombras pesadas ou marcas comerciais reais.

## Colors

A paleta combina uma base neutra fria esverdeada (`#F4F7F5` e `#FFFFFF`) com o verde floresta institucional (`#237A50` e `#164C37`). Os estados operacionais utilizam fundos suaves tintados com texto e faixa lateral de alto contraste.

```yaml
colors:
  primary: "#237A50"
  on-primary: "#FFFFFF"
  primary-dark: "#164C37"
  on-primary-dark: "#FFFFFF"
  primary-soft: "#DCEEE3"
  on-primary-soft: "#164C37"
  background: "#F4F7F5"
  on-background: "#172D24"
  surface: "#FFFFFF"
  on-surface: "#172D24"
  surface-subtle: "#EDF3EF"
  on-surface-subtle: "#172D24"
  text-secondary: "#52665B"
  border: "#CBD8D0"
  lock-active: "#B42318"
  on-lock-active: "#FFFFFF"
  lock-active-bg: "#FDE9E7"
  on-lock-active-bg: "#B42318"
  force-active: "#995600"
  on-force-active: "#FFFFFF"
  force-active-bg: "#FFF1D6"
  on-force-active-bg: "#995600"
  unlock-confirmed: "#52616B"
  on-unlock-confirmed: "#FFFFFF"
  unlock-confirmed-bg: "#EDF0F2"
  on-unlock-confirmed-bg: "#52616B"
  focus: "#1D4ED8"
```

## Typography

Toda a interface utiliza a família **Inter** (carregada via Google Fonts) com `tabular-nums` aplicado a matrículas, códigos de cartão, TAGs, contadores e horários. Os níveis acima de `32px` possuem variantes `-mobile` para telas de 390 px.

```yaml
typography:
  display-lg:
    fontFamily: "Inter"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Inter"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Inter"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Inter"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.1px
  title-md:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
```

## Layout & Spacing

A estrutura segue um **grid de 8 pontos** estrito, com passo mínimo de 4 px para microajustes internos. No mobile (`390x844`), a página usa layout fluido em coluna única com margem lateral de 16 px e alvos de toque mínimos de 48 px (56 px no botão primário). No desktop (`1440x900`), utiliza barra lateral fixa de 256 px com cabeçalho verde escuro (`#164C37`) de 64 px e área principal com preenchimento de 24 px a 32 px.

```yaml
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  2xl: 48px
  touch-min: 48px
  btn-primary: 56px
```

## Elevation & Depth

Superfície plana com **bordas nítidas de 1 px (`#CBD8D0`)** sobre o fundo `#F4F7F5`. Não utiliza sombras difusas, gradientes nem translucidez. Cartões e linhas de status ativo exibem uma **faixa lateral colorida de 4 px** associada ao seu estado (`#B42318` para bloqueio ativo, `#995600` para FORCE ativo, `#52616B` para desbloqueio confirmado). O foco de teclado utiliza anel nítido de 2 px na cor `#1D4ED8`.

## Shapes

Cantos arredondados padronizados em três degraus: **8 px** para botões, campos de entrada e badges; **12 px** para cartões compactos e painéis internos; **16 px** para contêineres principais e modais.

```yaml
rounded:
  DEFAULT: 8px
  md: 12px
  lg: 16px
  full: 9999px
```

## Motion & Micro-interaction

Transições curtas e funcionais apenas em `opacity`, `transform` e `color`. Nenhuma animação contínua ou decorativa.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

- **Idioma e tom:** Português brasileiro técnico, direto e objetivo, sem termos comerciais ou exageros.
- **Terminologia obrigatória:** Usar sempre `"Desbloqueio"`, `"Registrar Desbloqueio"`, `"Desbloqueio registrado"` (para o evento) e `"Desbloqueio confirmado"` (para o status após baixa central). **Nunca** usar `"Equipamento liberado"`, `"Sem risco"` ou `"OS aprovada"`.
- **Ordem de Serviço (OS):** Exibir sempre como `"Integração futura"` ou `"Referência não verificada"`.
- **Aviso de demonstração:** Exibir discretamente `"Demonstração — dados fictícios"` em todas as vistas.
- **Datas e números:** Formato `DD/MM/AAAA HH:MM` ou `DD/MM HH:MM` com `tabular-nums`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
