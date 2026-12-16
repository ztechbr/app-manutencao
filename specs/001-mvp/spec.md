# Especificação funcional: MVP Maximo Lock

**Status:** proposta 1.0-rc13 | **Feature:** 001-mvp | **Base:** README, constituição e decisões aprovadas.

## Problema e objetivos
Digitalizar fichas de intervenção preenchidas à mão, reduzir redigitação, preservar evidências, disponibilizar visão central e preparar integração futura com OS prévia. O MVP não substitui processos oficiais e não cria OS real.

## Histórias priorizadas
- US01 (P1) Como administrador, quero provisionar usuários e cadastros e distribuir cache para trabalho offline (RF01–03, RF16, RF27).
- US02 (P1) Como profissional autorizado, quero registrar um cartão com foto ou entrada manual e revisar todos os campos (RF04, RF06, RF07, RF09, RF14, RF15).
- US03 (P1) Como profissional autorizado, quero documentar o desbloqueio referente ao cartão certo, preservando evidência e demais bloqueios (RF08, RF12).
- US04 (P1) Como usuário da intranet, quero acompanhar intervenções conhecidas pelo servidor e sua atualização (RF10, RF11, RF17).
- US05 (P1) Como usuário, quero sugestões de leitura manuscrita no próprio aparelho, sem servidor ou rede (RF05).
- US06 (P1) Como responsável de manutenção, quero indicar OS existente não verificada ou intenção de criação e distinguir status oficial (RF13).
- US07 (P3, futuro) Como administrador Maximo, quero integração homologada de cadastros, OS e anexos, além de AD (RF18–19).

- US07 (P1) Como profissional autorizado no PC, quero registrar abertura/desbloqueio de cartões por imagem salva ou digitação, revisar sugestões e confirmar a gravação central (RF22/RF23).

P1 = essencial ao MVP, inclusive reconhecimento embarcado mobile e OCR/HTR web; P3 = futuro, não implementar agora. PoC é gate de seleção, não dispensa do requisito.

## Requisitos funcionais e critérios de aceite

| ID | Prioridade | Área | Requisito | Aceite observável |
|---|---|---|---|---|
| RF01 | P1 | Autenticação | Login próprio e perfis; sessão offline somente provisionada e válida. | Usuário não autorizado é impedido de acessar dados; sessão offline expirada não permite operação. |
| RF02 | P1 | Cadastros | Importar CSV/Excel e manter pessoas, departamentos/centros de custo e equipamentos via web; cache versionado, incluindo matrícula textual de quatro dígitos quando disponível. | Importação inválida mostra erros por linha sem corromper dados; cache permanece acessível offline. Exportação e atualização pela chave no RF25. |
| RF03 | P1 | Cadastros provisórios | Criar proposta local de pessoa/TAG/departamento ausente; validar no servidor e mapear ao ID oficial. | Item pendente é rotulado, não vira cadastro oficial nem habilita integração automaticamente. |
| RF04 | P1 | Captura | Capturar com câmera ou selecionar imagem autorizada; associar evidências inicial e final. | Imagem original privada é preservada com hash e fase correta; falha de captura permite tentar novamente. |
| RF05 | P1 | Reconhecimento | No mobile, extrair serial impresso e manuscritos exclusivamente no aparelho, com modelo pré-instalado e execução cancelável; cruzar candidatos com o catálogo SQLite sem rede. | Em modo avião e servidor desligado, extrai sugestões; ao falhar, atingir limite de espera ou cancelar, abre edição manual sem perder foto/dados. Nenhuma chamada remota de inferência pelo mobile. |
| RF06 | P1 | Revisão | Exibir foto e campos editáveis, listas pesquisáveis, sugestões em botões de um toque, busca de pessoa por nome ou matrícula de quatro dígitos, seletores de data/hora, indicação de incerteza e confirmação humana. Permitir digitar valor ausente e propor cadastro. | Serial/TAG ambíguos não são confirmados automaticamente; ano ausente e campos ilegíveis exigem revisão. |
| RF07 | P1 | Abertura | Registrar tipo elétrico/mecânico/FORCE, serial, responsáveis, TAG, departamento, evento e foto inicial; lacre opcional. | Dois cartões distintos do mesmo TAG são aceitos; repetição do mesmo cartão gera conflito, não duplicata. |
| RF08 | P1 | Desbloqueio | Localizar cartão por serial/UUID; registrar responsáveis, data/hora e evidência final, sem alterar outros cartões do TAG. | Data anterior à abertura é rejeitada; desbloqueio de um cartão não encerra outro. |
| RF09 | P1 | Persistência | SQLite, armazenamento privado de imagens e fila durável; recuperar após reinício. | Registro e fila reaparecem após fechar aplicativo; foto faltante impede conclusão documental e gera alerta. |
| RF10 | P1 | Sincronização | Enviar eventos e fotos ao servidor via API interna, confirmar persistência, tratar retry/idempotência/versionamento. | Queda entre envio e ACK não duplica; conflito entre aparelhos fica sinalizado sem sobrescrever histórico. |
| RF11 | P1 | Dashboard | Todos os bloqueios elétricos, mecânicos e FORCE ativos conhecidos, destacados sem limite de idade, até desbloqueio e baixa documental confirmada no servidor. Cartões com desbloqueio e baixa confirmados em cor neutra no dia do desbloqueio e dois dias seguintes; depois apenas histórico. Filtros, pesquisa, horário de atualização e cobertura. | Ativo antigo ou baixa pendente aparece em destaque; baixa confirmada muda a cor na janela civil; saída à meia-noite do quarto dia sem excluir histórico; falha de comunicação indica desatualização. Status textual acompanha a cor. |
| RF12 | P1 | Auditoria | Auditar eventos, alterações e correções; após desbloqueio só admin, com motivo e versões anteriores. | Usuário comum recebe negativa; administrador corrige com motivo e histórico preservado. |
| RF13 | P1 | Controle de OS | Mostrar referência manual a OS existente como não verificada, ou intenção de criação; integração real desabilitada no MVP. | Sem API, não aparece OS aprovada; uma referência não é associada a dois cartões no mesmo escopo. |
| RF14 | P1 | Tipos de ficha | Usar esquema versionado por tipo; FORCE exclusivamente documental, com campos específicos após validação. | Não existe comando a CLP; modelos não homologados são identificados como protótipo. |
| RF15 | P1 | Contingência | Exibir pendência local e orientação ao procedimento formal, sem autorizar serviço. | Offline é possível salvar registro; interface não afirma autorização nem confirmação do servidor. |
| RF16 | P1 | Administração | Validar propostas, administrar perfis, resolver conflitos, acompanhar fila e erros, sem apagar trilha. | Conflito requer decisão auditada; alterações de cadastro se propagam ao cache sem alterar valores históricos. |
| RF17 | P1 | Acesso web | Dashboard acessível a usuários autorizados da intranet; detalhes sensíveis conforme perfil. | Usuário sem permissão não vê foto nem obtém arquivo por URL direta. |
| RF18 | P3 | Maximo futuro | Consultar cadastros, criar previamente ou vincular OS, anexar foto inicial/final, atualizar ou solicitar encerramento conforme tipo. | Em homologação, retry após timeout reconcilia OS/anexo; aprovação é confirmada pelo sistema oficial. |
| RF19 | P3 | AD futuro | Integrar identidade corporativa após validação TI. | Mapeamento de identidade e revogação homologados, sem duplicar contas. |
| RF20 | P1 | Sugestões assistidas | Ranquear localmente TAGs, nomes/matrículas e departamentos por igualdade e similaridade; apresentar até três sugestões iniciais (proposta ADR-009), pesquisa completa e entrada manual; mostrar contexto para homônimos e TAGs semelhantes. | Em modo avião, consulta por `0047` preserva zeros; candidatos ambíguos não são selecionados silenciosamente; item ausente pode virar proposta provisória sem perder foto ou edições. |
| RF21 | P1 | TAG hierárquica | Reconhecer e pesquisar alvos de área, equipamento/grupo e dispositivo offline; usar posição letra/dígito, catálogo e contexto no ranking; permitir todos os níveis, exceção provisória e confirmação explícita. Dashboard filtra por nível/área/equipamento sem alterar estados. | W2, N3M03 e dispositivo válido são aceitos; erro de OCR gera sugestão, não correção silenciosa; baixa de pai/filho não modifica outros cartões. |

## Requisitos não funcionais

| ID | Requisito | Critério |
|---|---|---|
| RNF01 | Confidencialidade, sem IA/telemetria externa | Teste de rede e inspeção de dependências não mostram egress não autorizado |
| RNF02 | Controle de acesso, TLS, proteção de dados em repouso | Testar autenticação, autorização por recurso, segredo e certificados; aprovação TI |
| RNF03 | Resiliência offline e consistência | Testes de interrupção, reinício e repetição não perdem registro confirmado nem duplicam evento |
| RNF04 | Auditoria e integridade de evidências | Hash validado, eventos versionados, histórico preservado |
| RNF05 | Usabilidade e acessibilidade | Fluxo Foto → Conferir → Salvar, linguagem pt-BR simples, alvos grandes, listas pesquisáveis, seleção nativa, manual imediato, status textual, acessibilidade e teste com usuários representativos (docs/mobile-ux-ai.md) |
| RNF06 | Compatibilidade e desempenho | Validar dispositivos reais em modo avião e servidor desligado; inferência responsiva e cancelável, sem espera por sync; metas propostas ADR-008 em docs/mobile-ux-ai.md; SLA central em P10 |
| RNF07 | Recuperação e operação | Restore conjunto SQL/arquivos testado; RPO/RTO e retenção aprovados antes do piloto |
| RNF08 | Modularidade e rastreabilidade | Domínio isolado, contratos versionados, testes e matriz de cobertura por requisito |

## Regras de negócio

- RN01: UUID interno identifica cartão; serial impresso é texto. Escopo de unicidade por tipo/site/série proposto, sujeito a P09. TAG não é chave única de cartão.
- RN02: uma OS por cartão e uma ficha por OS (interpretação proposta 1:1); referência remota por identificador e site, não por número isolado. Sem integração, referência manual não é verificada.
- RN03: estados independentes de documento, sincronismo, cadastro, evidência e OS; ausência de dado não comprova ausência de risco.
- RN04: lacre opcional; preservar texto original, sem converter abreviações para número. Data de desbloqueio >= abertura, ano obrigatório confirmado. Horário do evento não é o da fotografia ou envio.
- RN05: rascunho pode ter lacunas; registro documental confirmado requer campos aplicáveis e fotos da fase (proposta ADR-005); inconsistência gera pendência, nunca autorização. Campos FORCE e mecânico dependem dos respectivos modelos.
- RN06: todos os cartões ativos conhecidos (elétrico, mecânico, FORCE) permanecem destacados até desbloqueio e baixa documental confirmada pelo servidor, sem limite de idade. Cartões com desbloqueio e baixa confirmados entram no painel em cor neutra somente quando a data efetiva do desbloqueio pertence à janela civil [00:00 de hoje−2 dias, 00:00 de amanhã), no fuso corporativo proposto. O cartão sai do painel às 00:00 do terceiro dia após o desbloqueio, mas permanece consultável no histórico autorizado. A baixa documental não equivale a encerrar OS nem a liberar fisicamente o equipamento. Desbloqueio incompleto, pendente de sincronização ou com conflito impeditivo mantém o destaque do último estado central ativo conhecido, com aviso quando a pendência for conhecida. Baixa tardia usa a data efetiva do desbloqueio, não a data de envio; se fora da janela, passa ao histórico após confirmação. Datas futuras/inconsistentes exigem revisão. Não filtrar ativos pela data de abertura no painel padrão.
- RN07: após desbloqueio, apenas admin com motivo; retificação não apaga evidências. Não reabrir ou mudar estado crítico automaticamente; procedimento a validar.
- RN08: offline registra, não aprova; procedimento corporativo fora do software determina permissões físicas. FORCE não executa alterações em equipamentos.

## Fora do escopo inicial
Conexão real ao Maximo, aprovação/encerramento real de OS, AD, controle de máquinas e TV não definida. Sem previsão automática de segurança, autorização ou liberação. Exportação pública e APIs externas proibidas; a exportação de cadastros do RF25 é interna, restrita ao ADMIN e auditada.

## Dependências e pendências
Pendências P01–P24 em docs/decisoes.md; decisões em docs/adr (ADR-001–ADR-035). **Situação de entrega do RF05/US05 (15/12/2026):** o requisito de leitura no aparelho continua vigente, mas não foi entregue nem medido; o caminho validado em campo é a entrada manual assistida (RF06, RF20), conforme a emenda do ADR-008. Testar com dados sintéticos até autorização. A primeira entrega acadêmica pode demonstrar modelos genéricos de FORCE/mecânico marcados como não homologados; piloto real depende de validação dos modelos e responsabilidades.

## Indicadores de sucesso
Cobertura de todos os RF01–17 e RF20–26 por testes documentados; zero conflitos críticos abertos antes de piloto; nenhuma transferência externa observada; zero duplicação nos cenários de retry; cálculo correto de janela civil nos testes de fronteira; PoC registra precisão por campo, latência e taxa de correção humana. Metas propostas de adoção, latência e qualidade em docs/mobile-ux-ai.md; ratificar antes da seleção. HTR obrigatório; não aprovar piloto sem validação em Android. Não há resultados de testes nesta versão.

## RN09 — Identificação assistida por cadastros (rc4)
- Matrícula de funcionário: quatro dígitos ASCII, armazenados como texto (`0047` ≠ `47` na persistência). Campo de busca alternativo para solicitante, operador e eletricista, na abertura e no desbloqueio conforme ficha. Não exige alteração da ficha física atual; preenchimento manual ou sugestão quando visível em modelo futuro.
- Nome e matrícula identificam a mesma pessoa via ID interno; nome não é único. Não inventar matrícula nem completar dígitos por aproximação silenciosa. Se nome e matrícula divergem, exigir resolução explícita. Unicidade e escopo da matrícula a homologar com RH/Maximo; não bloquear cadastro legado sem matrícula.
- TAGs, pessoas, departamentos e outros catálogos: igualdade, prefixo, similaridade e contexto são critérios de ordenação, não autorização. Botões de sugestões não substituem confirmação final. Sem candidato adequado, oferecer busca e entrada manual/proposta provisória. Não forçar correspondência a um cadastro incorreto.
- Preservar valor bruto, ID escolhido, valor confirmado e versão de catálogo; histórico não muda ao atualizar cadastro. Campos não catalogados mantêm validação específica. Requisitos e metas ADR-008 permanecem; detalhes em docs/mobile-ux-ai.md.

## RN10 — Hierarquia e escopo documental (rc5)
- Estrutura informada: área = uma letra e um dígito; equipamento/grupo = código da área seguido de uma letra e dois dígitos; dispositivo = código do equipamento seguido de ao menos uma letra e eventual sequência alfanumérica. Exemplos: `W2` (Forno 2), `N3M03` (Moinho), `N3M03LS01` (dispositivo fictício).
- Aceitar os três níveis como alvo do registro, sem exigir sufixo de dispositivo. Validar a estrutura e a existência do código separadamente. Exceções legadas, escopo por site e extensão mínima do sufixo devem ser homologados; permitir entrada manual e proposta provisória identificada.
- A hierarquia serve para busca e contexto documental. Nunca deduzir isolamento físico, aplicar FORCE, criar cartões filhos automaticamente ou propagar baixa aos níveis pai/filho. Cada cartão mantém serial, estado, evidência e relação OS próprios.
Filtros opcionais por nível, área e equipamento incluem registros relacionados conforme seleção explícita, com distinção entre alvo direto e descendente/ancestral. Painel padrão conserva todos os ativos e a janela civil de baixas (RN06). Ver docs/tag-hierarchy.md.

## Requisitos web adicionais (MVP, rc6)
| ID | Prioridade | Requisito | Critério de aceitação |
|---|---|---|---|
| RF22 | P1 | Aplicativo web operacional no PC da intranet, sem câmera; anexar imagens inicial/final, preencher manualmente, abrir/registrar desbloqueio, consultar e editar conforme perfil, propor cadastro, matrícula e TAG hierárquica. | Usuário autorizado executa as mesmas operações documentais; leitor de dashboard não grava; versão e estado são comuns aos canais; sem rede não afirmar salvamento. |
| RF23 | P1 | OCR/HTR web somente no servidor corporativo; interface, ranking e revisão no navegador; upload privado e retorno cancelável; entrada manual imediata. | Imagem do PC gera sugestões revisáveis sem egress; falha/cancelamento não sobrescreve edição; mobile continua em modo avião com servidor desligado e sem chamadas ao worker. |

RN11: os canais usam o mesmo domínio, IDs, evidências e políticas. O web é conectado; autoridade de gravação/validação central. OCR não confirma estado nem autoriza operação. Arquivo de imagem substitui câmera somente no web; evidências de abertura/desbloqueio continuam exigidas conforme ADR-005. Sem baixa em cascata. Metas web ADR-011 e P13 são propostas e pendências, respectivamente. Ver ../../docs/web-app.md.

## Requisitos rc7 — segurança e stack
| ID | Requisito | Aceite |
|---|---|---|
| RNF09 | Kotlin/Jetpack Compose, builds locais release assinados, bibliotecas/modelos homologados e pré-embarcados | AT65–67, AT80–81; PoC ADR-013 |
| RNF10 | Perímetro interno deny-default, sem rota OT/internet, nenhum conector Maximo no MVP | AT68–70, AT84 |
| RNF11 | Identidade individual, RBAC por recurso, dispositivo gerenciado, sessão offline limitada/revalidada | AT71–74 |
| RNF12 | Criptografia dados e fotos, chaves protegidas, upload/worker isolados, TLS | AT75–79 |
| RNF13 | Cadeia de suprimentos, auditoria, backup, privacidade e gates corporativos | AT80–84 |
| RNF14 | Futuro apenas conector segregado para Maximo cloud, saída mínima homologada | AT85–88, fora MVP |
Princípio IX e baseline prevalecem. Regras RF01–23, dashboard, evidências e UX mantidas. Nenhum fluxo de autorização industrial ou egress implícito.

## Requisitos rc8 — engenharia e ciclo de vida
| ID | Requisito | Aceite |
|---|---|---|
| RNF15 | Código próprio <=3000 linhas físicas, alerta >=2500; tipagem estática em Kotlin e Python, lint, modularidade, contratos e revisão; guard CI em todas as camadas | AT89–91 |
| RNF16 | Inventário/lockfiles, PR de atualização, matriz suportada, SBOM e builds assinados internos; sem auto-deploy/OTA público | AT92–94, AT100 |
| RNF17 | Migrações e contratos compatíveis, preservar SQLite/fotos/outbox, recuperação e testes reais após atualizar OCR/SDK/backend | AT95–99 |

## Aceitação da arquitetura rc11

O mobile Android usa MVVM, Room/SQLCipher e WorkManager. FastAPI confirma o estado central. Streamlit consulta o painel e Jinja2 mantém os comandos web. Aplicam-se os ADR-015 a ADR-020 (rc10) e AT101–102; a série completa, da baseline à implementação, está em docs/adr. O piloto depende de P14 e aprovação das métricas na frota real.

## Requisitos acrescentados na implementação (0.2.0–0.6.0)

Decididos pelo responsável técnico depois da baseline rc13 e incorporados aqui para que spec, ADRs e código digam a mesma coisa.

| ID | Prioridade | Área | Requisito | Aceite observável | Decisão |
|---|---|---|---|---|---|
| RF24 | P1 | Servidor no app Android | Tela "Servidor", aberta pelo login somente após a senha da TI (padrão `TICONFIG$`, só o SHA-256 no build, 5 tentativas e bloqueio de 60 s). Aceita só a origem; HTTPS obrigatório em release. Testa `/api/v1/health` antes de salvar. Troca só sem sessão e sem pendências e apaga os dados do servidor anterior. Sem configuração, vale o endereço do build; no piloto, o endereço vem do MDM (P14). | AT107, AT108 | [ADR-024](../../docs/adr/ADR-024.md), [ADR-026](../../docs/adr/ADR-026.md) |
| RNF18 | — | Implantação em contêiner | Um Dockerfile por serviço (`DockerFile_controle`: API, web e worker OCR; `DockerFile_dashboard`: painel). Usuário sem privilégio, segredos só por ambiente, banco SQLite e evidências no volume `/data`, uma réplica, healthcheck em loopback. Fora da intranet, apenas dados fictícios (P23). | AT109 | [ADR-024](../../docs/adr/ADR-024.md), [ADR-025](../../docs/adr/ADR-025.md) |
| RF25 | P1 | Exportação e importação de cadastros | Na administração web, exportar pessoas, TAGs e departamentos em XLSX no layout da importação (coluna `id`, células de texto, só os sites do ADMIN, auditado). Na importação CSV/XLSX, quando a chave já existir, atualizar o registro em vez de duplicar: `id`; senão site+código (departamento), site+TAG (TAG), site+código externo ou matrícula (pessoa). Nova versão e `seq` por registro alterado, `status` OFICIAL/INATIVO opcional, sem exclusão pela planilha. Prévia, erro por linha e aplicação atômica mantidos. | AT110 | [ADR-027](../../docs/adr/ADR-027.md) |
| RF26 | P1 | Ficha modelo para OCR (PoC) | O reconhecimento usa um conjunto **fixo** de campos manuscritos em português. BLOQUEIO: NÚMERO DO BLOQUEIO, DEPTO, NOME DA PESSOA, TAG, OPERADOR, ELETRICISTA, DATA (DD/MM/AA), HORA (HH:MM), NR LACRE. SOLICITANDO O DESBLOQUEIO: SOLICITANTE, ELETRICISTA, DATA, HORA. O layout é versionado em `contracts/ficha-layout.json` e **poderá ser alterado posteriormente, mantendo os mesmos campos**. Mobile e worker do PC devolvem os campos com as chaves do contrato; todos passam por conferência humana; ano de dois dígitos exige confirmação. | AT111, AT112 | [ADR-020](../../docs/adr/ADR-020.md) (emenda de 10/12/2026) |
| RF27 | P1 | Usuários e senhas | Na administração web (somente ADMIN, canal WEB, dentro das próprias unidades), criar usuário (login, nome, perfil, unidades, senha), editar nome, perfil, unidades e ativo, e redefinir senha. Senha de 10 a 128 caracteres com letras e números, sem conter o login, só em hash Argon2id. Sem exclusão. | Mudança de acesso ou de senha encerra as sessões e concessões offline do usuário; o administrador não desativa nem rebaixa a si mesmo e sempre resta um ADMIN ativo; senha nunca aparece em tela ou auditoria. | [ADR-028](../../docs/adr/ADR-028.md) |

## Requisitos acrescentados no teste em campo (15/12/2026, propostos)

Decididos por Ricardo Fujihara a partir do teste num Samsung Galaxy A32 contra o servidor publicado (base 0.7.0, commit acf1106) e incorporados aqui para que spec, ADRs e código digam a mesma coisa. Aguardam revisão no pull request. Detalhes em [ALTERACOES](../../docs/testes-ricardo/ALTERACOES.md).

| ID | Prioridade | Área | Requisito | Aceite observável | Decisão |
|---|---|---|---|---|---|
| RF28 | P1 | Localizar cartão | Em "Localizar cartão" (M13), com a busca vazia, listar os cartões em `ABERTURA_REGISTRADA` guardados no aparelho, do mais recente ao mais antigo, sem paginação. A busca por serial ou TAG continua. Complementa o RF08. | AT116 | [ADR-029](../../docs/adr/ADR-029.md) |
| RF29 | P1 | Desbloqueio e baixa | O desbloqueio pode ser finalizado sem foto final, após segunda confirmação; o cartão fica com baixa pendente. Em "Detalhe do cartão", "Tirar foto final" grava a foto FINAL cifrada e a envia pela sincronização normal. Só a foto validada pelo servidor confirma a baixa (RN05, [ADR-005](../../docs/adr/ADR-005.md)). | AT117, AT118 | [ADR-031](../../docs/adr/ADR-031.md), [ADR-034](../../docs/adr/ADR-034.md) |
| RF30 | P1 | Catálogo no aparelho | O aparelho recebe o catálogo completo do site por cursor, sem depender de `hasMore`, e busca TAG, pessoa e departamento sem rede, cancelando a busca anterior. Complementa RF02 e RF20. A correção de `hasMore` no servidor continua pendente. | AT119, AT120, AT122 | [ADR-033](../../docs/adr/ADR-033.md), [ADR-035](../../docs/adr/ADR-035.md) |
| RNF19 | — | Conferência | "Voltar" na conferência retorna à foto, sem tela transitória; "Cancelar abertura" e "Cancelar desbloqueio" levam ao início sem enviar nada. O seletor "Eletricista" (campo `executor` no contrato) existe na abertura e no desbloqueio. Complementa RF07 e RNF05. | AT121 | [ADR-030](../../docs/adr/ADR-030.md), [ADR-032](../../docs/adr/ADR-032.md) |
