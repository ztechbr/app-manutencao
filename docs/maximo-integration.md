# Integração futura com IBM Maximo

**Fora do MVP.** Versão informada pelo usuário em discussão anterior: 9.2.7; confirmar se refere ao MAS, Manage ou build específico. Não utilizar endpoint, credencial ou ambiente real sem autorização do administrador.

## Descoberta com administrador
- Identificar versão, ambiente de homologação, base URL, autenticação (ex.: chave API de serviço aprovada), grupos e permissões de estruturas de objetos.
- Identificar objeto de equipamento (ASSETNUM, LOCATION ou TAG customizada), SITEID/ORGID, identificadores de pessoas/operadores/eletricistas, departamento e centro de custo. Definir cadastros inativos e política de atualização incremental.
- Identificar estrutura de OS, campos obrigatórios, workflow, estados permitidos, aprovação por trabalhador autorizado e permissões de anexos/DOCLINKS. MXAPIWO e MXAPIWODETAIL são candidatos a verificar, não contratos confirmados.
- Homologar referência externa única por cartão para reconciliação, associação exclusiva cartão/OS e regra por tipo de OS no desbloqueio. Confirmar tamanho, tipo e política de armazenamento de anexos.

## Fluxo lógico futuro (servidor somente)
1. Sincronizar cadastros oficiais e distribuir deltas aos celulares; propostas provisórias são validadas, não cadastradas automaticamente no Maximo.
2. Receber solicitação validada e intenção de criação prévia ou vínculo com OS existente. Verificar unicidade e adequação da OS, campos, equipamento/site e procedimento. Criar OS somente em workflow autorizado; armazenar identificador remoto retornado.
3. Consultar estado oficial; distinguir emitida de aprovada. Não liberar trabalho pelo aplicativo. Falha/offline exige contingência corporativa formal; reconciliação posterior não transforma OS pós-execução em prévia.
4. Anexar evidência inicial e, no desbloqueio registrado, evidência final na mesma OS; manter status de cada anexo e hash. Atualizar OS ou solicitar encerramento conforme tipo e aprovação do workflow. Não encerrar automaticamente por simples desbloqueio.
5. Se timeout após POST, consultar pela referência externa e reconciliar antes de repetir. Se não houver chave confiável, parar para revisão. Para anexos, usar chave/metadado de correlação e verificar existência antes de retry.

## Mapeamento candidato
| Maximo Lock | Destino a confirmar |
|---|---|
| TAG / site | ASSETNUM, LOCATION ou campo customizado + SITEID |
| Departamento/centro de custo | Campos organizacionais/contábeis homologados |
| Solicitante, operador, eletricista | Identificadores de pessoa/mão de obra conforme modelo |
| Tipo, descrição, data, local, procedimento | Campos obrigatórios de WORKORDER e extensões aprovadas |
| UUID e serial | Referência externa única aprovada |
| Foto inicial/final | Anexos associados à OS (DOCLINKS quando aplicável) |

## Aceite futuro
Testar homologação de criação/vínculo, autorização, leitura de estados, anexos, recusa, timeout, duplicidade, dados inativos e reconciliação. Sem escrita em produção até homologação e mudança de escopo aprovada. Retenção no servidor após envio: pendente TI/Segurança; não excluir automaticamente.

## Matrícula e referências de reconhecimento (rc4)
Confirmar no Maximo/RH qual atributo oficial corresponde à matrícula de quatro dígitos, escopo de unicidade, relação com PERSONID/identificador de mão de obra e disponibilidade de departamento/papel. Não assumir que PERSONID seja matrícula. Sincronizar como texto preservando zeros e disponibilizar apenas campos autorizados no cache. Cadastro provisório digitado não gera pessoa/equipamento no Maximo sem validação.

## Alvos de diferentes níveis rc5
Homologar com administração Maximo a correspondência de área, grupo/equipamento e dispositivo com ASSET, LOCATION ou campos específicos do site. Não pressupor que todos os códigos tenham ASSETNUM; não criar ativos/locais automaticamente. Caso não haja mapeamento válido do alvo confirmado, manter pendência de integração. Relação cartão/OS 1:1 permanece; nenhuma OS adicional para descendentes por inferência.

## Maximo na nuvem — decisão rc7
Maximo Lock permanece intranet. Fase futura, única exceção de egress de negócio: conector dedicado em zona de integração TI/DMZ corporativa aprovada (não DMZ industrial por pressuposto), usando fila/API restrita de saída e HTTPS ao tenant autorizado. Sem acesso SQL direto, sem internet genérica, sem callback inbound, sem conexão OT. Preferir conectividade privada se oferecida pelo contrato/provedor; caso contrário proxy corporativo com allowlist de FQDN/portas, TLS e egress monitorado, mediante aprovação. Não assumir disponibilidade de VPN/Private Link/mTLS no SaaS. Autenticação por identidade de serviço dedicada, chave API se suportada pelo tenant ou método homologado; segredo em cofre, rotação/revogação, permissões de objetos e ações mínimas, ambientes separados. Evitar chave em query string/log. Permitir somente endpoints/métodos autorizados; bloquear redirects a hosts não autorizados, validar resposta/schema e tamanho. Não transferir cache completo, logs, OCR bruto ou fotos para fins de IA. Enviar somente campos necessários à OS e evidências inicial/final aprovadas; confirmar contrato, localização, retenção, operadores e mecanismo LGPD de transferência internacional se aplicável. API/Maximo indisponíveis: preservar outbox, backoff, reconciliação, status separado; não abrir entrada externa nem usar conexão alternativa. Homologar em tenant de testes, sem dados reais até autorização. Gate P16/T037/AT85–88. Nenhum acesso efetivo ao tenant foi verificado.
