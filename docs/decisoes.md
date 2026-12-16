# Registro de decisões e pendências

Fonte única de decisões e pendências do Maximo Lock, da baseline da especificação até a implementação.

| O quê | Onde |
|---|---|
| Princípios que prevalecem sobre tudo | [constituição](../.specify/memory/constitution.md) ([ADR-001](adr/ADR-001.md)) |
| Decisões de arquitetura (série única e cronológica) | [docs/adr](adr/README.md): ADR-001 a ADR-035 |
| Decisões menores de implementação | Tabela **DI** abaixo |
| Pendências que bloqueiam piloto ou produção | Tabela **P** abaixo (série única P01–P24) |
| Respostas do solicitante (entrada, não decisão técnica) | [esclarecimentos](esclarecimentos.md) |

Em caso de conflito, a constituição e os requisitos vigentes prevalecem, seguidos do ADR mais recente, que prevalece sobre textos anteriores e sobre o changelog. Nenhuma pendência deve ser inventada por agente.

## Decisões menores de implementação (DI)

Resolvidas na implementação 0.1.0 (03/12/2026) pela regra de precedência. Não mudam a arquitetura.

| ID | Antigo | Situação encontrada | Decisão aplicada |
|---|---|---|---|
| DI-01 | D-01 | ADR-019 dizia "nenhuma etapa de compilação de frontend", mas o ADR-021 (rc13) exige Tailwind compilado | O ADR-021 prevalece: CLI standalone v4.3.5 com hash fixado, sem Node, npm ou CDN (`tools/build_css.py`) |
| DI-02 | D-02 | O design system Stitch referencia a fonte Inter pelo Google Fonts e os ícones Material Symbols por CDN | Nenhum recurso externo (CSP `self`). Fontes `Inter, system-ui…`: a Inter só aparece se estiver instalada localmente. Ícones trocados por texto de estado. Empacotar fonte e ícones depende de P22 |
| DI-03 | D-03 | `spec.md` repete o identificador US07 | A rastreabilidade usa RF e AT; os IDs não foram renumerados |
| DI-04 | D-04 | `plan.md` cita PoC "nos dois SOs", mas o ADR-015 define só Android | O ADR-015 prevalece; nada de iOS |
| DI-05 | D-05 | O changelog da rc8 cita `check-source-lines.mjs`, mas o pacote traz `tools/check_source_lines.py` | Usado o guard em Python (rc11), sem Node |
| DI-06 | D-08 | UUID como tipo nativo do banco | Guardado como `String(36)` (TEXT no SQLite) |
| DI-07 | D-09 | Web sem JavaScript próprio | Acompanhamento do OCR por formulário, sem script, compatível com CSP `script-src 'self'` |
| DI-08 | D-10 | Android 16 e o AndroidX atual exigem compileSdk 37, e o AGP 9.4 exige Gradle 9.6 ou mais | compileSdk 37, targetSdk 36, minSdk 28; wrapper Gradle 9.6.0 |
| DI-09 | D-11 | No login mobile, o identificador do dispositivo é digitado | Simula o provisionamento por MDM. No piloto, o ID vem do MDM, não do usuário (P14) |

As demais decisões da implementação viraram ADR:

| Antiga | ADR |
|---|---|
| D-06 | [ADR-022](adr/ADR-022.md) |
| D-07 | [ADR-023](adr/ADR-023.md) |
| D-12 | [ADR-014](adr/ADR-014.md) |
| D-13, D-14 | [ADR-024](adr/ADR-024.md) |
| D-15 | [ADR-025](adr/ADR-025.md) |
| D-16 | [ADR-026](adr/ADR-026.md) |

## Pendências (P01–P24)

Bloqueiam piloto ou produção, não o protótipo com dados fictícios. A situação reflete a implementação 0.7.0 e o teste em campo de 15/12/2026.

| ID | Pendente | Quem decide | Bloqueia | Situação atual |
|---|---|---|---|---|
| P01 | Modelos físicos de ficha MECÂNICO e FORCE: campos, permissões, prazos e regras | Manutenção, Segurança | Homologação desses módulos | Aceitos como `-prototipo`, identificados na interface |
| P02 | Procedimento formal offline, fluxo de OS prévia, aprovação por trabalhador autorizado | Segurança, Manutenção | Uso operacional | Aberta |
| P03 | Matriz de permissões por papel, identidade offline, expiração, revogação e recuperação | TI, Segurança | Piloto | Perfis OPERADOR, CONSULTA e ADMIN implementados como proposta |
| P04 | Versão real do Maximo Manage/MAS (informada 9.2.7, não verificada), site, TAG, centros de custo, campos e workflow de OS | Admin Maximo | Integração real | Aberta (Maximo fora do MVP, [ADR-002](adr/ADR-002.md)) |
| P05 | Retenção, descarte, backups, RPO/RTO, acesso a fotos e LGPD; local dos backups e retenção de temporários de upload | TI, Segurança, DPO | Piloto real | Backup e restauração funcionam com `integrity_check`; metas não medidas contra valores aprovados |
| P06 | Dispositivos, versões mínimas, RAM, volume de fichas e aprovação das metas da PoC | TI, Produto | Escolha final mobile/HTR | Aberta |
| P07 | Capacidade, rede/TLS, hospedagem e monitoramento do servidor | TI | Implantação | A parte de versão e certificado do SQL Server foi encerrada pelo [ADR-025](adr/ADR-025.md) |
| P08 | TV: necessidade, atualização, modo leitura e dados permitidos | Produto | Só o recurso de TV | Aberta |
| P09 | Escopo de unicidade do serial, reutilização de cartões, campos faltantes e reabertura documental | Manutenção | Homologação | Aberta |
| P10 | SLA de sincronismo, atualização do dashboard, tamanho de fotos, volume e janela da credencial offline | TI, Produto | Critérios de produção | Aberta |
| P11 | Tratamento da OS por tipo; regra de encerramento e evidências exigidas | Manutenção, Maximo | Integração real | Aberta |
| P12 | Exemplos reais de TAG, exceções, tamanho mínimo do sufixo, escopo de site, mapeamento Maximo | Automação, Manutenção, Maximo | Validador definitivo de TAG | Validador estrutural com vetores fictícios ([ADR-010](adr/ADR-010.md)) |
| P13 | Navegadores suportados, CPU/RAM e concorrência do worker OCR, limites de upload, SLA web, rascunhos | TI, Produto | Homologação web | Aberta |
| P14 | Inventário Android, OS mínimos, MDM, distribuição, certificados, sessão offline (proposta 12 h); provisionamento do dispositivo, assinatura de release e endereço do servidor pelo MDM | TI, Manutenção | Piloto mobile | APK só debug; ID do dispositivo digitado (DI-09); endereço configurável com senha da TI ([ADR-026](adr/ADR-026.md)) |
| P15 | Zonas, firewall, PKI, identidade, MFA, SIEM, EDR, backups, hardening; sessão e MFA de administradores; integração AD | TI, OT | Homologação | Senha local Argon2id com bloqueio por tentativas; AD é futuro (T025) |
| P16 | Contrato Maximo em nuvem, tenant, região, autenticação, conectividade, dados permitidos | TI, DPO, Maximo | Integração futura | Aberta |
| P17 | Versões homologadas de Kotlin/Compose, ONNX Runtime, Python e dependências; modelo PP-OCRv5/HTR em ONNX com licença, hash e métricas | Engenharia, TI, Manutenção | Piloto | Python 3.14 em uso, ainda não homologado; mobile e worker respondem "modelo não provisionado". Em campo (15/12/2026) o caminho validado é a entrada manual assistida pelos catálogos locais; sem modelo, sem métricas e sem corpus. A escolha do motor segue aberta ([ADR-008](adr/ADR-008.md), emenda de 15/12/2026, e [ADR-013](adr/ADR-013.md)). A PoC do [ADR-020](adr/ADR-020.md) fica para implementação futura |
| P18 | Classificação dos dados, base legal, retenção de fichas, caches e backups, descarte e resposta a incidentes | DPO, Jurídico, Segurança | Piloto | Aberta |
| P19 | Política interna de segurança, critérios de pentest/ASVS/MASVS, tratamento de riscos, migração do Windows Server | TI, OT | Produção | Aberta |
| P20 | Estrutura do código, exclusões de arquivos gerados, guard de CI, formatter/lint e metas de cobertura | Engenharia, TI | Piloto | Limite de linhas resolvido pelo [ADR-014](adr/ADR-014.md); ruff, mypy strict e guard ativos; metas de cobertura abertas |
| P21 | Cadência de vulnerabilidades, matriz de versões, compatibilidade offline, migração, recuperação e critérios de release | TI, Engenharia, Manutenção | Piloto e produção | Aberta |
| P22 | Licença e empacotamento local da fonte Inter e dos ícones aprovados | TI, Jurídico | Visual final | Fonte do sistema como alternativa (DI-02) |
| P23 | Onde o Easypanel roda e se API, web e painel podem ficar acessíveis fora da rede corporativa ([ADR-012](adr/ADR-012.md) proíbe publicação externa) | TI (Segurança) | Uso de dados reais fora da intranet | Publicado no Easypanel com dados fictícios e, no teste em campo de 15/12/2026, nomes abreviados e TAGs no padrão das cimenteiras ([ADR-024](adr/ADR-024.md), nota de 15/12/2026) |
| P24 | Aprovação da ficha modelo de OCR (layout `ML-ELE-L1` ou sucessor com os mesmos campos): impressão, formato, material, campos obrigatórios e convivência com as fichas atuais | Manutenção, Segurança | Uso da ficha modelo em campo | Layout proposto e ficha imprimível, sem registro de impressão, uso em campo nem aprovação. A ficha atual (vermelha, "PERIGO") continua valendo; a PoC fica para implementação futura ([ADR-020](adr/ADR-020.md), emenda de 10/12/2026) |

## Correspondência de identificadores antigos

Até 09/12/2026, havia três séries de decisões e duas de pendências que colidiam entre si (D10 ≠ D-10, P10 ≠ P-10). Os números antigos aparecem em commits e versões anteriores do changelog.

| Série antiga | Onde ficava | Agora |
|---|---|---|
| D01–D16 (especificação, rc1–rc8) | `docs/esclarecimentos.md` | D01, D02, D09 → [ADR-003](adr/ADR-003.md) · D03 → [ADR-004](adr/ADR-004.md) · D04, D05 → [ADR-007](adr/ADR-007.md) · D06 → [ADR-005](adr/ADR-005.md) · D07, D08 → [ADR-006](adr/ADR-006.md) · D10 → [ADR-008](adr/ADR-008.md) · D11 → [ADR-009](adr/ADR-009.md) · D12 → [ADR-011](adr/ADR-011.md) · D13 → [ADR-013](adr/ADR-013.md) · D14 → [ADR-002](adr/ADR-002.md) · D15 → [ADR-012](adr/ADR-012.md) · D16 → [ADR-014](adr/ADR-014.md) |
| D-01–D-16 (implementação) | `docs/implementacao/decisoes.md` (removido) | DI-01–DI-09 ou ADR, conforme as tabelas acima |
| ADR-001–ADR-010 (até 08/12/2026) | `docs/adr` | Ver a [tabela de renumeração](adr/README.md#renumeração-de-09122026) |
| P01–P21 (especificação) | `docs/esclarecimentos.md` | Mesmos números, nesta tabela |
| P-01–P-10 (implementação) | `docs/implementacao/decisoes.md` (removido) | P-01 → P17 · P-02 → P01 · P-03 → P14 · P-04 → P17 · P-05 → P22 · P-06 → P20 (resolvida pelo ADR-014) · P-07 → P07 (encerrada pelo ADR-025) · P-08 → P05 · P-09 → P15 · P-10 → P23 |
