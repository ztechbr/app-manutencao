# Sincronização offline-first

## Protocolo lógico
1. Usuário confirma o evento; imagem é gravada em área privada com hash, arquivo temporário e recuperação de órfãos; transação SQLite registra metadados, evento e outbox. Se falhar, não exibir confirmação. Rascunho recuperável.
2. Quando servidor corporativo estiver acessível e sessão autorizada, enviar eventos ordenados por cartão, com UUID, versão base, hash e dependências; anexos em fluxo retomável ou retry seguro.
3. Servidor autentica e verifica tipo, permissões, referências, versão e duplicidade. Persiste inbox, evento e estado numa transação. Só confirma evento quando seus requisitos de persistência estão cumpridos; fotos têm ACK separado após validação de hash e armazenamento durável. Se upload parcial, status evidência pendente e documento incompleto visível.
4. ACK por evento/evidência: cliente marca confirmado atomicamente, preserva dados conforme retenção; não descartar foto pendente. Baixar atualizações de cadastro/eventos via cursor, com paginação e tombstones/inativação.
5. Erro transitório: retry com backoff e jitter; erro de autorização/validação: bloquear retry automático e solicitar ação; conflito: guardar ambos os valores e encaminhar revisão. Sem último-escritor-vence para dados críticos.

## Cenários especiais
- Mesmo evento_id + mesmo hash: devolver resultado anterior. Mesmo ID e hash diferente: rejeitar conflito. Eventos diferentes com mesmo serial no escopo: revisão; não fundir por TAG.
- Desbloqueio criado offline depois de abertura local: dependência exige abertura primeiro. Outro aparelho sem abertura sincronizada não inventa registro; procurar central ou registrar rascunho pendente para conciliação.
- Dois aparelhos registram desbloqueio: uma transição aceita, outra divergente entra em conflito. Se for retry idêntico, deduplicar. Nenhum evento deve reabrir automaticamente.
- Cadastro provisório: validar/associar ID no servidor, manter valor original e propagar mapeamento; não enviar para Maximo sem resolução.
- Relógio incorreto: preservar evento informado e hora recebida; flag de divergência e revisão. Dashboard usa hora efetiva confirmada e fuso corporativo, não data de envio.
- Falta de rede após autenticação expirar: conservar fila cifrada; reautenticação conforme TI. Sem autorização física implícita.

## Atualidade
Servidor guarda último contato por dispositivo, versão e hora da última resposta. Dashboard informa última atualização e alerta de cobertura incompleta; não pode conhecer eventos ainda não enviados. Não sinalizar equipamento seguro pela ausência de cartões. Polling/atualização configurável e SLA a validar.

## Baixa e visibilidade (RF11)
A transição visual para desbloqueado exige que o desbloqueio documental seja aceito e a evidência final exigida esteja validada no servidor. Até lá, manter cartão ativo conhecido em destaque e sinalizar pendência quando conhecida. O servidor não pode detectar baixa ainda não recebida. Depois da confirmação, usar a data efetiva do desbloqueio para os três dias civis, mesmo que a baixa tenha sincronizado tarde. Nunca ocultar por idade enquanto a baixa estiver pendente. A baixa documental independe de encerramento da OS.

## Independência da experiência mobile
A captura, leitura embarcada, revisão e transação SQLite não dependem do servidor. Exibir “Salvo no aparelho” e estado de envio separadamente; fila assíncrona com retry e retomada ao abrir, respeitando restrições de Android. Nunca travar o registro aguardando rede.

## Atualização de catálogos para sugestões (rc4)
Aplicar delta e índices de busca SQLite atomicamente ou por troca de versão consistente; em falha, manter catálogo anterior e sinalizar atualização pendente. Conservar matrícula como texto, situação do cadastro e snapshots do evento. Atualização de catálogo não sobrescreve escolhas em revisão ou registros históricos. Matching não espera conexão; item ausente é proposta e pode ser reconciliado no servidor posteriormente.

## Delta hierárquico rc5
Aplicar atualização de catálogo e índices no SQLite atomicamente; pai ausente/inconsistente sinalizado sem criar vínculo automático. Preservar alvos confirmados, snapshots históricos e propostas provisórias. Conflitos de catálogo não encerram cartões; baixa por UUID e versão do cartão, sem cascata por TAG ou prefixo.

## Escrita pelo web (rc6)
Web grava pela API central, com os mesmos eventos, chaves idempotentes e versões usados pelo mobile; alterações autorizadas entram no feed de delta para os aparelhos. Conflitos web/mobile não usam último escritor; exibir divergência e encaminhar revisão. A leitura OCR não muda estado. Em perda de rede, manter dados na sessão enquanto possível e permitir retry/reconciliação pelo eventId; não prometer salvamento offline nem marcar baixa sem ACK. Rascunho central autenticado é proposta ADR-011; expiração e recuperação P13. Dashboard mantém RN06 em ambos canais.

## Segurança rc7
Outbox e imagens criptografadas; cada evento vincula ator/dispositivo, versão de autorização e horário. No retorno da rede revalidar conta, dispositivo e escopo; sessão vencida/revogada ou evento suspeito permanece em quarentena para análise autorizada, sem descartar evidência e sem ACK de aceitação indevida. Relógio não confiável sinalizado. Não bloquear registro local autorizado por falha do Maximo; estado físico não inferido. Conector futuro usa fila separada, não recebe chave do cliente.

## rc8 — compatibilidade durante upgrade
Manter UUID e outbox durável através de migrations, sem reset de banco/chaves/fotos. Testar atualização em modo avião e retransmissão idempotente com cliente anterior/novo conforme janela aprovada. Se versão incompatível, preservar pendências e mostrar orientação de contingência, sem ACK falso; rollback/restore exige reconciliação. Ver [ciclo](update-lifecycle.md).

## Retomada no Android

Room é a fonte de leitura da UI. Um trabalho único do WorkManager solicita a drenagem após commit, ao abrir o app e ao recuperar conectividade. A presença de Wi-Fi apenas dispara tentativa de acesso à API interna. Em falha transitória reagendar com backoff. Paginar a fila sem descartar dependências. Registrar ACK e avanço de cursor em transações locais. Conciliar fila persistida ao reiniciar, inclusive se o processo morreu antes do agendamento. Modalidade de execução em segundo plano é sujeita ao sistema operacional. Ver [ADR-017](adr/ADR-017.md).
