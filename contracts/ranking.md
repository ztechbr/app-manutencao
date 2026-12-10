# Algoritmo de sugestões (contrato v1)

Proposta ADR-009 implementada de forma idêntica em Python (`backend/maximolock/domain/ranking.py`),
Kotlin (`mobile/domain/.../Ranking.kt`) e JavaScript do navegador (`backend/maximolock/web/static/ranking.js`).
Os vetores estão em `fixtures/ranking.json`. Pesos e limiares são propostas para calibração na PoC; não são
limiares homologados. O ranking ordena candidatos, nunca confirma um campo.

## Normalização

- `normText`: NFD, remove marcas combinantes, maiúsculas (Locale.ROOT), troca `.`/`,`/`;` por espaço,
  colapsa espaços e apara as pontas.
- `normTag`: apara e converte para maiúsculas. Não remove separadores internos.

## TAG (`kind = tag`)

1. Consulta vazia: nenhuma sugestão.
2. `c == q`: 1000.
3. Correção posicional (`fixTag`) de `q` igual a `c`: 900. Para comprimento 2 usa o padrão `LD`, 5 `LDLDD`,
   6 ou mais `LDLDDL` nas seis primeiras posições; demais comprimentos não são corrigidos.
   Dígito esperado: `O,Q,D→0`, `I,L→1`, `Z→2`, `S→5`, `G→6`, `B→8`. Letra esperada: `0→O`, `1→I`, `2→Z`,
   `5→S`, `6→G`, `8→B`.
4. `c` começa com `q` e `len(q) >= 2`: `800 - (len(c) - len(q))`.
5. Similaridade: distância OSA ponderada `d2` (inserção, remoção, transposição = 2; substituição = 2, ou 1
   para pares de confusão visual `O/0 Q/0 D/0 I/1 L/1 Z/2 S/5 G/6 B/8`). Com `m = max(len q, len c)`,
   aceitar se `10 * (2m - d2) >= 12m`; pontuação `(700 * (2m - d2)) // (2m)`.

## Pessoas (`kind = person`)

- Consulta só com dígitos: busca de matrícula. Quatro dígitos exatos: 1000. Prefixo com menos de quatro
  dígitos: `800 - (4 - len(q))`. Nenhum preenchimento de zeros.
- Texto: nome normalizado igual: 1000. Cada token da consulta é prefixo de um token distinto do nome, na
  ordem: `850 - 10 * (tokens_nome - tokens_consulta)`. Caso contrário, similaridade do passo 5 sem pares de
  confusão.

## Ordem e limite

Pontuação decrescente, depois rótulo normalizado crescente (código da TAG ou nome), depois `id`. Até três
sugestões iniciais (ADR-009). Homônimos aparecem com matrícula e departamento.
