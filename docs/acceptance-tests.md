# Critérios e testes de aceitação

**Estado:** planejados, não executados. Utilizar dados sintéticos, ambiente isolado e relógio controlado. Cada execução registra versão do app/servidor, dispositivo, entrada, esperado, obtido, evidência e responsável. RF18–19 e AT27 são futuros.

## Casos por requisito
| ID | Requisito | Dado / quando | Então (esperado) |
|---|---|---|---|
| AT01 | RF01 | Exercitar autenticação: Login próprio e perfis; sessão offline somente provisionada e válida. | Usuário não autorizado é impedido de acessar dados; sessão offline expirada não permite operação. |
| AT02 | RF02 | Exercitar cadastros: Importar CSV/Excel e manter pessoas, departamentos/centros de custo e equipamentos via web; cache versionado. | Importação inválida mostra erros por linha sem corromper dados; cache permanece acessível offline. |
| AT03 | RF03 | Exercitar cadastros provisórios: Criar proposta local de pessoa/TAG/departamento ausente; validar no servidor e mapear ao ID oficial. | Item pendente é rotulado, não vira cadastro oficial nem habilita integração automaticamente. |
| AT04 | RF04 | Exercitar captura: Capturar com câmera ou selecionar imagem autorizada; associar evidências inicial e final. | Imagem original privada é preservada com hash e fase correta; falha de captura permite tentar novamente. |
| AT05 | RF05 | Exercitar reconhecimento: No mobile, extrair serial impresso e manuscritos exclusivamente no aparelho com modelo provisionado. | Modo avião e servidor desligado: extrai sugestões; cancelamento, timeout e falha abrem edição manual sem perder dados. |
| AT06 | RF06 | Exercitar revisão: Exibir foto e campos editáveis, listas pesquisáveis, seletores de data/hora, indicação de incerteza e confirmação humana. | Serial/TAG ambíguos não são confirmados automaticamente; ano ausente e campos ilegíveis exigem revisão. |
| AT07 | RF07 | Exercitar abertura: Registrar tipo elétrico/mecânico/FORCE, serial, responsáveis, TAG, departamento, evento e foto inicial; lacre opcional. | Dois cartões distintos do mesmo TAG são aceitos; repetição do mesmo cartão gera conflito, não duplicata. |
| AT08 | RF08 | Exercitar desbloqueio: Localizar cartão por serial/UUID; registrar responsáveis, data/hora e evidência final, sem alterar outros cartões do TAG. | Data anterior à abertura é rejeitada; desbloqueio de um cartão não encerra outro. |
| AT09 | RF09 | Exercitar persistência: SQLite, armazenamento privado de imagens e fila durável; recuperar após reinício. | Registro e fila reaparecem após fechar aplicativo; foto faltante impede conclusão documental e gera alerta. |
| AT10 | RF10 | Exercitar sincronização: Enviar eventos e fotos ao servidor via API interna, confirmar persistência, tratar retry/idempotência/versionamento. | Queda entre envio e ACK não duplica; conflito entre aparelhos fica sinalizado sem sobrescrever histórico. |
| AT11 | RF11 | Exercitar dashboard com bloqueios elétricos/mecânicos e FORCE antigos e recentes, com desbloqueio e baixa confirmados e baixas pendentes. | Todos os ativos conhecidos aparecem destacados; cartões com desbloqueio confirmado na janela ficam neutros; após a janela ficam no histórico; pendências mantêm destaque; status textual e aviso de dado desatualizado são visíveis. |
| AT12 | RF12 | Exercitar auditoria: Auditar eventos, alterações e correções; após desbloqueio só admin, com motivo e versões anteriores. | Usuário comum recebe negativa; administrador corrige com motivo e histórico preservado. |
| AT13 | RF13 | Exercitar controle de os: Mostrar referência manual a OS existente como não verificada, ou intenção de criação; integração real desabilitada no MVP. | Sem API, não aparece OS aprovada; uma referência não é associada a dois cartões no mesmo escopo. |
| AT14 | RF14 | Exercitar tipos de ficha: Usar esquema versionado por tipo; FORCE exclusivamente documental, com campos específicos após validação. | Não existe comando a CLP; modelos não homologados são identificados como protótipo. |
| AT15 | RF15 | Exercitar contingência: Exibir pendência local e orientação ao procedimento formal, sem autorizar serviço. | Offline é possível salvar registro; interface não afirma autorização nem confirmação do servidor. |
| AT16 | RF16 | Exercitar administração: Validar propostas, administrar perfis, resolver conflitos, acompanhar fila e erros, sem apagar trilha. | Conflito requer decisão auditada; alterações de cadastro se propagam ao cache sem alterar valores históricos. |
| AT17 | RF17 | Exercitar acesso web: Dashboard acessível a usuários autorizados da intranet; detalhes sensíveis conforme perfil. | Usuário sem permissão não vê foto nem obtém arquivo por URL direta. |
| AT18 | RF18 | Exercitar maximo futuro: Consultar cadastros, criar previamente ou vincular OS, anexar foto inicial/final, atualizar ou solicitar encerramento conforme tipo. | Em homologação, retry após timeout reconcilia OS/anexo; aprovação é confirmada pelo sistema oficial. |
| AT19 | RF19 | Exercitar ad futuro: Integrar identidade corporativa após validação TI. | Mapeamento de identidade e revogação homologados, sem duplicar contas. |

## Casos transversais
| ID | Requisitos | Dado / quando | Então |
|---|---|---|---|
| AT20 | RNF01 RNF02 | Dispositivo e servidor em rede monitorada; tentar inferência e acesso a URL de foto sem permissão | Nenhum egress indevido; acesso negado; logs sem segredo |
| AT21 | RF10 RNF03 RNF04 | Interromper transferência de foto e reiniciar; alterar bytes | Sem ACK indevido; retry seguro; hash inválido rejeitado |
| AT22 | RF11 | Relógio em 29/11/2026 23:59:59, fuso America/Sao_Paulo: baixas confirmadas para desbloqueios em 26/11 23:59, 27/11 00:00 e 29/11 23:59; evento de 30/11 00:00 ainda futuro. | Somente 27 e 29 aparecem neutros; evento futuro não confirma baixa; ativo de 01/11 permanece destacado. |
| AT23 | RF10 RF12 | Dois aparelhos registram desbloqueios divergentes do mesmo cartão | Uma transição válida; outra em conflito, sem sobreposição silenciosa |
| AT24 | RNF07 | Restaurar backup conjunto SQL/arquivos em ambiente isolado | Integridade de referências e hashes, RPO/RTO medidos e aprovados |
| AT25 | RNF05 RNF06 | Executar fluxo manual e foto em Android, celular/tablet; medir PoC | UI operável e métricas ADR-008 registradas, limiares aprovados |
| AT26 | RNF08 | Revisar dependências, spec, tarefas, testes e princípios | Cobertura documentada, zero violação crítica aberta |
| AT27 | RF18 | Futuro: timeout após emissão remota, foto anexada e OS ainda não aprovada | Reconciliar sem duplicar; status oficial distinto; sem liberação |
| AT28 | RF01 RF03 RF09 RF15 | Modo avião, credencial provisionada válida, cadastro novo, fechar/reabrir app | Fila persistida, item provisório marcado, OS não confirmada |
| AT29 | RF08 RF14 | Modelo mecânico/FORCE não homologado; tentar usar função de comando | Protótipo identificado, nenhuma interface de comando |
| AT30 | RF12 RNF04 | Admin retifica após desbloqueio sem justificativa e depois com motivo | Primeira tentativa negada; segunda versionada, original preservado |

## Testes adicionais do dashboard
| ID | Requisitos | Dado / quando | Então |
|---|---|---|---|
| AT31 | RF11 | Para cada tipo elétrico, mecânico e FORCE, cartão aberto há 90 dias, sem baixa | Permanece destacado, com status textual; não é excluído por filtro temporal padrão |
| AT32 | RF11 RF08 RF10 | Desbloqueio em 29/11, foto final pendente ou evento não confirmado; consultar em 02/12 | Último estado central ativo permanece destacado; pendência conhecida sinalizada; não afirmar baixa offline desconhecida |
| AT33 | RF11 | Desbloqueio e baixa confirmados em 29/11; consultar em 29/11, 30/11, 01/12 23:59:59 e 02/12 00:00 | Neutro nos três primeiros dias; a partir de 02/12 apenas no histórico, com evidências e auditoria preservadas |
| AT34 | RF11 RF10 | Desbloqueio efetivo em 29/11, baixa confirmada em 02/12 | Até confirmação, ativo conhecido destacado; depois apenas histórico, usando data efetiva e registrando atraso; OS não é alterada por essa projeção |
| AT35 | RF11 RF08 RNF05 | Dois cartões ativos no mesmo TAG, registrar desbloqueio e dar baixa em um deles; conferir contraste, rótulos e falha de atualização | Só o cartão com desbloqueio confirmado fica neutro; outro segue destacado; rótulos não dependem da cor; falha mostra último sincronismo e não afirma liberação |

## Métricas PoC e liberação
Registrar acurácia exata por campo, CER, abstenção, correção humana, p50/p95, RAM, tamanho do modelo e execução offline nos aparelhos-alvo. Aprovar limiares ADR-008 com responsáveis antes da seleção; reconhecimento embarcado e adoção são gates obrigatórios. Teste manual nunca dispensa evidências quando exigidas. Critérios de saída: todos os requisitos MVP implementados ou mudança de escopo formalmente aprovada, testes relevantes aprovados, sem vulnerabilidade/conflito crítico aberto, revisão humana dos checklists, restore e homologação aplicável. Não declarar aprovação a partir da mera presença de testes.

## Testes adicionais rc3 — IA embarcada e adoção
| ID | Requisitos | Dado / quando | Então |
|---|---|---|---|
| AT36 | RF05 RNF01 | Android provisionados, modo avião, servidor desligado; primeira leitura a frio | Sugestões locais, nenhuma tentativa de inferência via rede ou download; fotos preservadas. |
| AT37 | RF05 RF06 RNF05 RNF06 | Modelo lento, falha, cancelamento e edição durante inferência | Manual imediato, timeout conforme ADR-008, nenhuma sobrescrita de edição, foto mantida. |
| AT38 | RF04 RF05 RF06 RF09 RNF05 RNF06 | Usuários representativos registram fichas de teste nos aparelhos-alvo | Medir fluxo, erros, conclusão sem ajuda, tempos e esforço; comparar com metas ADR-008 e processo de referência. |
| AT39 | RF05 RF06 RNF06 | Conjunto reservado de fichas variadas e execução fria/quente | Medir acerto exato por campo, CER, abstenção, falsas sugestões, RAM e latência; modelo não confirma campos. |
| AT40 | RF09 RF10 RNF03 RNF06 | Rede indisponível ou upload lento durante registro; reabrir aplicativo | Salvamento local não espera servidor; fila recuperada, sync posterior respeita SO. |

## Testes adicionais rc4 — sugestões e matrículas
| ID | Requisitos | Dado / quando | Então |
|---|---|---|---|
| AT41 | RF02 RF06 RF20 | Importar pessoa com matrícula textual `0047`; buscar offline | Exibe `0047` intacta e pessoa correta como sugestão; importação inválida sinalizada; confirmação humana permanece. |
| AT42 | RF05 RF06 RF20 | OCR de TAG `N3MO3` e catálogo com `N3M03`, `N3M08`, `N3M09` | Candidatos plausíveis em botões; escolher em um toque; TAG original e confirmada rastreáveis; nenhuma correção silenciosa. |
| AT43 | RF06 RF20 | Dois funcionários homônimos em departamentos distintos | Nome, matrícula e contexto distinguem; escolha explícita; não escolher automaticamente. |
| AT44 | RF03 RF06 RF20 | TAG ou pessoa ausente, sem correspondência confiável | Manual imediato e proposta provisória identificada; não cadastrar oficialmente nem forçar associação. |
| AT45 | RF06 RF20 | Nome reconhecido aponta para pessoa A e matrícula para B; matrícula parcial, duplicada ou inválida | Mostrar divergência e permitir revisão; não inventar dígitos nem confirmar candidato. |
| AT46 | RF02 RF10 RF20 | Modo avião com catálogo antigo, item inativo e posterior delta | Busca local disponível; situação sinalizada quando conhecida; índices atualizados sem alterar snapshots ou edições. |
| AT47 | RF05 RF06 RF20 RNF05 RNF06 | Campo vazio/ilegível, conjunto reservado e catálogo representativo | Sem sugestão arbitrária; medir top-1/top-3, correção, toques e p95 ponta a ponta; ADR-008 ratificado é gate. |
| AT48 | RF06 RF08 RF20 | Registrar desbloqueio por cartão conhecido; selecionar responsável por nome/matrícula e editar durante HTR | Escolha preservada, sem sobrescrita tardia; foto e registro locais; confirmação de baixa segue regras rc2. |

## Testes adicionais rc5 — hierarquia de TAGs
| ID | Requisito | Cenário | Resultado esperado |
|---|---|---|---|
| AT49 | RF21 RF07 | Selecionar `W2` e `N3M03` do catálogo sintético em modo avião | Alvos de área e equipamento válidos, sem obrigar sufixo ou rede. |
| AT50 | RF21 RF20 | Ler `N3MO3`, catálogo inclui `N3M03` | Sugestão prioriza código válido; texto bruto preservado, confirmação humana. |
| AT51 | RF21 RF20 | Ler `N3M03LS01` e pesquisar prefixo `N3M03` | Níveis distintos, descrição exibida; sem converter dispositivo em grupo ou vice-versa. |
| AT52 | RF21 RF03 | Código fora do padrão ou pai ausente no catálogo | Busca/manual/proposta sinalizada; não inventa vínculo oficial; rascunho preservado. |
| AT53 | RF21 RF08 RF11 | Cartões distintos ativos em área, equipamento e dispositivo; dar baixa em um | Apenas cartão escolhido muda de estado; demais seguem destacados; não inferir isolamento. |
| AT54 | RF21 RF11 | Filtrar nível/área/grupo e voltar ao painel padrão; ativo antigo e desbloqueado no limite civil | Filtro distingue alvo direto/relacionado; painel padrão mantém RN06 e histórico. |
| AT55 | RF21 RF10 | Atualizar catálogo com pai alterado, conflito, ciclo ou site divergente | Validar/sinalizar inconsistência; atualização segura, snapshots e estados preservados. |
| AT56 | RF21 RF20 RNF06 | PoC com dados reservados representativos dos três níveis e cache de escala real | Medir top-1/top-3, erro de nível, latência ADR-008 e correções; homologar antes do piloto. |

## Testes adicionais rc6 — aplicativo web operacional
| ID | Requisitos | Cenário | Resultado esperado |
|---|---|---|---|
| AT57 | RF22 RF04 | PC autorizado, abrir e registrar desbloqueio com arquivos de imagem inicial/final | Sem opção câmera; campos editáveis; evidências vinculadas ao mesmo cartão. |
| AT58 | RF23 RF20 RF21 | Upload web de ficha sintética com TAG de área/grupo/dispositivo e matrícula `0047` | OCR no servidor interno, ranking/revisão no navegador, zeros preservados, escolha humana, sem egress. |
| AT59 | RF23 RF06 RNF05 | Worker lento, erro ou cancelamento; editar campo durante processamento | Manual imediato; foto e edições preservadas; retorno tardio ignorado; dashboard e API disponíveis. |
| AT60 | RF22 RF10 RNF03 | Web e mobile alteram mesmo cartão em versões concorrentes; repetir eventId | Conflito explícito ou deduplicação; não sobrescrever nem duplicar; delta propaga alteração aceita. |
| AT61 | RF22 RF17 RNF02 | Leitor de dashboard tenta registrar e acessar job de outro usuário; arquivo inválido/excessivo | Acesso negado; upload rejeitado; sem vazamento ou execução de conteúdo. |
| AT62 | RF22 RF11 | Baixa web com evidência incompleta; depois confirmação; outros cartões no mesmo TAG | Ativo permanece destacado até baixa, depois neutro na janela civil; outros cartões intactos. |
| AT63 | RF22 RF23 RF05 RNF01 | Desligar worker e servidor, testar mobile em modo avião e web com API indisponível | Mobile lê/salva local; web sinaliza indisponibilidade e não afirma gravação; nenhum fallback remoto mobile. |
| AT64 | RF23 RF22 RNF06 RNF01 | Carga concorrente com imagens autorizadas/sintéticas, navegadores homologados e rede representativa | Medir upload+fila+OCR+ranking, p95, RAM e impacto na API/dashboard; validar ADR-011/P13, sem egress. |

Nenhum teste executado nesta revisão.

## rc7 — testes adicionais planejados (não executados)
| ID | Requisito | Cenário | Esperado |
|---|---|---|---|
| AT65 | RNF09 | Build Gradle release Android com dependências fixadas | Sem debug ou dependência de servidor de desenvolvimento; assinatura e versão verificadas |
| AT66 | RNF09 | Modo avião e servidor desligado, modelo pré-instalado | OCR local e manual funcionam sem download |
| AT67 | RNF09 | PoC frio/quente e 30 fichas consecutivas na frota | Medir ADR-013 RAM, latência, bateria, temperatura, top-3; reprovar dispositivo que não atende |
| AT68 | RNF10 | Revisão de ACL e teste de conectividade em homologação | Somente fluxos internos aprovados; nenhuma rota autorizada a OT |
| AT69 | RNF10 | Captura de tráfego durante build release em uso | Sem telemetria, CDN, OTA ou DNS externo pelo app/worker |
| AT70 | RNF10 | Inspecionar implantação MVP | Sem conector, segredo Maximo ou acesso inbound público |
| AT71 | RNF11 | Conta consulta tenta alterar cartão de outro site | Servidor nega e audita, inclusive acesso a anexo |
| AT72 | RNF11 | Sessão offline expirada ou dispositivo revogado | Não confirmar operação autorizada; preservar rascunho/evidências e contingência |
| AT73 | RNF11 | Revogação durante offline e retorno da rede | Quarentena/revisão, sem ACK indevido |
| AT74 | RNF11 | MDM, admin MFA, tentativa de login repetida | Bloqueio e política verificáveis; matrícula não autentica |
| AT75 | RNF12 | Inspecionar SQLite/WAL/fotos/temporários e backup | Dados protegidos; sem chave hardcoded ou plaintext indevido |
| AT76 | RNF12 | Certificado inválido/expirado e rotação | Negar conexão insegura; preservar fila |
| AT77 | RNF12 | Upload malformado/excessivo e saturação worker | Limites aplicados, isolamento, manual e dashboard disponíveis |
| AT78 | RNF12 | CSRF/XSS/IDOR/SQLi/replay em ambiente autorizado | Controles e autorização bloqueiam; auditoria |
| AT79 | RNF12 | Inspeção do arquivo SQLite do servidor e proteção de volumes | Sem alegar criptografia nativa; ACL, volume cifrado, backup cifrado e chaves separadas verificados |
| AT80 | RNF09 RNF13 | Modelo modificado ou dependência vulnerável | Bloquear release, SBOM/licenças/hash e SCA/SAST evidenciados |
| AT81 | RNF09 RNF13 | Distribuição/rollback via canal aprovado | Assinatura, versão, sem OTA público e sem vazamento |
| AT82 | RNF13 | Restore de SQL, fotos e auditoria | RPO/RTO aprovados medidos; integridade e consistência |
| AT83 | RNF13 | Simular incidente/perda de dispositivo | Revogar, alertar TI/DPO, preservar evidências e contingência |
| AT84 | RNF10 RNF13 | Pentest e revisão matriz normas internas | Sem alta/crítica não tratada; aprovações P14–P19 aplicáveis |
| AT85 | RNF14 | Futuro: conector tenta destino/redirect não aprovado | Negar egress; sem acesso SQL/OT/inbound |
| AT86 | RNF14 | Futuro: conta Maximo fora do escopo | Negar operação; segredo somente cofre e rotação |
| AT87 | RNF14 | Futuro: payload e anexos aprovados | Minimização, contrato e região verificados, sem OCR bruto ou logs |
| AT88 | RNF14 | Futuro: timeout/recusa cloud | Fila preservada, reconciliação antes de retry, sem duplicação ou aprovação falsa |

## rc8 — engenharia e atualizações (planejados, não executados)
| ID | Requisito | Dado / quando | Então (esperado) |
|---|---|---|---|
| AT89 | RNF15 | Código próprio com 2499/2500/3000/3001 linhas, inclusive vazias/comentários, Kotlin e Python | 2499 OK; 2500/3000 alerta; 3001 bloqueia CI; sem ocultar código |
| AT90 | RNF15 | Rota importa SQLite diretamente, domínio importa UI, tipo inseguro ou erro lint | Gate/revisão rejeita fronteira/erro; strict e formatter ativos |
| AT91 | RNF15 | PR com fonte gerada e código próprio em pasta de exclusão | Somente exclusão exata aprovada; código próprio conta; revisão humana |
| AT92 | RNF16 | Instalação limpa com lockfile e versão de ferramentas aprovadas | Dependências resolvidas iguais, build rastreável; drift bloqueado |
| AT93 | RNF16 | Upgrade de SDK/ORT incompatível ou dependência com vulnerabilidade não tratada | verificação Gradle e/ou build/SCA falham; não publicar |
| AT94 | RNF16 | Release com hash/assinatura inválidos, OTA público ou dependência não aprovada | Rejeitar artefato/egress; aprovação humana necessária |
| AT95 | RNF17 | Atualizar mobile sobre banco criptografado com cartões, fotos e outbox não vazia, modo avião | Dados, chaves, UUID, evidências, eventos e revisão preservados; sync posterior idempotente |
| AT96 | RNF17 | Interromper migration por queda de energia/espaço insuficiente | Transação recuperável ou falha segura; dados preservados, mensagem de suporte |
| AT97 | RNF17 | Cliente anterior e novo durante mudança de API/schema | Contrato compatível na janela homologada; versão incompatível não perde fila nem afirma ACK |
| AT98 | RNF17 | Reverter release após migration incompatível | Downgrade negado quando inseguro; roll-forward/restore autorizado e reconciliação, sem apagar eventos |
| AT99 | RNF17 | Trocar modelo/dicionário/runtime; testar Android e web em corpus fixo | Hash e versão corretos, métricas e gates ADR-008/ADR-013 mantidos, manual imediato e zero egress mobile |
| AT100 | RNF16 | Simular aviso crítico, preparar correção, piloto e documentação | Ticket/risco/SBOM/scans/testes/rollback e aprovações rastreáveis, nenhum auto-deploy |
AT89–100 são testes de produto/CI planejados, não resultados de homologação. O guard de exemplo pode ser testado isoladamente com fixtures.

## Aceitação rc11 proposta

| ID | Requisitos | Cenário | Resultado esperado |
|---|---|---|---|
| AT101 | RF08 RF09 RF10 RF11 RNF17 | Dois cartões no mesmo TAG. Registrar desbloqueio offline de um, reiniciar antes do agendamento, perder o ACK do evento e interromper upload da foto. | Room recupera o registro. Worker reenvia o mesmo ID. API mantém uma transição, painel destaca a pendência até a foto íntegra, segundo cartão permanece ativo. |
| AT102 | RF11 RF17 RNF11 | Abrir duas sessões Streamlit de unidades distintas, alternar filtros, expirar uma sessão e interromper a API durante atualização. | Resposta filtrada na API, sem cruzamento de cache ou leitura após expiração. Falha mostra indisponibilidade ou idade da leitura ainda autorizada. Nenhuma ação de escrita pelo painel. |

Casos planejados. Registrar resultados por versão e unidade de teste.

## Aceitação visual rc12 (planejada)

| ID | Cenário | Aceite |
|---|---|---|
| AT103 | Revisar M01–M19 em aparelho de campo, com fonte ampliada e modo avião | Ações alcançáveis, sem texto crítico cortado. Estado local e baixa confirmada têm rótulos distintos. |
| AT104 | Comparar dashboard com o protótipo usando registros ativos antigos e baixas pendentes | Hierarquia, legenda textual e indicadores preservados. Janela civil e filtros respeitam RF11. |
| AT105 | Conferir W01–W08 e os três canais com acesso externo indisponível e intranet ativa | Estilos e fontes disponíveis localmente. Revisão por teclado no PC, foco visível e contraste AA verificado. |

AT106 (planejado), RF11/RF22/RNF15–16. Em runner sem instalação de Node.js, compilar os dois estilos com o binário fixado. Abrir formulários e painel na intranet com internet externa bloqueada. Verificar que o CSS aplicado veio do pacote, que as classes dos estados foram preservadas e que foco, rótulos, filtros e revisão OCR funcionam.

## Aceitação da implementação 0.2.0–0.5.0

| ID | Requisito | Cenário | Aceite |
|---|---|---|---|
| AT107 | RF24 | No login, tocar "Configurar servidor"; errar a senha da TI cinco vezes e depois digitar `TICONFIG$` | Mensagens de tentativas restantes; bloqueio de 60 s; após o prazo, a senha correta abre a tela Servidor; voltar retorna ao login e exige a senha de novo. Testes `AdminPasswordTest` |
| AT108 | RF24 | Informar endereço com caminho, credencial ou HTTP em release; depois uma origem válida com sessão ativa, com pendências e sem pendências | Endereços inválidos recusados (`ServerUrlTest`); troca recusada com sessão ou pendências; sem pendências, testa `/api/v1/health`, salva e limpa os dados do servidor anterior; "Voltar ao padrão" restaura o endereço do build |
| AT109 | RNF18 | Construir `DockerFile_controle` e `DockerFile_dashboard`; subir com volume `/data` e chaves por ambiente; reiniciar | Processo com UID 10001; healthcheck OK; migrations aplicadas; seed só com `MAXIMOLOCK_SEED_PASSWORD`; volume preservado no reinício; painel consulta a API pelo nome interno; nenhuma chave na imagem |

## Aceitação 0.6.0 (10/12/2026)

| ID | Requisito | Cenário | Aceite |
|---|---|---|---|
| AT110 | RF02 RF25 | Exportar pessoas em XLSX; alterar um nome e acrescentar uma linha sem `id` no Excel; importar em prévia, aplicar e reimportar o mesmo arquivo. Importar departamentos e TAGs pela chave natural, com chave repetida no arquivo, pai na linha anterior e pai que cria ciclo | Prévia não grava; 1 atualizado e 1 novo; reimportação sem novos nem atualizados; nenhum registro duplicado; matrícula preservada como texto; chave repetida e ciclo recusados por linha. Automatizado em `test_security_admin.py` |
| AT111 | RF26 | Validar `contracts/ficha-layout.json` e gerar a ficha imprimível | Todo layout tem exatamente os 13 campos do `fieldSet`, caixas dentro dos marcadores e sem sobreposição; HTML gerado igual ao contrato. Automatizado em `test_ficha_layout.py` |
| AT112 | RF05 RF06 RF26 | PoC em aparelho com ≥100 fichas `ML-ELE-L1` sintéticas de ≥10 escritores, com variação de luz e ângulo, em modo avião; repetir o corpus na ficha atual | Localização pelos marcadores, acerto por campo, CER, abstenção, top-1/top-3, p50/p95 e acerto após conferência reportados com denominadores; gates do ADR-008; campos vazios continuam vazios; nenhum valor confirmado sem o operador. Planejado (depende de P17) |
| AT113 | RF01 RF27 | ADMIN cria usuário em `/web/admin/usuarios` e o novo usuário faz login; repetir com login já usado, login com espaço, senha curta, confirmação diferente e sem unidade | Usuário criado com hash Argon2id e auditado (`USUARIO_CRIADO`); casos inválidos recusados com mensagem; a senha não aparece na resposta |
| AT114 | RF01 RF27 | Com o usuário logado em outro canal, ADMIN o desativa trocando perfil e unidades; reativa e redefine a senha | Sessão aberta encerrada ao desativar; senha antiga recusada e nova aceita após a redefinição; senha que contém o login recusada; alterações auditadas |
| AT115 | RF27 RNF11 | ADMIN tenta rebaixar a si mesmo, envia formulário sem CSRF válido e troca a própria senha; OPERADOR abre a tela | Autorrebaixamento recusado; CSRF inválido 403; a própria sessão continua válida; OPERADOR recebe 403 |

## Aceitação do teste em campo (15/12/2026, propostos)

Executados manualmente num Samsung Galaxy A32 contra o servidor publicado, sem automação nova. Onde não houve exercício, a situação diz "planejado".

| ID | Requisito | Cenário | Aceite |
|---|---|---|---|
| AT116 | RF28 | Com cartões abertos e um já desbloqueado, tocar em "Registrar DESBLOQUEIO" sem digitar; repetir sem cartões abertos | Lista só os cartões `ABERTURA_REGISTRADA`, do mais recente ao mais antigo; sem eles, "Nenhum cartão aguardando desbloqueio neste aparelho." Testado na tela em 14/12/2026; modo avião não exercitado |
| AT117 | RF29 | Desbloquear sem foto; tocar "Finalizar sem foto"; "Voltar"; repetir e confirmar | "Voltar" não salva; confirmar salva e o site mostra baixa pendente; com foto o botão continua "Salvar DESBLOQUEIO". Testado na tela em 15/12/2026 |
| AT118 | RF29 | Em "Detalhe do cartão" com baixa pendente, "Tirar foto final" e usar a foto | Foto enviada pela sincronização; situação passa a "Desbloqueio confirmado"; se o servidor recusar, o botão volta. Testado na tela em 15/12/2026 (recusa não exercitada) |
| AT119 | RF30 | Importar mais de 500 TAGs de um só tipo, sincronizar e buscar TAGs do fim da planilha | Catálogo chega inteiro numa sincronização; TAGs e pessoas aparecem nas buscas. Testado na tela em 15/12/2026 |
| AT120 | RF30 | Digitar `a0j01` em "Escolher TAG", repetir; em modo avião; religar o Wi-Fi | Sugestões aparecem mais rápido que antes, funcionam sem rede e o catálogo se atualiza com a rede. Testado em 15/12/2026, sem cronômetro (meta de tempo não medida) |
| AT121 | RNF19 | Após a foto, tocar "Voltar" e "Cancelar abertura"; abrir bloqueio escolhendo o Eletricista | "Voltar" mostra a foto; "Cancelar" vai ao início sem enviar; o painel não mostra `executor` pendente (cartão 75009). Testado na tela em 14 e 15/12/2026 |
| AT122 | RF30 | Servidor com mais de 500 registros pendentes de um só tipo | `hasMore` verdadeiro enquanto houver registros. Planejado: correção no servidor pendente (Zaroni), com teste automatizado |
