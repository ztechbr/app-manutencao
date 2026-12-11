# Esclarecimentos do solicitante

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
| 13 | Framework | Android nativo conforme ADR-015. A frota para piloto requer confirmação em P14. |
| 14 | Falha de IA | Preenchimento manual; fotografar ou anexar imagem; propor novo item |
| 15 | Servidor | Windows Server 2019 |
| 16 | Banco central | SQLite (alterado pelo responsável técnico em 03/12/2026, [ADR-025](adr/ADR-025.md); resposta original: SQL Server Express) |
| 17 | Televisores | A definir |
| 18 | Janela do dashboard | Todos os bloqueios elétricos, mecânicos e FORCE ativos em destaque até desbloqueio e baixa confirmada; desbloqueios confirmados em cor neutra no dia do desbloqueio e nos dois dias seguintes (hoje e dois anteriores na consulta); depois somente histórico. |
| 19 | Acesso dashboard | Todos os usuários autorizados da intranet |
| 20 | OS no desbloqueio | Atualizar/anexar ou solicitar encerramento conforme tipo de OS |
| 21 | Retenção de fotos | Definir com TI e Segurança |
| 22 | Correção após desbloqueio | Somente administrador, com auditoria |
| 23 | MVP | Aplicativo mobile e web operacional, SQLite mobile, servidor e dashboard |


Estas respostas são a **entrada** do solicitante. As decisões técnicas derivadas delas estão nos [ADRs](adr/README.md) e as pendências, no [registro de decisões](decisoes.md). As fotos recebidas mostram um único modelo de ficha; não há amostra validada para FORCE ou mecânico. O uso de TVs continua sem decisão.

## Complementos do solicitante por revisão

| Revisão | Complemento | Decisão resultante |
|---|---|---|
| rc2 | Ativos em destaque até a baixa confirmada; desbloqueados em neutro por três dias civis (resposta 18) | [ADR-004](adr/ADR-004.md) |
| rc3 | Reconhecimento exclusivamente no próprio aparelho, sem servidor; usabilidade e velocidade são requisitos de adoção, não melhorias futuras | [ADR-008](adr/ADR-008.md) |
| rc4 | Reconhecimento assistido pelos cadastros de TAG e de funcionários, incluindo matrícula de quatro dígitos opcional, sem mudar a ficha de papel; sugestões em botões e opção de digitar | [ADR-009](adr/ADR-009.md) |
| rc5 | Estrutura de TAGs: área (`W2`), equipamento ou grupo (`N3M03`) e dispositivo (`N3M03LS01`, fictício); os três níveis são alvos válidos | [ADR-010](adr/ADR-010.md), pendência P12 |
| rc6 | PC pelo navegador com as mesmas operações do mobile, sem câmera; imagem salva ou preenchimento manual; OCR no servidor só para o web | [ADR-011](adr/ADR-011.md), pendência P13 |
| rc7 | O Maximo da empresa está em nuvem | [ADR-002](adr/ADR-002.md) (emenda), [ADR-012](adr/ADR-012.md), pendência P16 |
| rc8 | Código próprio com limite de linhas por arquivo, domínio separado e atualizações com validação prática | [ADR-014](adr/ADR-014.md) |
| rc9 | Usar **DESBLOQUEIO** como termo oficial nos três tipos de cartão | Constituição (terminologia corporativa) |
| 03/12/2026 | Responsável técnico: limite de 3000 linhas; publicação no Easypanel; SQLite como banco central | [ADR-014](adr/ADR-014.md), [ADR-024](adr/ADR-024.md), [ADR-025](adr/ADR-025.md) |
| 08 e 09/12/2026 | Responsável técnico: senha da TI para configurar o servidor no app; um Dockerfile por serviço | [ADR-026](adr/ADR-026.md), [ADR-024](adr/ADR-024.md) |
| 10/12/2026 | Responsável técnico: exportar as tabelas de cadastro e reimportar pelo Excel atualizando quando a chave já existir; PoC de OCR com ficha modelo de campos fixos (NÚMERO DO BLOQUEIO, DEPTO, NOME DA PESSOA, TAG, OPERADOR, ELETRICISTA, DATA DD/MM/AA, HORA HH:MM, NR LACRE; desbloqueio: SOLICITANTE, ELETRICISTA, DATA, HORA), com layout que poderá mudar mantendo os mesmos campos | [ADR-027](adr/ADR-027.md), [ADR-020](adr/ADR-020.md) (emenda), pendência P24 |
| 10/12/2026 | Responsável técnico: no menu de administração, permitir criar e editar usuários e senhas | [ADR-028](adr/ADR-028.md) |
