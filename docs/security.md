# Segurança, confidencialidade e auditoria

## Controle de acesso (matriz proposta, sujeita a P03)
| Ação | Solicitante/operador/eletricista autorizado | Consulta intranet | Administrador |
|---|---|---|---|
| Ver dashboard resumido | Sim | Sim | Sim |
| Registrar abertura/desbloqueio | Conforme autorização e tipo de intervenção | Não | Somente se também autorizado operacionalmente |
| Editar antes do desbloqueio | Conforme responsabilidade e versão | Não | Conforme regra homologada |
| Propor novo cadastro | Sim | Não | Sim |
| Validar cadastro/importar | Não | Não | Sim |
| Corrigir após desbloqueio | Não | Não | Sim, com justificativa |
| Ver foto/dados pessoais | Conforme necessidade e perfil | Somente se autorizado especificamente | Conforme necessidade e perfil |
| Autorizar trabalho/energização/force físico | Não pelo aplicativo | Não | Não pelo aplicativo |

## Controles de TI
- Gestão de usuários ([ADR-028](adr/ADR-028.md)): somente ADMIN pela web, dentro das próprias unidades; senha de 10 a 128 caracteres com letras e números e sem o login; mudança de acesso ou senha encerra sessões e concessões offline; sem exclusão; auditoria sem senha.
- Login próprio: hash resistente a força bruta no servidor (ex.: Argon2id conforme stack aprovada), proteção contra tentativas, revogação e expiração; não armazenar senha no celular. Sessão offline provisionada, limitada e revogação efetiva quando reconectar. Definir janela e procedimento em caso de revogação durante offline.
- Chaves e tokens em Android Keystore; proteção efetiva de SQLite e imagens em repouso, inclusive backups. MDM, bloqueio de tela, dispositivo perdido e recuperação avaliados com TI. Não permitir backup pessoal, galeria pública ou compartilhamento irrestrito de imagens.
- TLS com validação de certificado; sem bypass em produção. Segmentar rede e limitar egress. SQL privado; credenciais servidor/Maximo em secret store autorizado. Sem API pública de IA, relatórios de erro externos, telemetria ou envio a agentes de programação.
- Upload: validar conteúdo real, tipo/tamanho, hash, nome seguro; não confiar em EXIF nem executar conteúdo; remover metadados desnecessários de derivadas sem alterar original protegido. Acesso por endpoint autenticado; ACL do volume e backups criptografados conforme política.
- Logs com IDs pseudonimizados quando possível, sem senha/token/foto/texto manuscrito; trilha de auditoria com acesso restrito, versionada e protegida contra alteração não autorizada. Auditoria de leitura sensível conforme política.
- Importar CSV/Excel com validação de colunas, tamanho e tipos, sem macros, fórmulas executadas ou SQL concatenado. Relatório de erros, preview e confirmação antes da aplicação.
- Validar LGPD, finalidade, necessidade, retenção e descarte com responsáveis da empresa. Não presumir consentimento ou retenção indefinida.

## Ameaças e controles a verificar
Roubo de dispositivo → proteção em repouso e revogação; foto adulterada → hash e original imutável lógico; abuso de conta → RBAC e auditoria; retry → idempotência; relógio incorreto → confirmação e timestamps distintos; exposição por URL → autorização por recurso; inferência externa → firewall e teste de tráfego; dependência vulnerável → inventário, análise e atualizações; ransomware/falha de disco → backup e restore testados. Hash não comprova veracidade do estado físico.

## Gate de produção
Aprovar matriz de permissões, contingência, privacidade, retenção, distribuição, backups e resposta a incidentes. Nenhuma alegação de conformidade sem validação da empresa.

## Inferência embarcada — rc3
Proibir inferência remota para mobile e inferência em nuvem para todos os canais. O único endpoint OCR/HTR é interno, autenticado e destinado ao web PC (rc6). Modelo e dependências provisionados por canal autorizado, com versões, hashes, licenças e verificação de ausência de downloads em uso. Testar modo avião e servidor desligado; inspecionar tráfego e telemetria. Fotos mobile só seguem à API corporativa de sincronização, nunca para reconhecimento remoto.

## Catálogo local (rc4)
Matrícula é dado pessoal e referência de cadastro, não fator de autenticação. Aplicar acesso por perfil, minimização, proteção do SQLite e logs, sem exportar catálogo ou fotos para IA externa. Preservar somente valores de reconhecimento necessários à revisão/auditoria conforme retenção aprovada; não registrar listas completas de candidatos em logs. Seleção de funcionário não concede autorização industrial.

## Segurança do web e worker (rc6)
Aplicar RBAC também no upload/OCR e nas mutações web; acesso ao dashboard não concede escrita. Sessão web segura (cookies HttpOnly/Secure/SameSite quando aplicável), proteção CSRF, XSS/CSP, expiração e logout, sem dados sensíveis em localStorage/cache persistente por padrão. Validar conteúdo real, limites de bytes e pixels e decodificar em worker com privilégio mínimo, sem execução de arquivos ou egress. Isolar temporários fora do webroot, com expiração aprovada e acesso por proprietário/perfil. Não devolver resultados de outro usuário; não usar OCR para autorizar trabalho. Separar permissões web/mobile; monitorar saturação sem logar imagens ou texto. Em falha de rede, não indicar registro salvo sem ACK.

## Requisitos adicionais obrigatórios rc7
Aplicar [baseline de cibersegurança](cybersecurity-baseline.md) e princípio IX. Login local significa serviço de identidade próprio interno, não contas anônimas ou senha local armazenada. Exigir dispositivo gerenciado, sessão offline assinada/expirável e revogação na reconexão; dados pendentes de sessão revogada ficam protegidos para revisão, nunca enviados como eventos autorizados. SQLCipher por instalação com chave protegida; fotos com AEAD AES-256-GCM em módulo auditado, nonce único, chave separada; backups protegidos. TLS 1.2+ e cadeia PKI corporativa, mTLS de dispositivo/serviços quando homologado. Sem bypass de TLS. Browser com CSP sem CDN, CSRF e cookies; limitar acesso a catálogos por perfil. Desabilitar telemetria, atualização pública e debug em release. Não confiar em header de canal para autorização. Maximo cloud só futuro por conector segregado, saída explícita e payload mínimo; sem chave no cliente e sem exposição inbound. AT65–84, AT85–88 futuros.

## rc8 — segurança do ciclo de vida
Aplicar RNF15–17, dependências e toolchains com versões resolvidas e suporte vigente, SBOM e assinatura por release, scanning de CVEs/licenças, PR revisado, gates internos, distribuição controlada sem OTA público e sem auto-deploy. Verificar egress após upgrade; nenhuma perda de pendência em migration/rollback. P20/P21 pendentes de TI; ver [ciclo de atualização](update-lifecycle.md).

## Identidade do dashboard

Integrar o painel ao login próprio da intranet no MVP. Usar credencial curta da sessão individual restrita à API de leitura. A API decide acesso a cada unidade e recurso. Segredos ficam no servidor. Validar TLS, origem WebSocket e expiração no proxy interno. Desabilitar telemetria e recursos públicos no painel. A falha do provedor externo de internet deve ser ensaiada com intranet ativa.
