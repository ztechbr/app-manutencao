# IA embarcada — limites, alternativas e protocolo de PoC (ADR-013)
PP-OCRv5 Mobile Latin é OCR especializado (não SLM generativo). Fonte oficial publica ~14 MB de reconhecimento latino, português incluído, e ~4,7 MB detecção mobile. Não somar como tamanho final instalado: ONNX convertido, runtime, vocabulário, ABI, processamento e buffers acrescentam consumo. Métricas publicadas não são acurácia de cursiva brasileira nem latência no celular. Não presumir que todos os operadores exportados ou aceleradores sejam compatíveis. A precisão depende de manuscrito, foco, contraste, reflexo, perspectiva, layout, tamanho de texto. Não reconhece significado físico/autorização; não inventar preenchimento. Gemma 3n multimodal só experimento local posterior, não baseline. ML Kit tem métricas de uso segundo termos, portanto fora de produção até aprovação/validação.

## Implementação de referência
Modelo oficial baixado em ambiente de engenharia aprovado, converter com ferramenta fixada (ex. Paddle2ONNX), testar paridade Paddle/ONNX e dicionário CTC, exportar artefato com hash, licença e manifesto. Não importar ONNX de terceiros sem auditoria. Fixar orientação EXIF e correção geométrica, usar template de ficha com regiões; manter original criptografado e derivada limitada; detecção móvel apenas quando necessário. Pré-processar nativamente, evitar base64 e cópias de bitmap, reutilizar sessão e buffers, inferência fora da thread UI, uma ficha por vez; descartar resultado tardio sem sobrescrever edição manual. Timeout UI não garante cancelamento nativo: limitar fila/recursos e validar interrupção ou descarte seguro. CPU como referência, XNNPACK se exposto, comparar aceleradores Android quando suportados. Quantização INT8/FP16 somente se paridade e qualidade comprovadas. Nenhum fallback rede mobile.

## Protocolo
Inventariar aparelhos reais, inclusive mais antigo; sugestões de perfil de teste 4 GB e 6 GB+ RAM (não garantia nem mínimo oficial). Medir RAM pico, tamanho instalado, tempo inicial, p50/p95 frio/quente, CPU, temperatura, bateria e falhas/OS kill com sequência de 30 fichas; medir modos avião, servidor desligado, cache grande e carga concorrente. Limitar resolução derivada, pixels, tamanho arquivo e fila com valores a calibrar no hardware; não reduzir original. Usar ao menos 100 fichas representativas autorizadas/sintéticas, separar por escritor entre ajuste e teste, referência por duas revisões; sem envio externo. Incluir cada tipo de ficha, letra cursiva, campos vazios, homônimos, zeros iniciais e TAG por nível. Se faltarem fichas mecânico/FORCE, marcar cobertura pendente.

| Métrica | Gate proposto (não medido) |
|---|---|
| Feedback visual p95 | ≤200 ms |
| OCR + sugestões p95 por aparelho | ≤3 s, frio/quente reportados separadamente |
| Espera usuário | manual imediato, limite UI 5 s |
| Salvar local p95 | ≤1 s conforme ADR-008 |
| Tempo de registro | mediana ≤30 s, p90 ≤60 s |
| Uso sem ajuda | ≥90% (10+ profissionais, 3 tarefas cada) |
| Exato serial/TAG, outros legíveis | ≥90% / ≥80% (ADR-008, medir OCR bruto e valor sugerido separadamente) |
| TAG top-3 com cadastro presente, legível | ≥95% proposta; reportar cobertura e falsos candidatos, erro de nível, abstenções |
| Segurança | zero egress do app/OCR observado nos testes, modo avião, arquivos protegidos |

Testar que campos vazios não ganham preenchimento, homônimos e TAGs não confirmam silenciosamente. Reportar CER, top-1/top-3 e acerto confirmado; denominadores explícitos. Não ocultar casos difíceis ou aparelhos reprovados. Se falhar: otimizar recortes, runtime, modelo HTR adaptado ou definir frota homologada; não trocar para OCR remoto mobile. Web usa worker CPU isolado, medir concorrência e p95 ≤5 s proposto; fallback manual. Gate conjunto TI/Manutenção; nenhum benchmark real executado. Referências em referencias.md.

## Ficha modelo (emenda do ADR-020, 10/12/2026)
A PoC usa a ficha `ML-ELE-L1`, com marcadores nos cantos, um quadrado por caractere nos campos estruturados e 13 campos fixos. O layout pode mudar mantendo os campos. Protocolo, corpus e métricas por campo em [poc-ficha](poc-ficha/README.md); contrato em `contracts/ficha-layout.json`.
