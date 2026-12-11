# Modelo de dados e dicionário

Modelo lógico em SQLite no servidor (ADR-025) e no mobile. IDs UUID em TEXT; datas de evento com offset e instante UTC, persistir offset/fuso de origem; timestamps servidor UTC. FKs (`foreign_keys=ON`) e índices nas duas bases, migrations testadas. Não armazenar imagens binárias no banco central como padrão.

| Entidade | Campos principais | Regras |
|---|---|---|
| Usuario | id, login, nome_exibicao, hash_credencial (somente servidor), perfil, ativo | Identidade própria; vínculo AD futuro; não guardar senha em SQLite |
| Dispositivo | id, usuario_provisionado, plataforma, ultima_comunicacao, revogado | Registro e revogação central |
| Departamento | id, codigo, nome, centro_custo_id, origem, status, versao | Cadastro versionado |
| CentroCusto | id, codigo, descricao, origem, ativo, versao | Código corporativo a mapear |
| Pessoa | id, codigo_externo, matricula (texto de 4 dígitos, nullable para legado/provisório), nome, papeis, departamento_id, status, versao | Nomes não são identificadores únicos; matrícula com escopo de unicidade a homologar |
| AlvoTAG (evolução do cadastro Equipamento) | id, site_id, tag, tag_busca, nivel, pai_id nullable, descricao, assetnum_externo nullable, location_externa nullable, status, versao | AREA/EQUIPAMENTO/DISPOSITIVO; referência pai validada, códigos originais preservados; exceção provisória sem pai confirmado |
| PropostaCadastro | id, tipo, valor, criado_por, status, id_oficial, motivo_decisao | PENDENTE/APROVADA/REJEITADA; resolução auditada |
| ModeloFicha | id, tipo, versao, esquema_campos, homologado | Elétrico observado; mecânico/FORCE pendentes. Para o OCR, campos fixos e layouts versionados em `contracts/ficha-layout.json` (ADR-020) |
| Cartao | id, tipo, serial, site_id, serie, modelo_id, departamento_id, centro_custo_id, solicitante_id, alvo_tag_id, operador_id, executor_id, instante_abertura, lacre, descricao_servico, local_servico, procedimento_ref, estado_doc, versao, criado_por | Unicidade proposta (site,tipo,serie,serial); lacre nullable; campos aplicáveis conforme modelo |
| Desbloqueio | id, cartao_id, solicitante_id, executor_id, instante_desbloqueio, registrado_por, observacao | Um desbloqueio efetivo por cartão; correção versionada; instante >= abertura |
| Evidencia | id, cartao_id, fase, tipo_mime, tamanho, hash_sha256, chave_arquivo, capturado_em, origem, estado, versao | INICIAL/FINAL; original privado, derivadas separadas; revisão não sobrescreve original |
| Reconhecimento | id, evidencia_id, modelo_versao, campo, texto_bruto, sugestao, confianca_opcional, valor_confirmado, entidade_id_confirmada, versao_catalogo, origem_confirmacao, confirmado_por | Confiança não autoriza; ausência de resultado explícita |
| ReferenciaOS | id, cartao_id, site_id, numero_os, id_remoto, modo, status, ultima_verificacao | Unique cartao_id e referência remota não nula por escopo; modo INTENCAO/EXISTENTE; validação remota futura |
| EventoAuditoria | id, recurso_id, ator_id, dispositivo_id, acao, antes, depois, motivo, evento_em, recebido_em | Append-only lógico; acesso restrito; não incluir segredos |
| Outbox | evento_id, recurso_id, versao_base, operacao, payload, hash, estado, tentativas, proxima_tentativa | Fila durável; evento_id idempotente |
| InboxServidor | evento_id, hash_payload, resultado, recebido_em | Unique evento_id, mesma chave com payload diferente = conflito |
| Conflito | id, recurso_id, evento_id, versao_servidor, versao_cliente, status, decisao, decidido_por | Revisão explícita e auditada |

## Mapeamento da ficha física observada
| Rótulo | Campo de domínio |
|---|---|
| Número em vermelho | Cartao.serial (texto; preservar zeros) |
| DEPTO. | departamento_id + centro_custo_id associado |
| NOME | solicitante_id |
| TAG | alvo_tag_id + snapshot TAG, nível e hierarquia confirmados |
| OPERADOR | operador_id |
| ELETRICISTA | executor_id |
| DATA / HORA | instante_abertura |
| NR. LACRE | lacre opcional (texto) |
| Desbloqueio — SOLICITANTE | Desbloqueio.solicitante_id |
| Desbloqueio — ELETRICISTA | Desbloqueio.executor_id |
| Desbloqueio — DATA / HORA | instante_desbloqueio |

A ficha modelo da PoC de OCR ([poc-ficha](poc-ficha/README.md), layout `ML-ELE-L1`) usa estes mesmos campos com os rótulos NÚMERO DO BLOQUEIO, DEPTO, NOME DA PESSOA, TAG, OPERADOR, ELETRICISTA, DATA (DD/MM/AA), HORA (HH:MM) e NR LACRE; no desbloqueio, SOLICITANTE, ELETRICISTA, DATA e HORA. O layout pode mudar; os campos, não (ADR-020).

Preservar snapshot de rótulos/códigos utilizados no evento para histórico mesmo se cadastro mudar. Não inferir ano de data manuscrita pelo ano de impressão. Datas inválidas não confirmam evento. Nome ambíguo exige escolha explícita. Campos específicos FORCE (motivo, responsáveis, autorização, prazo) são candidatos; validar formulário oficial. Modelo mecânico também pendente.

## Estados independentes
- Documento: RASCUNHO, ABERTURA_REGISTRADA, DESBLOQUEIO_REGISTRADO. Correções são versões, não novo ciclo automático.
- Sync: LOCAL_PENDENTE, ENVIANDO, CONFIRMADO, ERRO, CONFLITO.
- Cadastro: OFICIAL, PROVISORIO, REJEITADO/INATIVO; snapshots históricos preservados.
- Evidência: LOCAL, PENDENTE, VALIDADA_SERVIDOR, ERRO, AUSENTE; incompletude visível.
- OS: NAO_INTEGRADA, REFERENCIA_NAO_VERIFICADA, INTENCAO; futuro: PENDENTE, EMITIDA, APROVACAO_CONFIRMADA, ERRO, ENCERRAMENTO_SOLICITADO, ENCERRADA_CONFIRMADA. Mapeamento de estados reais a homologar.

## Índices e integridade
Cartao por chave serial, alvo TAG e estado; desbloqueio por instante; eventos por recurso/versão; outbox por estado/tentativa; evidência por cartão/fase. Testar concorrência, cascatas restritas (sem delete de histórico), migração e conflitos de serial. Chave de arquivo aleatória e nunca caminho fornecido pelo usuário.

## Projeção do dashboard
A projeção usa tipo, estado documental, instante efetivo de desbloqueio e confirmação de baixa documental no servidor (incluindo evidência final válida). A confirmação deve ser rastreável por evento/versão e instante de recebimento ou conclusão; não confundir com `ReferenciaOS.status`. A classificação visual não é estado físico nem precisa ser persistida: deriva da confirmação e do calendário corporativo a cada consulta. Baixa pendente ou conflito impeditivo conserva o último estado central ativo. Índice de desbloqueio por instante e de cartão por estado apoia a consulta; histórico não sofre exclusão pela janela de exibição.

## Índices e matrícula (rc4)
Matrícula deve ser TEXT nos bancos SQLite (servidor e mobile); validar exatamente quatro dígitos ASCII e preservar zeros à esquerda na importação/exportação. Planilhas com valor numérico ou comprimento inesperado exigem regra de importação aprovada ou correção explícita; não preencher zeros por suposição. A exportação XLSX formata as células como texto e a importação atualiza o registro quando a chave já existe (ADR-027). Permitir NULL quando não fornecida em cadastro legado/provisório. Identidade interna por UUID e código oficial mapeado; escopo/duplicidade de matrícula precisa ser validado com RH/Maximo. Não presumir que matrícula seja credencial de login ou autorização.
Indexar matrícula, TAG/site, nomes normalizados, departamento e centro de custo; manter valores originais para exibição. Índices de busca derivados podem ser reconstruídos atomicamente após delta. Registrar escolha e snapshots necessários, sem persistir a lista completa de candidatos por padrão. Proposta de pessoa pode conter nome e matrícula informada, sem virar identidade oficial automaticamente.

## Hierarquia rc5
Indexar (site_id, tag_busca), (site_id, nivel), pai_id e alvo_tag_id; preservar snapshot de TAG, nível, versão do catálogo e caminhos confirmados na data do evento. FK pai do mesmo site, sem ciclos, com níveis coerentes; pai ausente fica pendente, não criar automaticamente. Unicidade e exceções a homologar; distinguir classificação sintática de classificação oficial. Migração do cadastro Equipamento para AlvoTAG preserva IDs e vínculos de cartões; API versionada. Não criar relação física de isolamento a partir de prefixo. Ver docs/tag-hierarchy.md.

## Canal de origem e reconhecimento web (rc6)
Proposta de extensão: eventos incluem `source_channel` (MOBILE/WEB), identidade autenticada, versão e timestamps. Job OCR web separado do cartão: UUID, proprietário, referência privada ao arquivo, hash, status, versão do modelo, expiração e retorno bruto mínimo; não cria cartão. Rascunhos/evidências confirmadas usam os mesmos IDs de domínio e regras de retenção; não duplicar foto ao promover referência validada. Browser sem banco SQLite obrigatório; O SQLite do servidor é a fonte central. Preservar matrícula textual e hierarquia nos dois canais. Validar migração e política de temporários com P13.

## Extensões rc7
Metadados de segurança: device_id, identidade e versão da concessão offline, estado de revogação, IDs de correlação, versão do modelo/hash, estado de quarentena e motivo; separar segredos e chaves dos registros. Evidências com hash, versão de chave e referência privada; nonce único por criptografia. Auditoria de exportação e acessos sensíveis; minimização e prazos P18. Nunca armazenar tokens, senha ou chave Maximo em tabelas de negócio.

## rc8 — evolução do schema
Registrar versão e checksum de migrations SQLite/SQL; expand-contract e transações verificadas; testar upgrade com chaves SQLCipher e fotos/outbox, espaço insuficiente/interrupção. Não excluir colunas enquanto clientes compatíveis dependerem delas; não resetar banco para atualizar. Preservar histórico e reconciliar eventos após restore. [Ciclo](update-lifecycle.md).

## Projeções locais e centrais

O DAO Room separa estado documental do cartão, situação de entrega do evento e situação da evidência. Um cartão pode ter desbloqueio salvo no aparelho e evidência ainda pendente no servidor. Usar relação por UUID entre cartão, eventos, arquivos e outbox. Indexar pendências por cartão e sequência. No banco central, impor unicidade da chave de idempotência e verificar versão na própria escrita. Preservar snapshot e qualquer conflito para revisão.
