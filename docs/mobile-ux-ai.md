# IA embarcada, usabilidade e adoção — rc7

## Decisão de produto
Reconhecimento no celular/tablet é obrigatório, sem servidor, internet ou API de IA. Profissionais de campo precisam registrar rapidamente com pouca digitação. Login previamente provisionado e catálogos locais válidos são precondições; o app não dispensa controle de acesso. Entrada manual imediata é contingência de reconhecimento, não substituição do requisito HTR.

## Stack candidata e prova de conceito
- Principal: `latin_PP-OCRv5_mobile_rec` (~14 MB de modelo de reconhecimento, não do app inteiro), português, recortes por campo, OpenCV e ONNX Runtime Mobile. Verificar exportação, pré/pós-processamento, dicionário e acurácia manuscrita, CPU/aceleração em Android.
- ML Kit não é baseline de produção por métricas externas; somente laboratório aprovado. Distinguir OCR de foto com Digital Ink Recognition de traços na tela. HTR especializado/adaptado pode ser necessário. Gemma 3n E2B local apenas experimental caso alternativas leves falhem. Nenhum SLM textual lê imagens sozinho.
- Implementar captura com CameraX, revisão em Compose e estado observável via ViewModel. Executar inferência fora da thread principal e preservar a edição humana em caso de resultado tardio.
- Distribuir modelos com instalação corporativa ou provisionamento prévio, versionados e verificados; sem downloads durante registro. Proibir telemetria externa.

## Fluxo e UX
Tela inicial: ações grandes “Novo registro” e “Registrar desbloqueio”, com consulta/pesquisa por serial ou TAG. Após selecionar tipo, fotografar/anexar ou iniciar manual. Orientação de enquadramento, feedback imediato e possibilidade de refazer. Na revisão, mostrar foto e campos, sugestões de cache por prefixo, seleção nativa de data/hora, indicação simples “Confira este campo”; botão Salvar destacado. Cadastro ausente gera proposta pendente sem interromper rascunho. Ação manual acessível desde início e durante reconhecimento. Não sobrescrever correções com resultados tardios. Não inventar dados. Confirmar todos os campos críticos explicitamente antes de registro completo. Preservar fotos inicial/final e regras de autorização.

## ADR-008 — metas propostas, não resultados medidos
| Indicador | Meta inicial para aprovação | Método |
|---|---|---|
| Feedback ao tocar/capturar | até 200 ms p95 para feedback visual | instrumentar toque → indicador, não tempo de câmera |
| Foto disponível → sugestões | até 3 s p95, frio e quente, por modelo de aparelho | cronômetro da confirmação da imagem até campos visíveis |
| Limite de espera | 5 s; manual acessível imediatamente | cancelar/falhar sem descartar foto ou texto |
| Salvar localmente | até 1 s p95 após confirmação, foto já persistida | medir transação SQLite/outbox, sem rede |
| Registro completo típico | mediana até 30 s, p90 até 60 s | do início de novo registro até salvo, com revisão e foto |
| Conclusão sem ajuda | ≥ 90% das tentativas | 10 ou mais profissionais representativos, 3 tarefas cada, observar sem orientar durante tarefa |
| Qualidade de sugestões | meta preliminar ≥ 90% de acerto exato em serial/TAG e ≥ 80% nos demais campos legíveis, por campo | conjunto reservado, referência transcrita e revisada; abstenção conta como não acerto; medir também CER e falsas sugestões |

As metas são propostas para ratificação, não garantias. Testar abertura e desbloqueio, foto difícil e manual, novos cadastros, luvas quando permitido, tamanhos de tela, rede lenta e ausente. Comparar tempo e esforço com processo atual. Medir por aparelho, não esconder resultados ruins em média global. Usar pelo menos 100 fichas autorizadas/sintéticas representativas quando disponíveis, separar ajuste de avaliação; incluir diversos escritores, iluminação e campos vazios. Medir RAM, tamanho instalado, consumo, aquecimento e falhas em sequência. Sem upload externo. Validar modelos mecânico e FORCE quando fornecidos. Se não houver amostras representativas, gate de qualidade fica pendente. A PoC de 10/12/2026 usa a ficha modelo com campos fixos e um quadrado por caractere ([poc-ficha](poc-ficha/README.md), ADR-020); a conferência mostra os 13 campos lidos como sugestões editáveis.

## Gate de aceite
AT36–40 e AT05/06/25: modo avião + servidor desligado, primeira execução provisionada, sem downloads; UI responsiva, manual imediato, integridade da foto e fila, revisão humana. Se metas não atingidas, otimizar regiões, modelo e runtime, testar HTR adaptado ou rever aparelhos homologados com Produto/TI; não migrar inferência para servidor. Piloto operacional requer aprovação da Manutenção, TI e Segurança, além dos demais gates. Nenhum teste foi executado nesta revisão.

## ADR-009 — Reconhecimento assistido por catálogo local (rc4)
**Requisito:** usar os cadastros SQLite como referência para limitar e ordenar candidatos, sem depender de rede. Cadastro de TAG, funcionário, matrícula (4 dígitos), departamento e centro de custo são fontes de referência. Matrícula é busca opcional em todos os campos de pessoa; não é senha nem autorização e não exige modificar os cartões físicos atuais. Campo visível em modelos futuros poderá ser lido pela IA.

### Pipeline proposto
1. Recortar campo e reconhecer texto no aparelho; manter texto bruto e indicador de incerteza. Serial, datas, hora e lacre seguem validação própria, não busca de pessoa/TAG.
2. Normalizar somente para busca: caixa, acentos, espaços e pontuação conforme campo; conservar original. Comparar exato primeiro, depois prefixo/tokens e distância de edição (Levenshtein/Damerau-Levenshtein como candidatos). Confusões visuais como S/5, O/0 e I/1 ajudam a ranquear TAGs, nunca alteram a referência oficial silenciosamente.
3. Usar contexto de site, departamento e papel para ordenar, sem eliminar automaticamente pessoas ou equipamentos válidos por associação desatualizada. Matrícula exata de quatro dígitos é sinal forte, mas divergência com nome ou duplicidade exige escolha; dígitos incertos não são inventados.
4. Exibir até três candidatos iniciais em botões grandes de um toque (limite proposto), com nome + matrícula + departamento ou TAG + descrição/site. Homônimos identificados explicitamente. Pesquisa completa sempre disponível. Campo com candidato único pode ser pré-preenchido como sugestão, não como confirmação. A tela final exige revisão explícita de todos os campos críticos.
5. Se nenhuma opção for correta, botão “Digitar / não encontrei” abre teclado (numérico para matrícula) e busca manual por nome/TAG/matrícula. Se item não existe, permitir proposta provisória após pesquisa de duplicidade, preservar foto, formulário e valor digitado. Campo ilegível/vazio não gera candidato arbitrário. Nenhum novo cadastro Maximo é criado automaticamente.
6. Salvar valor bruto, valor confirmado, ID da entidade, versão do catálogo e origem (sugestão ou manual), conforme minimização e auditoria. Não alterar registros históricos após sincronizar cadastros. Se cadastro ficou inativo ou cache incompleto, sinalizar e permitir tratamento documental provisório, sem representar validação oficial.

### UX e avaliação
Exemplos fictícios: OCR `N3MO3` → candidato `N3M03` e outras opções plausíveis do catálogo + “Digitar TAG”; nome `J. Silva` → nomes acompanhados de matrícula e departamento; digitar `0047` → busca exata e confirmação. Mostrar texto simples “Qual é o correto?”; não exigir navegação por tela separada para cada sugestão. Preservar edições quando a leitura terminar tarde. Alvos de toque e acessibilidade conforme princípio VIII.

Medir comparação OCR bruto × sugestão top-1/top-3 × valor confirmado, taxa de candidatos incorretos sugeridos, abstenção, precisão de busca por matrícula, número de toques, tempo de correção e latência total (inclui busca). Testar homônimos, TAGs semelhantes, erros de dígitos, cadastro ausente/inativo, cache antigo, conflito nome/matrícula, campos vazios e escala real de catálogo. Metas ADR-008 de tempo permanecem; top-3 e algoritmo são propostas, limiares a calibrar em conjunto de validação distinto do teste. Não afirmar ganho de precisão antes da PoC. AT41–48 são os testes adicionais. No mobile, a inferência e a busca são exclusivamente locais.

## Reconhecimento hierárquico rc5
Aplicar parser posicional à TAG antes do ranking: área (L D), equipamento (L D L D D), dispositivo (L D L D D L + alfanuméricos). Usar letras/dígitos esperados para ranquear confusões como O/0 e I/1, sem alterar texto original. Códigos completos de área/grupo não são leituras incompletas por padrão; não expandir para dispositivo automaticamente. Se nível incerto, mostrar opções com nível e descrição; pesquisa direta e manual sempre disponíveis. Seletores de área/equipamento/dispositivo são opcionais, não acrescentar etapas obrigatórias ao fluxo Foto → Conferir → Salvar. Medir top-1/top-3 por nível, casos de confusão entre níveis, latência total ADR-008 e toques. Ver docs/tag-hierarchy.md.

## Distinção de canais rc6
Estas metas e proibições de inferência remota referem-se ao mobile. Para o PC web, o OCR/HTR é executado apenas no servidor corporativo após upload; a busca/ranking e a revisão ocorrem no navegador com catálogo autorizado. Não usar câmera no PC. A PoC web compara modelo especializado no servidor (preferência inicial pelo mesmo PP-OCRv5 Mobile Latin, runtime ONNX CPU candidato), latência de upload+fila+inferência+ranking e carga concorrente. Ver [web-app.md](web-app.md). Nenhum resultado foi medido.

## Gate rc7
Aplicar limites e protocolo de [IA embarcada](ai-embedded-limits.md). Não baixar modelo em execução; modelo assinado/verificado, versão e hash rastreáveis. PoC em build release representativo, comparar CPU e aceleração apenas quando suportada; sem dependência de rede. Meta adicional proposta top-3 TAG ≥95% em amostras legíveis com cadastro presente, reportando cobertura e erros por nível. ADR-008 original permanece, nenhuma métrica foi demonstrada. Segurança e UX são gates conjuntos.

Aplicar o [layout por canal e os protótipos Stitch](layout.md).

## Situação no teste em campo (15/12/2026)

O fluxo validado num Samsung Galaxy A32 é Foto → Conferir → Salvar com preenchimento manual assistido pelos catálogos locais; a leitura automática ainda não existe (P17). Mudanças de tela: lista de cartões abertos em "Localizar cartão" (ADR-029), campo "Eletricista" (ADR-030), "Finalizar sem foto" com confirmação (ADR-031), "Voltar" e "Cancelar" na conferência (ADR-032), busca de TAG rápida (ADR-033) e "Tirar foto final" no detalhe do cartão (ADR-034). As metas de tempo acima continuam propostas: nenhuma foi cronometrada.
