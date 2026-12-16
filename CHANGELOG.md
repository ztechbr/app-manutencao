# Alterações

## Teste em campo · 15/12/2026 (proposta, aguarda revisão e pull request)
Ajustes feitos por Ricardo Fujihara num Samsung Galaxy A32, contra o servidor publicado, a partir da 0.7.0 (commit acf1106). Só o app Android e a documentação mudaram; o servidor não foi alterado. Todos os itens foram testados na tela, inclusive em modo avião.
- **ADR-029: lista de cartões aguardando desbloqueio.** Em "Localizar cartão", sem digitar nada, o app lista os cartões com abertura registrada, do mais recente ao mais antigo.
- **ADR-030: campo "Eletricista" (executor).** Disponível na abertura e no desbloqueio. O nome do campo no contrato continua `executor`; o site e o painel ainda mostram "executor".
- **ADR-031: desbloqueio sem foto.** O botão passa a "Finalizar sem foto" e pede nova confirmação; a baixa continua pendente (ADR-005).
- **ADR-032: Voltar e Cancelar.** "Voltar" na conferência não cai mais na tela transitória "Lendo ficha"; novos botões "Cancelar abertura" e "Cancelar desbloqueio".
- **ADR-033: busca de TAG com catálogo grande (cerca de 8.700 TAGs).** Cancela a busca anterior e espera 250 ms; ordena só as correspondências diretas quando já bastam; mantém as TAGs em memória; pula comparações de tamanhos incompatíveis.
- **ADR-034: foto final depois do desbloqueio.** Botão "Tirar foto final" em "Detalhe do cartão"; o servidor confirma a baixa quando a foto chega.
- **ADR-035: sincronização completa dos cadastros.** O app continua pedindo páginas enquanto o cursor avança. Achado no servidor: `catalog.delta` responde `hasMore = false` quando só um tipo de cadastro tem mais de 500 registros pendentes.
- **Logo e ícone do app** (cadeado com furo de chave): `assets/logo/` e ícone adaptativo do Android. Não é decisão de arquitetura, por isso não tem ADR.
- **Spec e kit:** RF28–RF30, RNF19, AT116–AT122; emendas e notas nos ADR-005, 008, 009, 013 e 024; P17, P24 e P23 atualizadas; plano, tarefas, rastreabilidade e registro de tarefas. A PoC da ficha (ADR-020) fica para implementação futura. Cópias dos arquivos antigos em `docsbkp/`.
- **Scripts do banco** (`ScriptsBD/`): criação dos objetos em SQLite (em uso, idêntico às migrations), PostgreSQL e SQL Server (para migração futura, não executados em servidor).
- **`executar.sh`:** equivalente ao `executar.bat` para macOS e Linux (segundo plano, logs em `var/logs/`, `./executar.sh parar`).
- **Apresentação curta** (`slides/apresentacao-10min.*`, 13 slides, com print do app e anexo MER).
- **Para o Zaroni:** corrigir `hasMore` em `backend/maximolock/services/catalog.py` (consultar `limit + 1` por tipo) e, se quiser, trocar "executor" por "Eletricista" no site e no painel. Em `mobile/gradlew`, falta a permissão de execução no Git (`git update-index --chmod=+x mobile/gradlew`).
- Validado: `:app:assembleDebug` e `:domain:test` sem erros. Não foram criados testes automatizados novos nem executados os testes do backend. Registro completo em `docs/testes-ricardo/ALTERACOES.md`.

## 0.7.0-mvp · 10/12/2026
- **ADR-028: usuários e senhas na administração web.** Nova tela `/web/admin/usuarios` (menu "Usuários", somente ADMIN): criar usuário, editar nome, perfil, unidades e ativo, redefinir senha (desbloqueia a conta). Senha de 10 a 128 caracteres com letras e números, sem conter o login, só em hash Argon2id. Mudança de acesso ou senha encerra sessões e concessões offline. O administrador não desativa nem rebaixa a si mesmo; sempre resta um ADMIN ativo. Sem exclusão. Auditoria sem senha.
- **Spec e kit:** RF27, T049, AT113–AT115; plano, esclarecimentos, segurança, rastreabilidade, operação, Spec Kit, `create.md`, README e slides (PPTX com o slide "Atualização 0.7.0") atualizados.
- Validado: 90 testes Python (3 novos), ruff, mypy strict.

## 0.6.0-mvp · 10/12/2026
- **ADR-027: exportação e importação de cadastros.** Em `/web/admin`, exportar pessoas, TAGs e departamentos em XLSX (coluna `id`, células de texto, sites do ADMIN, auditado); API `GET /api/v1/admin/exports/{kind}`. A importação passa a atualizar quando a chave já existe (`id`, senão chave natural), com nova versão, novo `seq` e auditoria do antes e depois; `status` OFICIAL/INATIVO opcional. Novas validações: chave repetida no arquivo, colunas ausentes, ciclo de TAG e matrícula ambígua. Pai de TAG pode vir numa linha anterior do mesmo arquivo.
- **Emenda do ADR-020: PoC de OCR com ficha modelo.** Campos fixos em português (NÚMERO DO BLOQUEIO, DEPTO, NOME DA PESSOA, TAG, OPERADOR, ELETRICISTA, DATA, HORA, NR LACRE; desbloqueio: SOLICITANTE, ELETRICISTA, DATA, HORA). Layout versionado e alterável com os mesmos campos: `contracts/ficha-layout.json`, ficha `ML-ELE-L1` em `docs/poc-ficha/` e gerador `tools/render_ficha.py`.
- **Spec e kit:** RF25, RF26, T047, T048, AT110–AT112, pendência P24; plano, rastreabilidade, dados, Spec Kit, `create.md` e README atualizados.
- Validado: 87 testes Python (6 novos), ruff, mypy strict.

## 0.5.0-mvp · 09/12/2026
- **Decisões de arquitetura em série única e cronológica.** A série vai de ADR-001 (constituição, baseline rc1) a ADR-026.
  - As decisões da especificação (antigas D01–D16, de rc1 a rc8) viraram os ADR-001 a ADR-014.
  - Os ADRs anteriores foram renumerados: 001–007 → 015–021, 008–010 → 024–026.
  - As antigas D-06 e D-07 da implementação viraram os ADR-022 e ADR-023.
  - A tabela de correspondência está em `docs/adr/README.md`.
- **Registro único** `docs/decisoes.md`. Decisões menores na série DI-01–DI-09; pendências unificadas em P01–P23, sem colisão entre a série da spec e a da implementação. `docs/implementacao/decisoes.md` foi removido; `docs/esclarecimentos.md` ficou só com as respostas do solicitante.
- **Spec consolidada:** RF24 (servidor configurável com senha da TI), RNF18 (contêiner), T043–T046 e AT107–AT109, com rastreabilidade. `recordedAt` e `grantId` documentados no contrato da API (ADR-023).
- **Referências** de `docs/referencias.md` ligadas aos ADRs: materiais de origem e briefing 0.1 no ADR-001; alternativas PaddleOCR, ML Kit e Gemma 3n no ADR-008.
- **Removido o `Dockerfile` genérico;** ficam `DockerFile_controle` e `DockerFile_dashboard`.
- **Android:** servidor padrão `https://utfpr-api.jd0rwz.easypanel.host` (`-Pmaximolock.apiBaseUrl`).
- **Web:** cartões espremidos corrigidos (`max-w-form` e `max-w-panel`, emenda do ADR-021).
- **README:** usuários e senhas de demonstração e cadastro de dispositivos.
## 0.4.0-mvp · 09/12/2026
- `DockerFile_controle` e `DockerFile_dashboard`: um Dockerfile por serviço para o Easypanel, com o papel fixado na imagem; o painel não carrega mais o backend. README, operação e ADR-024 atualizados. Build ainda não executado (Docker Desktop sem resposta).
- ADR-026: senha da TI (padrão `TICONFIG$`) antes da tela "Servidor" do app Android; 4 testes unitários.
- Build debug do Android aceita HTTP para servidor na rede local; release continua só HTTPS.
- README: seção sobre como a IA apoiou o projeto, em formato de apresentação.

## 0.3.0-mvp · 03/12/2026
- ADR-025: banco central do servidor passa de SQL Server Express para SQLite, por decisão do responsável técnico. Constituição, ADR-018 (parcialmente substituído), plano, tarefas, checklists e documentos de apoio emendados (ADR-025).
- SQLite de servidor: WAL, `synchronous=FULL`, `busy_timeout`, `foreign_keys` e `BEGIN IMMEDIATE` em toda unidade de trabalho. Corrige perda de atualizações concorrentes que a configuração SQLite anterior permitia.
- Backup com `PRAGMA integrity_check` na cópia e antes de restaurar.
- Removidos `pyodbc`, `WITH_MSSQL` no Dockerfile, backup `BACKUP DATABASE` e a suíte de testes contra SQL Server; P07 encerrada.
- Validado: 81 testes Python (3 novos de SQLite de servidor), lint, tipos, guard de linhas e imagem Docker.

## 0.2.0-mvp · 03/12/2026
- ADR-024: `Dockerfile` com imagem única (API/web, painel, worker OCR) para Docker/Easypanel, usuário sem privilégio, healthcheck, volume `/data` e `gen-keys --print`; validado em Docker Desktop.
- `executar.bat` para demonstração local no Windows.
- Android: tela "Servidor" para configurar o servidor remoto (HTTPS, teste de conexão, troca só sem pendências); validada no emulador.
- Novas decisões ADR-024, ADR-024 e pendência P23 (exposição fora da intranet).

## 0.1.1-mvp · 03/12/2026
- Limite de linhas por arquivo elevado de 300 (alerta 250) para 3000 (alerta 2500) por decisão do responsável técnico: constituição, RNF15, AT89, normas, README e guard atualizados (ADR-014, antiga P20).

## 0.1.0-mvp (implementação sintética) · 03/12/2026
- Primeira implementação a partir da rc13: domínio e contratos compartilhados (Python e Kotlin com os mesmos vetores), API FastAPI com SQLAlchemy/Alembic (SQLite e SQL Server 2022), web operacional Jinja2 (W01–W08 e administração), painel Streamlit somente leitura, worker OCR do PC, app Android Kotlin/Compose com Room/SQLCipher, outbox e WorkManager, backup/restauração conjunta e Tailwind v4.3.5 standalone.
- Validado: 77 testes Python (SQLite), suíte backend no SQL Server 2022 em contêiner, testes de contrato Kotlin, APK debug e fluxo integrado no emulador Android 14 (abertura, foto, outbox, sync idempotente, DESBLOQUEIO, foto final, modo avião e reinício).
- Não validado: reconhecimento embarcado e OCR do PC (modelo não aprovado), aparelho físico, MDM, PKI, release assinado, carga, pentest e ambiente da fábrica. Divergências e pendências em `docs/decisoes.md`. Não autoriza uso industrial.

## 1.0-rc13
- Tailwind CSS standalone para PC e dashboard, ADR-021, índice de referências, manutenção documental e roteiro create.md.

## 1.0-rc12
- Incorporados sistema visual, 28 protótipos e critérios AT103 a AT105.

## 1.0-rc11 · 02/12/2026
- Web operacional no FastAPI com Jinja2, CSS e JavaScript local. Guard de linhas em Python. Desenvolvimento, build, CI e implantação dispensam Node.js.

## 1.0-rc10 · 02/12/2026
- Revisão integral de arquitetura. Seis ADRs, Android nativo, persistência Room, API FastAPI e dashboard Streamlit. Web operacional e SQL Server Express preservados. iOS retirado do MVP sob premissa de frota Android.
- Acrescentados AT101–102 ao plano de aceitação. Não houve implementação nem homologação de aplicativo. Seções anteriores registram decisões históricas.

## 1.0-rc9 — 02/12/2026
- Padronizada a nomenclatura DESBLOQUEIO em toda a documentação, estados e propriedades de contrato preliminares, em alinhamento à terminologia da fábrica.
- Mantidos IDs de requisitos/tarefas/testes, regras de negócio, segurança, arquitetura e escopo.
- Corrigida referência desatualizada do prompt inicial aos nove princípios e à escolha do framework: permanecem os onze princípios e React Native/TypeScript da rc8.
- Nenhum código de aplicação ou migração executado; não houve homologação de software.


## 1.0-rc5
- Hierarquia de TAGs informada: área, equipamento/grupo, dispositivo; validação estrutural e ranking local; filtros e escopo documental sem cascata.
- RF21, RN10, P12, T027 e AT49–56; novo docs/tag-hierarchy.md.
- Mantidos IA embarcada, matrícula, metas ADR-008, dashboard e integração futura. Sem implementação ou testes executados.

## 1.0-rc4
- Reconhecimento assistido pelos catálogos locais; matrícula de quatro dígitos textual, busca por nome e TAG, botões de sugestões e digitação/proposta.
- RF20, RN09, ADR-009, T026 e AT41–48; modelo de dados, prompts, sync, arquitetura, segurança e rastreabilidade atualizados.
- Preservadas as regras rc2 do dashboard e rc3 de IA embarcada, metas de adoção e integração futura. Algoritmo, quantidade inicial de sugestões e limiares são propostas a testar. Sem código ou testes executados.

## 1.0-rc3
- Decisão Q12 substituída: reconhecimento obrigatório no próprio dispositivo, sem servidor.
- Princípio VIII: rapidez, simplicidade e adoção; RF05 P1 e ADR-008.
- Candidato principal PP-OCRv5 Mobile Latin; modelos e frameworks sujeitos à PoC.
- Testes AT36–40, metas propostas, arquitetura, prompts e matriz atualizados.
- Mantidas regras de dashboard rc2, demais respostas, integração Maximo futura e gates de segurança.
- Documento preliminar; sem testes executados.

## 1.0-rc6
- Incluído aplicativo web operacional no PC, além do dashboard; imagem salva ou digitação, sem câmera.
- OCR/HTR servidor interno exclusivamente web. Mobile mantém inferência offline no aparelho. Ranking, revisão e validação de formato no navegador, persistência central pela API.
- RF22/RF23/RN11, ADR-011/P13, T028–T030, AT57–64 e novo docs/web-app.md. Mesmas regras de domínio e visibilidade; integração Maximo futura. Nenhum código/teste executado.

## 1.0-rc7
- React Native oficial; PoC direcionada a IA, versões, desempenho e segurança.
- Princípio IX, Maximo cloud futuro com conector segregado, intranet deny-default, isolamento OT, segurança mobile/web, supply chain, LGPD e gates.
- Novos documentos technology-stack.md, ai-embedded-limits.md, cybersecurity-baseline.md; RNF09–14, T031–37, AT65–88 (85–88 futuros).
- Preservados dashboard, hierarquia TAG, matrículas, OCR mobile offline e web interno. Não houve implantação, benchmark, auditoria corporativa ou alteração PowerPoint.

## 1.0-rc8
- Princípios X/XI: código limpo, máximo 300 linhas físicas, alerta 250, guard CI; arquitetura inspirada no Ela Resolve; atualização segura e verificável.
- Novos docs engineering-standards.md e update-lifecycle.md; RNF15–17, T038–42, AT89–100, P20/P21 e prompts. Guard executável ilustrativo em tools/check-source-lines.mjs.
- Mantidos requisitos rc7, segurança, IA local e web, dashboard, Maximo cloud futuro. Sem código de produto, implantação ou testes de aplicativo; não atualizado PowerPoint.
- Validação isolada do guard em fixtures de 249/250/300/301 linhas: resultado esperado observado; sem alegação de testes de produto.
