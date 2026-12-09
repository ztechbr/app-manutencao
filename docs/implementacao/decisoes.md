# Divergências e decisões pendentes da implementação

Conforme [create.md](../../create.md): em conflito material, registrar, seguir com o trabalho independente e pedir
decisão somente do ponto bloqueado. Itens **D** foram resolvidos pela regra de precedência (constituição,
requisitos vigentes e ADR mais recente prevalecem sobre changelog e textos anteriores). Itens **P** aguardam decisão.

## Divergências resolvidas na implementação

| ID | Divergência | Decisão aplicada |
|---|---|---|
| D-01 | ADR-005 diz "nenhuma etapa de compilação de frontend"; ADR-007 (rc13) exige Tailwind compilado | ADR-007 prevalece: CLI standalone v4.3.5 com hash fixado, sem Node/npm/CDN (`tools/build_css.py`) |
| D-02 | Design system Stitch referencia Inter via Google Fonts e Material Symbols por CDN | Sem recursos externos (CSP `self`). Pilha `Inter, system-ui…`: Inter só se instalada localmente; ícones substituídos por texto de estado. Empacotar Inter/ícones depende de P-05 |
| D-03 | `spec.md` repete o identificador US07 | Rastreabilidade usa os RF/AT; IDs não renumerados |
| D-04 | `plan.md` cita PoC "nos dois SOs"; ADR-001 define Android apenas | ADR-001 prevalece; nada de iOS |
| D-05 | CHANGELOG rc8 cita `check-source-lines.mjs`; o pacote traz `tools/check_source_lines.py` | Usado o guard Python (rc11), sem Node |
| D-06 | `docs/web-app.md`/README rc6 colocam ranking e revisão no navegador | Ranking web roda no servidor com o mesmo contrato (`contracts/ranking.md`) para não enviar o catálogo de pessoas ao navegador (docs/security.md: sem cache persistente de dados pessoais). Revisão continua no navegador. Reverter se a TI preferir ranking em JS |
| D-07 | Contrato de evento não tinha instante de registro no aparelho; a quarentena por concessão offline precisava dele | Adicionado `recordedAt` ao envelope (fora do hash de conteúdo); `occurredAt` continua sendo o instante de negócio. Registrar em `docs/api-contracts.md` na próxima revisão |
| D-08 | UUID como tipo nativo | Armazenado como `String(36)` (TEXT no SQLite) |
| D-09 | Web sem JavaScript próprio | Polling do OCR por formulário (sem script), compatível com CSP `script-src 'self'` |
| D-10 | Android 16/AndroidX atuais exigem compileSdk 37 e AGP 9.4 exige Gradle ≥ 9.6 | compileSdk 37, targetSdk 36, minSdk 28; wrapper Gradle 9.6.0 |
| D-11 | Login mobile informa o identificador do dispositivo digitado | Simulação do provisionamento MDM. No piloto, o ID vem do MDM/provisionamento, não do usuário (P-03) |
| D-12 | Constituição/RNF15 limitavam arquivos a 300 linhas (alerta 250); o protótipo Stitch `dashboard_bloqueios_e_force/code.html` (342) e o schema gerado pelo Room `AppDatabase/1.json` (615) excediam | Responsável técnico decidiu em 03/12/2026 elevar o limite para 3000 linhas (alerta 2500), em vez de exclusões por caminho. Atualizados constituição, RNF15, AT89, engineering-standards, README, checklists, update-lifecycle e `tools/check_source_lines.py` (antiga P-06) |
| D-13 | Referência de implantação é o Windows Server 2019 da fábrica (ADR-004, architecture); o responsável técnico pediu publicação via Dockerfile no Easypanel | [ADR-008](../adr/ADR-008.md) adiciona a imagem como alvo **complementar** para demonstração/homologação; ADR-004 continua válido para a fábrica. Exposição externa depende de P-10 |
| D-14 | Endereço do servidor era fixo no build e, no piloto, vem do MDM (P-03); o Easypanel exige apontar o app para outro endereço | Tela "Servidor" no login: só HTTPS em release, teste de `/api/v1/health`, troca só sem sessão e sem pendências, apaga os dados do servidor anterior. No piloto, travar o endereço pelo MDM (configuração gerenciada) |
| D-15 | Constituição, ADR-004 e resposta 16 dos esclarecimentos fixavam SQL Server Express como banco central | Responsável técnico decidiu em 03/12/2026 usar SQLite no servidor ([ADR-009](../adr/ADR-009.md)). Emendados constituição, ADR-004 (parcialmente substituído), plano, tarefas, checklists e documentos de apoio; removidos `pyodbc`, `WITH_MSSQL`, backup SQL Server e a suíte SQL Server. A antiga P-07 (certificado do SQL Server) deixa de existir |
| D-16 | A tela "Servidor" (D-14) abria para qualquer pessoa no login, sem MDM que travasse o endereço | Responsável técnico decidiu em 08/12/2026 exigir a senha da TI antes da tela ([ADR-010](../adr/ADR-010.md)). Padrão `TICONFIG$`, só o SHA-256 no build, 5 tentativas e bloqueio de 60 s. A TI deve gerar o build do piloto com senha própria |

## Decisões pendentes (bloqueiam piloto, não o protótipo)

| ID | Ponto bloqueado | Quem decide | Efeito atual |
|---|---|---|---|
| P-01 | Modelo PP-OCRv5/HTR convertido para ONNX, licença, hash e métricas D10/D12 (T005/T006/T028) | Manutenção + TI | Mobile e worker retornam "modelo não provisionado"; entrada manual é o caminho validado |
| P-02 | Homologação dos modelos de ficha MECÂNICO e FORCE | Segurança do Trabalho | Aceitos como `-prototipo`, identificados na interface |
| P-03 | MDM, provisionamento de dispositivo, assinatura de release e canal de distribuição | TI | APK apenas debug; ID do dispositivo informado manualmente no emulador |
| P-04 | Homologar Python 3.14 (ambiente usado) ou fixar outra versão suportada pela TI | TI | `requires-python >= 3.14`; lock em `requirements.lock.txt` |
| P-05 | Licença e empacotamento local da fonte Inter e de ícones aprovados | TI/Jurídico | Fonte do sistema como alternativa |
| P-10 | Onde o Easypanel roda e se a API/web/painel podem ficar acessíveis fora da rede corporativa. A [baseline](../cybersecurity-baseline.md) diz "API/dashboard não são publicados" e nega conexões novas vindas da nuvem ([ADR-008](../adr/ADR-008.md)) | TI (Segurança) | Imagem pronta; uso fora da intranet restrito a dados sintéticos |
| P-08 | RPO/RTO, retenção de fotos e temporários de upload, local dos backups | TI + DPO | Backup/restauração funcionam; metas não medidas contra valores aprovados |
| P-09 | Política de sessão/MFA de administradores e integração AD | TI | Senha local Argon2id com bloqueio por tentativas; AD é futuro (T025) |
