# Checklist de qualidade dos requisitos (pré-revisão)

- [ ] Stakeholders confirmaram escopo e distinção MVP/futuro.
- [ ] Relação 1:1 e unicidade física/escopo serial esclarecidos.
- [ ] Campos e modelos de cada tipo validados ou explicitamente marcados como não homologados.
- [ ] Semântica dos estados e janela civil definidas: ativos de qualquer idade destacados até baixa confirmada; desbloqueios confirmados em cor neutra no dia do desbloqueio + dois dias; histórico preservado; status textual; sem confundir registro digital com estado físico.
- [ ] Contingência, permissões, fotos, revisão humana e retenção especificadas ou gate identificado.
- [ ] Requisitos de segurança e ausência de comunicação externa verificáveis.
- [ ] Critérios mensuráveis da PoC e desempenho definidos para a entrega que os exige.
- [ ] Requisitos possuem critérios de aceitação, dependências e tarefas rastreáveis.
- [ ] Integração real e AD explicitamente fora do MVP; nenhuma aprovação presumida.
- [ ] Pendências críticas têm responsáveis e impacto documentado.

Revisão humana pendente. O Spec Kit poderá regenerar seu checklist padrão. Não marcar aprovação sem evidência.

- [ ] RF05 exige inferência embarcada, modelo disponível offline e nenhuma chamada mobile ao endpoint OCR web.
- [ ] RNF05/06 e ADR-008 cobrem fluxo simples, timeout, edição imediata, desempenho em aparelhos reais e testes de adoção; AT36–40 rastreados.

- [ ] RF20/RN09: matrícula textual de quatro dígitos e busca por nome/TAG/matrícula; homônimos, divergências, botões de sugestões e digitação/proposta; sem confirmação automática.
- [ ] AT41–48 e T026 rastreados; avaliação OCR bruto × ranking × confirmação, preservando metas ADR-008 e execução offline.

- [ ] RF21/RN10/T027/AT49–56: três níveis de TAG, confirmação explícita, exceções e P12, filtros e nenhuma propagação de baixa/isolamento; validação offline e métricas por nível.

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
