# PoC de OCR com ficha modelo (ADR-020)

Prova de conceito do reconhecimento da ficha preenchida à mão, decidida em 10/12/2026 como emenda do [ADR-020](../adr/ADR-020.md). Usa dados sintéticos e fichas preenchidas por voluntários autorizados. Não autoriza uso industrial.

## O que é fixo e o que pode mudar

- **Fixo: o conjunto de campos** (`fieldSet` v1 em [`contracts/ficha-layout.json`](../../contracts/ficha-layout.json)). São 13 campos em português, listados abaixo.
- **Pode mudar: o layout.** Posições, tamanhos, papel, quantidade de quadrados e título podem ser alterados depois, **desde que o novo layout contenha exatamente os mesmos campos**. Cada layout tem um código impresso (ex.: `ML-ELE-L1`) e fica registrado no mesmo JSON. Nenhum código do reconhecimento muda ao trocar o layout: muda só o JSON.
- Acrescentar, remover ou renomear campo **não** é mudança de layout. Exige novo `fieldSetVersion`, ADR e revisão do domínio (spec, dados, API, app e web).

## Campos (fieldSet v1)

| Seção | Rótulo na ficha | ID | Campo de domínio | Formato | Sugestão por catálogo |
|---|---|---|---|---|---|
| BLOQUEIO | NÚMERO DO BLOQUEIO | `numero_bloqueio` | `Cartao.serial` | até 6 dígitos, texto (preserva zeros) | — |
| BLOQUEIO | DEPTO | `departamento` | `Cartao.departamento_id` | texto livre | departamentos |
| BLOQUEIO | NOME DA PESSOA | `nome_pessoa` | `Cartao.solicitante_id` | texto livre | pessoas (nome ou matrícula) |
| BLOQUEIO | TAG | `tag` | `Cartao.alvo_tag_id` | até 10 caracteres, A–Z e 0–9 ([RN10](../tag-hierarchy.md)) | TAGs |
| BLOQUEIO | OPERADOR | `operador` | `Cartao.operador_id` | texto livre | pessoas |
| BLOQUEIO | ELETRICISTA | `eletricista` | `Cartao.executor_id` | texto livre | pessoas |
| BLOQUEIO | DATA (DD/MM/AA) | `data` | data de `Cartao.instante_abertura` | `DD/MM/AA` | — |
| BLOQUEIO | HORA (HH:MM) | `hora` | hora de `Cartao.instante_abertura` | `HH:MM`, 24 h | — |
| BLOQUEIO | NR LACRE (opcional) | `nr_lacre` | `Cartao.lacre` | texto livre, valor original preservado (RN04) | — |
| SOLICITANDO O DESBLOQUEIO | SOLICITANTE | `desbloqueio_solicitante` | `Desbloqueio.solicitante_id` | texto livre | pessoas |
| SOLICITANDO O DESBLOQUEIO | ELETRICISTA | `desbloqueio_eletricista` | `Desbloqueio.executor_id` | texto livre | pessoas |
| SOLICITANDO O DESBLOQUEIO | DATA (DD/MM/AA) | `desbloqueio_data` | data de `Desbloqueio.instante_desbloqueio` | `DD/MM/AA` | — |
| SOLICITANDO O DESBLOQUEIO | HORA (HH:MM) | `desbloqueio_hora` | hora de `Desbloqueio.instante_desbloqueio` | `HH:MM`, 24 h | — |

O ano vem com dois dígitos (`AA`). O app sugere `20AA`, mas a data **sempre exige confirmação humana** (RN04: o ano não é inferido pelo ano de impressão). A seção de desbloqueio só é lida no registro de DESBLOQUEIO. Na abertura ela fica vazia, e campo vazio nunca recebe preenchimento inventado.

## Ficha modelo sugerida (layout `ML-ELE-L1`)

Ficha imprimível: [ML-ELE-L1.html](ML-ELE-L1.html). Abra no navegador e imprima em A5 retrato, escala 100%, sem "ajustar à página".

Escolhas que facilitam o OCR:
- **Quatro marcadores pretos nos cantos.** O app localiza a ficha, corrige perspectiva e rotação e leva a imagem ao sistema de coordenadas do layout, em mm.
- **Um quadrado por caractere** nos campos curtos e estruturados (número do bloqueio, TAG, data e hora). Isso separa os caracteres manuscritos e restringe o alfabeto de cada campo (dígitos, ou A–Z e 0–9).
- **`/` e `:` impressos** na data e na hora. O operador escreve só os dígitos.
- **Caixa única** nos nomes, no departamento e no lacre. A leitura bruta do texto é cruzada com o catálogo local ([ADR-009](../adr/ADR-009.md)).
- **Rótulo acima da caixa, fora da área de leitura.** O texto impresso não se mistura ao manuscrito.
- Instrução impressa: **LETRA DE FORMA**.
- Código do layout impresso no topo, para identificar a versão da ficha.

Para alterar o layout, edite ou acrescente um layout em `contracts/ficha-layout.json` e gere a ficha de novo:

```bash
python tools/render_ficha.py          # gera docs/poc-ficha/<código>.html
python tools/render_ficha.py --check  # falha se o HTML estiver desatualizado (usado nos testes)
```

`backend/tests/test_ficha_layout.py` garante que todo layout tem exatamente os 13 campos, que as caixas ficam dentro dos marcadores sem sobreposição e que a ficha impressa corresponde ao JSON.

## Pipeline proposto (no aparelho, sem rede)

1. **Foto** pelo CameraX. O original é cifrado imediatamente ([ADR-016](../adr/ADR-016.md)).
2. **Localizar a ficha.** Detectar os 4 marcadores e aplicar a homografia para o retângulo do layout em mm, com uma escala fixa (proposta: 8 px/mm). Sem os 4 marcadores, o status é `FALHA` e a entrada é manual.
3. **Identificar o layout.** No começo, pelo layout padrão configurado. Depois, pela leitura do código impresso no topo.
4. **Recortar os campos** pelos `bbox` e `cellGroups` do JSON, com uma pequena margem interna para não ler a borda da caixa.
5. **Reconhecer cada recorte** com o modelo embarcado (candidato PP-OCRv5 Mobile Latin em ONNX Runtime, [ADR-013](../adr/ADR-013.md)), com alfabeto restrito por `kind`: `digits`, `tag`, `date_ddmmaa`, `time_hhmm` ou `text`.
6. **Validar o formato** pelo `pattern` do campo. Uma leitura fora do formato vira sugestão marcada como incerta, nunca valor corrigido em silêncio.
7. **Sugerir pelo catálogo** nos campos com `catalog` (ranking local, até 3 botões, [ADR-009](../adr/ADR-009.md)).
8. **Conferir.** O operador revisa os 13 campos ao lado da foto e confirma. O OCR nunca confirma valor (princípio III).

O resultado do reconhecimento continua sendo `RecognitionResult.fields` (`Map<String, String>`), com as chaves iguais aos IDs do `fieldSet`. Hoje o `RecordViewModel` usa só `serial`. A PoC deve estender o uso para todos os campos, sem sobrescrever o que o operador já editou. O worker do PC ([ADR-011](../adr/ADR-011.md)) usa o mesmo contrato.

## Protocolo de medição

Segue o protocolo e os gates de [ai-embedded-limits.md](../ai-embedded-limits.md), com estes acréscimos:

- **Corpus:** ao menos 100 fichas `ML-ELE-L1` preenchidas por, no mínimo, 10 pessoas diferentes, com dados fictícios do seed. A divisão entre ajuste e teste é feita por escritor. Fotos tiradas no aparelho, com variação de luz, ângulo de até 30°, sombra e ficha amassada.
- **Por campo:** acerto exato da leitura bruta, CER, taxa de abstenção (campo lido como vazio ou incerto), top-1 e top-3 do catálogo e acerto após a conferência humana. O denominador é sempre explícito.
- **Ficha:** taxa de localização pelos marcadores, tempo p50/p95 entre foto e sugestões (frio e quente) e tempo total até salvar.
- **Gates:** os do ADR-008 (≥90% exato em número do bloqueio e TAG, ≥80% nos demais campos legíveis, p95 ≤3 s). Campos vazios devem continuar vazios em 100% dos casos.
- **Comparação:** o mesmo corpus fotografado numa ficha sem quadrados (a ficha atual), para medir o ganho do layout.

Resultados entram no registro de tarefas (T048) e no ADR-020. Sem modelo aprovado (P17), a PoC pode começar pela localização dos marcadores e pelo recorte dos campos, que não dependem do modelo.

## Pendências

- **P24:** aprovação do layout pela Manutenção e pela Segurança (impressão, tamanho, material, campos obrigatórios) e decisão sobre a convivência com as fichas atuais.
- **P17:** modelo e runtime homologados (continua aberta).
- **P01:** fichas MECÂNICO e FORCE. Este layout cobre só o ELÉTRICO. Novos tipos terão `fieldSet` próprio, decidido em ADR.
