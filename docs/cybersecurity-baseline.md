# Baseline corporativo de cibersegurança — rc7
**Status:** requisitos propostos de alta exigência para aprovação interna. Não há acesso às normas privadas, topologia, contrato Maximo ou dispositivos da empresa. Não constitui certificação ISO/IEC/OWASP. Aplicar política corporativa mais restritiva compatível com segurança operacional; conflito exige análise formal, nunca relaxamento silencioso.

## 1. Zonas e fluxos (deny by default)
| Origem | Destino | Permissão proposta |
|---|---|---|
| Mobile/PC gerenciados | API/reverse proxy intranet | HTTPS 443, autenticação e escopo |
| API | SQL privado | TLS, porta fixa aprovada, conta mínima; sem cliente direto |
| API | Volume protegido e worker OCR web | serviço interno autorizado, autenticação, sem egress worker |
| Gestão TI | servidores | rede gestão, PAM/MFA, administração auditada |
| API | SIEM/backup/PKI internos | somente serviços necessários aprovados |
| Conector futuro isolado | API/fila restrita interna | identidade de serviço, sem SQL |
| Conector futuro | tenant Maximo cloud | HTTPS 443 via proxy/allowlist, somente após P16 |
| Qualquer zona Maximo Lock | OT, CLPs, SCADA, internet genérica | negar |
| Nuvem | aplicação intranet | negar novas conexões iniciadas externamente |

API/dashboard não são publicados; DNS interno, ACL/firewall e NAC/MDM, sem portas redirecionadas, sem acesso direto SQL, sem credenciais de domínio amplas. Não presumir que intranet é confiável. Separar TI de OT; nenhuma integração de controle. Desabilitar conector e egress de negócio no MVP. Infraestrutura de atualizações, certificados, MDM e distribuição pode exigir comunicação própria autorizada, fora do fluxo de dados do app. Conector em zona de integração corporativa, não ponte OT. Se conexão privada SaaS não existir, avaliar proxy restrito; não prometer VPN/Private Link. Validar fluxos com TI e capturas em homologação sem sondar OT.

## 2. Identidade e acesso
Conta individual interna (AD futuro), hash Argon2id ou KDF aprovado com salt, rate limit, RBAC e autorização por objeto/site/operação no servidor, segregação administrador vs operador, MFA para administração e provisionamento (e online conforme política). Sem senhas compartilhadas; matrícula não é credencial. Sessão offline assinada com escopo/validade/dispositivo e verificação local; desbloqueio pelo mecanismo OS aprovado, proposta 12h de validade a homologar; sem senha persistida. Revogação não é instantânea offline: reduzir janela, quarentena de eventos, revalidar ao reconectar, preservar evidências, contingência formal na expiração; não autorizar intervenção. MDM, criptografia de aparelho, OS atualizado, bloqueio, inventário, revogação e remoção remota quando conectado; dispositivos comprometidos/root/jailbreak não homologados, sinais não são garantia de integridade. Proibir BYOD não aprovado. Exigir certificado cliente/mTLS conforme PKI aprovada, ciclo de renovação sem bypass de TLS.

## 3. Dados, chaves e aplicações
SQLCipher no mobile, chaves aleatórias protegidas pelo Android Keystore, sem chave embutida; fotos e temporários AES-256-GCM ou AEAD homologado, nonce único, integridade e controle de chave. Evitar backups pessoais, galeria pública, clipboard/exportação não autorizada, proteger tela de recents onde suportado. Original preservado sob controle de acesso; derivadas sem metadados desnecessários. TLS 1.2+ (1.3 onde suportado e aprovado), cadeia PKI validada, sem accept-all; cert rotation e revogação testadas. O SQLite do servidor não tem criptografia nativa (ADR-025): BitLocker nos volumes/backup criptografado e criptografia de campos sensíveis na aplicação com chaves fora do banco conforme threat model; BitLocker não protege dados já acessíveis em servidor comprometido. Se política exigir TDE nativo ou recursos ausentes, revisar edição com TI. Fotos em volume privado protegido, não em webroot. Proteger backups em repositório separado, cópia imutável/offline, restauração conjunta SQL/fotos/auditoria, RPO/RTO aprovados. Browser com cookies Secure HttpOnly SameSite, CSRF, CSP sem CDN, HSTS com PKI homologada, controle de sessão, sem tokens/catálogos persistentes por padrão. Queries parametrizadas, schemas allowlist, proteção contra IDOR, XSS, SQLi, replay, mass assignment; validar também no backend. Upload valida bytes, tipo real, pixels, tamanho e timeout; worker de baixo privilégio sem internet, quota e fila, scan interno, não executar anexos. Erro OCR não impede formulário manual.

## 4. Operação e cadeia de suprimentos
Windows Server 2019: suporte estendido termina em 09/01/2029; exigir patching, EDR, hardening aprovado (CIS/Microsoft baseline quando aplicável), conta serviço sem admin, segregação dev/test/prod, plano de migração antes do fim do suporte. SQLite: monitorar tamanho do arquivo, espera de lock e backups agendados fora da aplicação (Agendador de Tarefas ou orquestrador). CI interna com lockfiles, SBOM CycloneDX/SPDX, licenças de código/pesos, hash/assinatura dos modelos, SAST/SCA/secrets, scanner de imagem e revisão de código, DAST e pentest autorizado. Não usar bibliotecas abandonadas sem revisão. Assinar release, MDM e atualização controlada com rollback; sem OTA público, analytics ou crash dumps externos. Não enviar dados industriais reais a copilotos/LLMs externos, inclusive logs, screenshots e fixtures. Telemetria interna minimizada. Gate sem vulnerabilidades críticas/altas não tratadas; riscos residuais formalizados pela TI, sem exceção silenciosa. Monitorar contas, acessos, falhas auth, alterações, exportações, sync, egress e fila; trilha append-only/protegida, hora NTP corporativa e SIEM, acesso restrito. Hash não comprova isolamento físico. Resposta a incidente: isolar dispositivo/conector, revogar credenciais, preservar evidências, notificar responsáveis e manter contingência física. Testar recuperação e alerta.

## 5. Privacidade e normas
LGPD: finalidade, necessidade, acesso e correção, base legal definida pelo controlador, retenção e descarte documentados; matrícula/nome/foto são dados pessoais ou confidenciais, não enviar a IA externa. DPO avalia RIPD, contrato e região do Maximo cloud, transferências internacionais (Res. ANPD 19/2024), incidentes com risco/dano relevante (Res. 15/2024: prazo geral 3 dias úteis para comunicação pelo controlador, exceções legais). Não presumir consentimento. Retenção de dashboard não equivale à retenção legal. Dados de teste sintéticos por padrão.

| Referência | Aplicação / evidência esperada |
|---|---|
| ISO/IEC 27001:2022 e 27002 | risco, acesso, fornecedores, incidentes, continuidade; matriz de controles e aprovação TI |
| ISA/IEC 62443-3-2/-3-3, -4-1/-4-2 conforme escopo | zonas/conduítes e ciclo seguro; análise risco TI/OT, regras firewall e testes; não atribuir SL sem avaliação |
| NIST SP 800-82r3 | segregação e disponibilidade OT; revisão de topologia |
| NIST SP 800-218 SSDF | build seguro, SBOM, revisão e correção |
| OWASP MASVS/MASTG | armazenamento, crypto, auth, network, platform, code, resilience, privacy; evidências mobile |
| OWASP ASVS 5.0 | propor L2 integral + L3 aplicáveis definidos pela TI; API/web, testes e justificativas de N/A |
| LGPD/ANPD | inventário dados, contrato, retenção, incidentes |
| NR-10 | evidências e contingência, sem controle ou autorização pelo app |

## 6. Gates
P14–P19, threat model STRIDE por fluxo (spoofing, alteração, repúdio, vazamento, indisponibilidade, elevação), inventário de ativos, pentest em homologação autorizado, restauração e evidência de egress, matriz de controles corporativa aprovada. AT65–84 MVP e AT85–88 futura integração. Sem dados reais até aprovação. Nenhum teste ou acesso ao ambiente corporativo realizado nesta revisão.

## rc8 — segurança do ciclo de vida
Aplicar RNF15–17, dependências e toolchains com versões resolvidas e suporte vigente, SBOM e assinatura por release, scanning de CVEs/licenças, PR revisado, gates internos, distribuição controlada sem OTA público e sem auto-deploy. Verificar egress após upgrade; nenhuma perda de pendência em migration/rollback. P20/P21 pendentes de TI; ver [ciclo de atualização](update-lifecycle.md).
