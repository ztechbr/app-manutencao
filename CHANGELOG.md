# Alterações

## 0.4.0-mvp · 09/12/2026
- `DockerFile_controle` e `DockerFile_dashboard`: um Dockerfile por serviço para o Easypanel, com o papel fixado na imagem; o painel não carrega mais o backend. README, operação e ADR-008 atualizados. Build ainda não executado (Docker Desktop sem resposta).
- ADR-010: senha da TI (padrão `TICONFIG$`) antes da tela "Servidor" do app Android; 4 testes unitários.
- Build debug do Android aceita HTTP para servidor na rede local; release continua só HTTPS.
- README: seção sobre como a IA apoiou o projeto, em formato de apresentação.

## 0.3.0-mvp · 03/12/2026
- ADR-009: banco central do servidor passa de SQL Server Express para SQLite, por decisão do responsável técnico. Constituição, ADR-004 (parcialmente substituído), plano, tarefas, checklists e documentos de apoio emendados (D-15).
- SQLite de servidor: WAL, `synchronous=FULL`, `busy_timeout`, `foreign_keys` e `BEGIN IMMEDIATE` em toda unidade de trabalho. Corrige perda de atualizações concorrentes que a configuração SQLite anterior permitia.
- Backup com `PRAGMA integrity_check` na cópia e antes de restaurar.
- Removidos `pyodbc`, `WITH_MSSQL` no Dockerfile, backup `BACKUP DATABASE` e a suíte de testes contra SQL Server; P-07 encerrada.
- Validado: 81 testes Python (3 novos de SQLite de servidor), lint, tipos, guard de linhas e imagem Docker.

## 0.2.0-mvp · 03/12/2026
- ADR-008: `Dockerfile` com imagem única (API/web, painel, worker OCR) para Docker/Easypanel, usuário sem privilégio, healthcheck, volume `/data` e `gen-keys --print`; validado em Docker Desktop.
- `executar.bat` para demonstração local no Windows.
- Android: tela "Servidor" para configurar o servidor remoto (HTTPS, teste de conexão, troca só sem pendências); validada no emulador.
- Novas decisões D-13, D-14 e pendência P-10 (exposição fora da intranet).

## 0.1.1-mvp · 03/12/2026
- Limite de linhas por arquivo elevado de 300 (alerta 250) para 3000 (alerta 2500) por decisão do responsável técnico: constituição, RNF15, AT89, normas, README e guard atualizados (D-12, antiga P-06).

## 0.1.0-mvp (implementação sintética) · 03/12/2026
- Primeira implementação a partir da rc13: domínio e contratos compartilhados (Python e Kotlin com os mesmos vetores), API FastAPI com SQLAlchemy/Alembic (SQLite e SQL Server 2022), web operacional Jinja2 (W01–W08 e administração), painel Streamlit somente leitura, worker OCR do PC, app Android Kotlin/Compose com Room/SQLCipher, outbox e WorkManager, backup/restauração conjunta e Tailwind v4.3.5 standalone.
- Validado: 77 testes Python (SQLite), suíte backend no SQL Server 2022 em contêiner, testes de contrato Kotlin, APK debug e fluxo integrado no emulador Android 14 (abertura, foto, outbox, sync idempotente, DESBLOQUEIO, foto final, modo avião e reinício).
- Não validado: reconhecimento embarcado e OCR do PC (modelo não aprovado), aparelho físico, MDM, PKI, release assinado, carga, pentest e ambiente da fábrica. Divergências e pendências em `docs/implementacao/decisoes.md`. Não autoriza uso industrial.

## 1.0-rc13
- Tailwind CSS standalone para PC e dashboard, ADR-007, índice de referências, manutenção documental e roteiro create.md.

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
- Mantidos IA embarcada, matrícula, metas D10, dashboard e integração futura. Sem implementação ou testes executados.

## 1.0-rc4
- Reconhecimento assistido pelos catálogos locais; matrícula de quatro dígitos textual, busca por nome e TAG, botões de sugestões e digitação/proposta.
- RF20, RN09, D11, T026 e AT41–48; modelo de dados, prompts, sync, arquitetura, segurança e rastreabilidade atualizados.
- Preservadas as regras rc2 do dashboard e rc3 de IA embarcada, metas de adoção e integração futura. Algoritmo, quantidade inicial de sugestões e limiares são propostas a testar. Sem código ou testes executados.

## 1.0-rc3
- Decisão Q12 substituída: reconhecimento obrigatório no próprio dispositivo, sem servidor.
- Princípio VIII: rapidez, simplicidade e adoção; RF05 P1 e D10.
- Candidato principal PP-OCRv5 Mobile Latin; modelos e frameworks sujeitos à PoC.
- Testes AT36–40, metas propostas, arquitetura, prompts e matriz atualizados.
- Mantidas regras de dashboard rc2, demais respostas, integração Maximo futura e gates de segurança.
- Documento preliminar; sem testes executados.

## 1.0-rc6
- Incluído aplicativo web operacional no PC, além do dashboard; imagem salva ou digitação, sem câmera.
- OCR/HTR servidor interno exclusivamente web. Mobile mantém inferência offline no aparelho. Ranking, revisão e validação de formato no navegador, persistência central pela API.
- RF22/RF23/RN11, D12/P13, T028–T030, AT57–64 e novo docs/web-app.md. Mesmas regras de domínio e visibilidade; integração Maximo futura. Nenhum código/teste executado.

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
