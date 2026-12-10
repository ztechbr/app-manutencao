# Checklist de revisão de segurança dos requisitos

- [ ] A especificação veda controle físico e autorizações automáticas, inclusive FORCE.
- [ ] O fluxo distingue OS local, emitida e aprovada e explicita contingência formal.
- [ ] A especificação define proteção de fotos, identidade offline, revogação e autorização por recurso.
- [ ] A especificação define comportamento para duplicação, conflito, perda de rede e arquivo parcial.
- [ ] A especificação exige confirmação humana e não inferência de campos ausentes.
- [ ] A especificação trata atualização incompleta do dashboard e acesso restrito à intranet.
- [ ] A especificação exige backup/restore e retenção aprovada antes de piloto.
- [ ] Nenhuma pendência crítica é substituída por suposição não aprovada.

Checklist do revisor; não é relatório de execução de testes.

- [ ] RF05 exige inferência embarcada, modelo disponível offline e nenhuma chamada mobile ao endpoint OCR web.
- [ ] RNF05/06 e ADR-008 cobrem fluxo simples, timeout, edição imediata, desempenho em aparelhos reais e testes de adoção; AT36–40 rastreados.

- [ ] RF22/RF23/RN11: web operacional sem câmera, OCR somente no servidor interno para PC, revisão/ranking navegador, RBAC, evidências, concorrência, entrada manual, sem egress; T028–T030 e AT57–64 rastreados.
- [ ] Web não afirma salvamento sem ACK; mobile preserva offline e não chama worker. Uploads temporários protegidos, limites, cancelamento e P13 revisados.

## rc7
- [ ] Princípio IX, RNF09–14, T031–37 e AT65–88 rastreados; futuro isolado.
- [ ] Kotlin/Compose decidido, versões e modelo a homologar; limites ADR-013 e testes em aparelhos reais.
- [ ] Sem egress aplicativo/OCR, sem conexão OT, sem Maximo no MVP; exceção futura aprovada e segregada.
- [ ] SQLCipher, arquivos e backups criptografados, identidade offline e revogação, SQLite do servidor sem criptografia nativa (ADR-025), Windows lifecycle.
- [ ] SBOM, pentest, LGPD, matriz corporativa e aprovação antes de piloto; nenhuma alegação de certificação.

## rc8
- [ ] Princípios X/XI, RNF15–17, T038–42, AT89–100 e matriz rastreados.
- [ ] Limite 3000 linhas físicas, alerta 2500, guard transversal, strict/lint, revisão e exclusões exatas de gerados definidos.
- [ ] Matriz suportada, lockfiles, SBOM, builds assinados, revisão de CVEs e gates sem auto-deploy/OTA público.
- [ ] Migração e recuperação preservam fotos, chaves, registros e outbox; contratos compatíveis, testes offline/egress/OCR após update, P20/P21 aprovadas antes de produção.

- [ ] P14 confirma frota Android. Evidências de reinício com outbox pendente e isolamento de sessões no dashboard anexadas aos casos AT101 e AT102.
