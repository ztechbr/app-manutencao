# Contratos REST internos — proposta v1

Contratos conceituais, sem endpoints implementados; paths são do Maximo Lock, NÃO do Maximo. HTTPS; autorização em cada recurso; OpenAPI a gerar na fase de plano. Paginação e limites de upload a aprovar.

| Método / recurso | Uso |
|---|---|
| POST /api/v1/auth/login | Sessão online e provisionamento autorizado |
| GET /api/v1/catalogs?cursor=... | Delta paginado de cadastros |
| POST /api/v1/catalog-proposals | Propostas de cadastro; idempotência |
| POST /api/v1/sync/events | Eventos de abertura, desbloqueio e correção, com resultado individual |
| POST /api/v1/evidence | Metadados e upload autenticado; chave e hash verificados |
| GET /api/v1/sync/changes?cursor=... | Alterações autorizadas e cursor seguinte |
| GET /api/v1/cards | Consulta autorizada e filtros |
| GET /api/v1/dashboard | Todos os ativos conhecidos e baixas pendentes em destaque, desbloqueios confirmados na janela civil em neutro, metadados de atualização e cobertura |
| GET /api/v1/evidence/{id} | Leitura autorizada, nunca URL pública |
| POST /api/v1/admin/catalog-decisions | Aprovar/rejeitar/mapear proposta |
| POST /api/v1/admin/conflict-decisions | Resolver conflito com justificativa |
| POST /api/v1/admin/imports | CSV/Excel validado, relatório e confirmação |
| GET /api/v1/admin/exports/{kind} | XLSX (pessoas, tags, departamentos) no layout da importação, com coluna `id`; reimportação faz upsert pela chave |

Exemplo sintético de evento (sem credenciais):
```json
{"eventId":"00000000-0000-4000-8000-000000000001","cardId":"00000000-0000-4000-8000-000000000002","baseVersion":0,"type":"OPENING_RECORDED","occurredAt":"2026-11-29T09:00:00-03:00","recordedAt":"2026-11-29T09:01:12-03:00","grantId":"00000000-0000-4000-8000-000000000003","payload":{"serial":"DEMO-0001","type":"ELETRICO","equipmentId":"DEMO-EQUIP","evidenceIds":["DEMO-PHOTO"]}}
```

`occurredAt` é o instante de negócio escrito na ficha. `recordedAt` é o instante em que o aparelho registrou o evento e `grantId` identifica a concessão offline usada. Os dois ficam fora do hash de conteúdo e servem para pôr em quarentena eventos registrados fora da validade da concessão ([ADR-023](adr/ADR-023.md)).

Resposta lógica: eventId, result (accepted/duplicate/conflict/rejected), serverVersion, receivedAt, pendingEvidenceIds e errorCode quando necessário. IDs demo são ilustrativos; IDs reais conforme esquema UUID. Validar JSON, tamanho, tipo, versão e relação cartão/evidência. 401/403 sem acesso; 409 conflito; 422 validação; 429/503 transitórios conforme política. Não logar payload integral. A API não fornece ação de FORCE, energização ou desbloqueio físico.

## Contrato lógico do painel (RF11)
Retornar grupos `ativos` e `desbloqueadosRecentes`, status documental textual por cartão e classificação de apresentação `DESTAQUE` ou `NEUTRO`, com data efetiva de desbloqueio quando disponível, `asOf`, fuso, limites civis e aviso de cobertura. A inclusão de ativos independe da abertura; a classificação é derivada pelo servidor de desbloqueio e baixa documental confirmados, não de status de OS. `GET /api/v1/cards` permite histórico autorizado, inclusive após a janela. Não excluir dados para implementar a janela. Os nomes de propriedades são propostas de contrato, a homologar no planejamento.

O mobile não chama endpoint de reconhecimento; não aguarda resposta da API para ler ou revisar a ficha. O web utiliza serviço de reconhecimento interno e autenticado, isolado da sincronização mobile.

## Catálogos (rc4)
O delta versionado de pessoas inclui ID interno, identificador externo, nome, matrícula textual de quatro dígitos quando disponível, departamento/papel e situação. Equipamentos incluem TAG, site e descrição. Importação valida formato, zeros e duplicidades conforme política aprovada. Propostas podem carregar matrícula informada e valor manual; não criam registro oficial automaticamente. Nenhuma busca remota é necessária para gerar candidatos no mobile; somente catálogo e registros autorizados são sincronizados.

## Contrato de catálogo hierárquico rc5
Delta de alvos: id, site_id, tag, nivel, pai_id (nullable), descricao, status, versao e referências externas opcionais. Eventos de cartão referenciam alvo_tag_id ou proposta provisória, com snapshot de TAG e nível; compatibilidade/migração de equipamento_id deve ser versionada antes de implementação. Validar relações, escopo e exceções; nunca expandir registro de pai em filhos. Filtros web opcionais por nível e hierarquia, mantendo a regra de visibilidade padrão. Nenhuma chamada de busca remota é exigida pelo app.

## Contratos web operacionais — RF22/RF23 (proposta)
| Método / recurso | Uso |
|---|---|
| POST /api/v1/web/recognitions | Upload autenticado de imagem, criação idempotente de job, ID temporário |
| GET /api/v1/web/recognitions/{id} | Status e texto bruto por campo, confiança quando disponível, versão de modelo, erro recuperável |
| POST /api/v1/web/recognitions/{id}/cancel | Cancelar job quando possível; descartar retorno tardio na interface |
| POST /api/v1/web/card-events | Registrar abertura/desbloqueio com eventId, baseVersion, dados confirmados e evidências; reutilizar domínio central |
| GET /api/v1/catalogs?cursor=... | Catálogo autorizado para busca/ranking no navegador; versionado |

Os endpoints são propostas, não implementados. Autenticar e autorizar cada objeto, separar credenciais/escopos web e mobile no servidor, não confiar apenas em cabeçalhos de plataforma. Validar tipo real, bytes e dimensões, limitar fila e tempo, excluir temporários segundo política aprovada; manter original vinculado como evidência quando confirmado. Nenhuma sugestão altera cartão automaticamente. Retry idempotente; conflito 409 preserva dados. Worker indisponível retorna erro recuperável e formulário manual permanece acessível enquanto API operacional. Sem câmera no web.

## Segurança rc7
API interna versionada; TLS, autenticação por sessão e dispositivo, RBAC e autorização por objeto/site, schemas allowlist, limites de payload, rate limit e idempotência por ator/objeto. Negar endpoints OCR ao fluxo mobile por credencial/escopo de canal e autorização no servidor, não por header fornecido pelo cliente. Nunca retornar segredo ou caminho físico. Conector futuro usa identidade própria e contrato de fila/API com operações permitidas, sem acesso SQL; sem endpoints públicos ou callback externo. AT65–88.

## rc8 — compatibilidade de contrato
Versionar API e schemas; preferir adições opcionais e validar servidor independentemente. Mudança incompatível exige nova versão, coexistência aprovada (N/N-1 proposta), testes de contrato e aviso ao cliente. Cliente obsoleto mantém fila local; servidor não confirma gravação inexistente. [Ciclo](update-lifecycle.md).

## Contrato do painel e idempotência

GET /api/v1/dashboard aplica identidade e escopo de unidade no servidor. Retorna instante de geração, fuso, cobertura conhecida, pendências e estado documental. Uma consulta sem resultados é distinta de uma consulta indisponível. Em reconexão ou expiração, revalidar a sessão antes de mostrar dados. A chave eventId permanece estável após timeout. O cliente pode reenviar evento e evidência separadamente. Cada resultado distingue aceitação do evento, persistência da foto e baixa completa. Testar contrato com fixtures comuns em Kotlin e Python.
