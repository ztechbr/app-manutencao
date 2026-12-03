# Decisões e pendências

## 23 respostas consolidadas

| Nº | Tema | Resposta |
|---|---|---|
| 1 | Tipos | Elétrico, mecânico e FORCE |
| 2 | OS por cartão | Uma OS por cartão; associação exclusiva proposta coerente com 1:1 |
| 3 | Mesmo equipamento | Vários bloqueios simultâneos |
| 4 | Momento da OS | Criação prévia ou vínculo com OS existente |
| 5 | Contingência | Registro local e procedimento formal da empresa |
| 6 | Usuários | Eletricistas, operadores e solicitantes autorizados |
| 7 | Autenticação | Login próprio inicial; AD futuro |
| 8 | Cadastro ausente | Provisório sujeito a validação |
| 9 | Carga de cadastros | CSV/Excel e cadastro web |
| 10 | Lacre | Opcional |
| 11 | Dispositivos | Celulares e tablets corporativos e PCs autorizados na intranet (rc6) |
| 12 | IA | Mobile exclusivamente embarcado (rc3); web PC exclusivamente no servidor corporativo para OCR/HTR (rc6) |
| 13 | Framework | Android nativo conforme ADR-001. A frota para piloto requer confirmação em P14. |
| 14 | Falha de IA | Preenchimento manual; fotografar ou anexar imagem; propor novo item |
| 15 | Servidor | Windows Server 2019 |
| 16 | Banco central | SQLite (alterado pelo responsável técnico em 03/12/2026, [ADR-009](adr/ADR-009.md); resposta original: SQL Server Express) |
| 17 | Televisores | A definir |
| 18 | Janela do dashboard | Todos os bloqueios elétricos, mecânicos e FORCE ativos em destaque até desbloqueio e baixa confirmada; desbloqueios confirmados em cor neutra no dia do desbloqueio e nos dois dias seguintes (hoje e dois anteriores na consulta); depois somente histórico. |
| 19 | Acesso dashboard | Todos os usuários autorizados da intranet |
| 20 | OS no desbloqueio | Atualizar/anexar ou solicitar encerramento conforme tipo de OS |
| 21 | Retenção de fotos | Definir com TI e Segurança |
| 22 | Correção após desbloqueio | Somente administrador, com auditoria |
| 23 | MVP | Aplicativo mobile e web operacional, SQLite mobile, servidor e dashboard |

## Decisões de engenharia propostas (não ratificadas)

| ID | Proposta | Validação |
|---|---|---|
| D01 | Uma OS não pode ser reutilizada por outro cartão; chave com site/organização | Produto e Maximo |
| D02 | Serial textual, chave única por tipo/site/série conforme política; UUID interno | Manutenção |
| D03 | Fuso corporativo America/Sao_Paulo; fronteira 00h civil | Produto/TI |
| D04 | ~~SQL Server Express 2022 como candidato~~ SQLite no servidor ([ADR-009](adr/ADR-009.md)); fotos fora do banco, em volume protegido | TI |
| D05 | FastAPI, SQLite ([ADR-009](adr/ADR-009.md)) e dashboard Streamlit de leitura | Hospedagem e capacidade a validar com TI |
| D06 | Fotografias inicial e final exigidas para registro documental completo; entrada manual não dispensa evidência | Segurança/Manutenção |
| D07 | Login offline somente para dispositivo e identidade previamente provisionados, com validade e revogação definidas | TI/Segurança |
| D08 | Dashboard leitura para usuários autorizados; fotos e nomes completos restritos por perfil | TI/Segurança |
| D09 | Separar confirmação documental de validação de cadastro e de aprovação de OS | Produto |
| D10 | Metas de rapidez e adoção, conforme mobile-ux-ai.md | Produto, TI e Manutenção |
| D11 | Até três sugestões iniciais, algoritmo/limiares de ranking calibrados em PoC; matrícula de quatro dígitos como texto, campo alternativo | Produto/TI/RH/Maximo |

## Pendências e gates

| ID | Pendente | Responsável sugerido | Bloqueia |
|---|---|---|---|
| P01 | Modelos físicos mecânico e FORCE, campos e permissões/autorizações, prazos e regras de acompanhamento | Manutenção/Segurança | Homologação dos respectivos módulos |
| P02 | Aprovação do procedimento formal offline e fluxo OS prévia, aprovação por trabalhador autorizado, ponto de registro físico | Segurança/Manutenção | Uso operacional |
| P03 | Matriz de permissões por papel, identidade offline, expiração, revogação e recuperação | TI/Segurança | Piloto |
| P04 | Versão real Maximo Manage/MAS (informada 9.2.7, não verificada), site, TAG, centros de custo, pessoas, campos e workflow de OS | Admin Maximo | Integração real |
| P05 | Retenção, descarte, backups, RPO/RTO, acesso a fotos e LGPD | TI/Segurança | Piloto real |
| P06 | Dispositivos, versões mínimas, RAM, volume de fichas e aprovação das metas de PoC | TI/Produto | Escolha mobile/HTR |
| P07 | Versão do SQL, capacidade, rede/TLS, serviço de hospedagem, monitoramento | TI | Implantação |
| P08 | TV: necessidade, atualização, modo leitura, dados permitidos | Produto | Apenas recurso TV |
| P09 | Escopo de unicidade do serial, reutilização de cartões, regras para campos faltantes e reabertura documental | Manutenção | Homologação |
| P10 | SLA de sincronismo, atualização do dashboard, tamanho de fotos, volume/carga e janela de credencial offline | TI/Produto | Critérios de produção |
| P11 | Decisão de tratamento da OS por tipo; regra de encerramento e evidências exigidas | Manutenção/Maximo | Integração real |

Nenhuma pendência deve ser inventada pelo agente. A lista de respostas contém decisões expressas; D01–D11 são detalhamentos propostos. O uso de TVs continua sem decisão. As fotos recebidas mostram somente um modelo de ficha; não há amostra validada para FORCE ou mecânico.

## Revisão rc3 — decisão adicional
Usabilidade e velocidade são requisitos de adoção, não melhorias futuras. D10: metas propostas de latência e teste com usuários em [mobile-ux-ai.md](mobile-ux-ai.md); validar com Produto, TI e Manutenção. Framework Kotlin/Compose escolhido; versões, modelo e bibliotecas ainda não homologados.

## Revisão rc4 — complemento do stakeholder
Reconhecimento assistido pelos cadastros de TAG e nomes de funcionários, incluindo matrícula de quatro dígitos. Sugestões em botões para resolver dúvida de TAG, nomes e demais campos catalogados, com opção de digitar item não reconhecido. Manter inferência e busca no aparelho. Matrícula opcional no formulário, sem exigir alteração da ficha de papel. Validar escopo de unicidade, cadastro legado sem matrícula, importação de zeros e mapeamento oficial com RH/Maximo (P04/P06); D11 é proposta de UX/algoritmo, não limiar homologado.

## Revisão rc5 — estrutura de TAGs informada pelo stakeholder
- Estrutura informada: área = uma letra e um dígito; equipamento/grupo = código da área seguido de uma letra e dois dígitos; dispositivo = código do equipamento seguido de ao menos uma letra e eventual sequência alfanumérica. Exemplos: `W2` (Forno 2), `N3M03` (Moinho), `N3M03LS01` (dispositivo fictício).
- Aceitar os três níveis como alvo do registro, sem exigir sufixo de dispositivo. Validar a estrutura e a existência do código separadamente. Exceções legadas, escopo por site e extensão mínima do sufixo devem ser homologados; permitir entrada manual e proposta provisória identificada.
- A hierarquia serve para busca e contexto documental. Nunca deduzir isolamento físico, aplicar FORCE, criar cartões filhos automaticamente ou propagar baixa aos níveis pai/filho. Cada cartão mantém serial, estado, evidência e relação OS próprios.
P12 — Homologar exemplos reais, exceções, tamanho mínimo do sufixo (inclusive se uma letra isolada é válida), escopo de site, vínculos e mapeamento Maximo. Responsáveis: Automação, Manutenção e administrador Maximo. Não bloqueia protótipo sintético; bloqueia homologação do validador definitivo e integração desses alvos. Filtros opcionais e nomes de campos são propostas de implementação.

## Revisão rc6 — decisão adicional do stakeholder
- PC via navegador: mesmas operações documentais autorizadas do mobile, sem câmera; imagem salva no computador ou preenchimento manual. OCR/HTR no servidor somente para o web; no mobile permanece integralmente embarcado. Interface, revisão, sugestões e validação de formato no dispositivo; API central valida e persiste. Dashboard continua consulta autorizada.
- D12 (proposta): FastAPI com Jinja2 web, contratos OpenAPI e fixtures comuns; worker interno OCR isolado, catálogo autorizado em memória de sessão, rascunho central autenticado; web conectado, sem promessa de offline. Metas web propostas: feedback ≤200 ms, OCR do arquivo selecionado até sugestões p95 ≤5 s na rede e carga homologadas; manual imediato e cancelamento. Aprovar com TI/Produto.
- P13: navegadores suportados, capacidade CPU/RAM e concorrência do worker, limites e retenção de upload temporário, SLA web, política de rascunhos e autorização por perfil. Não bloqueia protótipo sintético; bloqueia homologação web. A integração Maximo real continua futura.

## Decisões rc7
D13: Kotlin/Jetpack Compose, modelo OCR especializado candidato; metas adicionais e bibliotecas em technology-stack.md e ai-embedded-limits.md. D14: Maximo em nuvem; aplicação somente intranet, integração futura por conector segregado de saída, sem publicação externa. D15: política de defesa em profundidade proposta para aprovação, não declaração de aderência às normas internas.

| Pendência | Decisão necessária | Responsável | Gate |
|---|---|---|---|
| P14 | Inventário Android, OS mínimos, RAM/CPU, MDM, distribuição Android, certificados e sessão offline (proposta 12h, máximo a aprovar) | TI/Manutenção | piloto mobile |
| P15 | Zonas, firewall, PKI, identidade, MFA, SIEM, EDR, backups, RPO/RTO e regras de hardening internas | TI/OT | homologação |
| P16 | Contrato Maximo cloud, tenant/FQDN, região, suboperadores, autenticação, conectividade privada/allowlist, dados permitidos, transferência internacional se aplicável | TI/DPO/Maximo | integração futura |
| P17 | Versões de Kotlin/Compose, ORT, modelo e dependências; licenças, SBOM e PoC, limites de RAM e latência | Engenharia/TI | piloto |
| P18 | Classificação, base legal, retenção de fichas/caches/backups, descarte e resposta a incidentes | DPO/Jurídico/Segurança | piloto |
| P19 | Política interna de segurança, critérios de pentest/ASVS/MASVS, tratamento de riscos e migração Windows Server | TI/OT | produção |

## Decisões rc8
D16: código próprio até 300 linhas físicas, separação entre domínio e adaptadores, atualizações e validação prática obrigatórias (usuário). Alerta 250, cobertura de 80% domínio crítico, revisão semanal de avisos, objetivo triagem 24h/mitigação 72h e N/N-1 são propostas de engenharia para TI, não políticas confirmadas.
| Pendência | Decisão necessária | Responsável | Gate |
|---|---|---|---|
| P20 | ADR de estrutura, linguagens e exclusões exatas de gerados, guard CI, formatter/lint e metas de cobertura | Engenharia/TI | bootstrap/piloto |
| P21 | Cadência/SLA de vulnerabilidades, matriz de versões, janela de compatibilidade/offline, MDM, migração, recuperação e critérios de release | TI/Engenharia/Manutenção | piloto/produção |
