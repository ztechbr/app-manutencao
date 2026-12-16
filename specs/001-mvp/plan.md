# Plano técnico — 001-mvp

**Status:** preliminar, sem execução. Constituição prevalece. Plataforma servidor Windows Server 2019 com banco SQLite (ADR-025, substituiu SQL Server Express em 03/12/2026); mobile SQLite. Kotlin/Jetpack Compose selecionado; bibliotecas, versões e modelo de leitura pendentes de homologação.

## Contexto técnico
- Android em dispositivo corporativo; câmera, seletor de arquivo, listas pesquisáveis, armazenamento privado e autenticação provisionada.
- API FastAPI, worker OCR e servidor Streamlit em processos independentes. Web operacional Jinja2. Homologar Python, driver SQL, serviço Windows e proxy com TI.
- SQLite no servidor (ADR-025): arquivo em disco local, WAL, `synchronous=FULL`, `BEGIN IMMEDIATE`, uma instância da API; fotos em volume privado, banco com metadados e hash; não expor compartilhamento aos clientes.
- Backup do SQLite pelo CLI (`maximolock.cli backup`) agendado no Agendador de Tarefas ou no orquestrador, com conta dedicada e logs.
- Maximo: adaptador desativado/fixture sintética, sem credenciais reais; AD futuro.

## Fases e gates

| Fase | Entrega | Gate de saída |
|---|---|---|
| 0 | Constituição, spec e esclarecimentos | Aprovação do escopo e princípios; pendências categorizadas |
| 1 | PoC câmera, SQLite e HTR embarcado nos dois SOs | ADR de stack com métricas; decisão do produto sobre HTR |
| 2 | Domínio, autenticação, cadastros/importação | Testes de validação e perfis |
| 3 | Fluxo de abertura/desbloqueio e evidências offline | Regras e integridade verificadas em ambos SOs |
| 4 | API, SQL, fotos, fila e conflitos | Testes de recuperação e idempotência |
| 5 | Dashboard, operações e administração web | Ativos destacados até baixa, neutros na janela civil, histórico preservado, RBAC, frescor e filtros verificados (AT11/22/31–35) |
| 6 | HTR integrado, testes e implantação de homologação | Sem egress externo; testes de PoC e regressão; sem integração real |
| Futuro | Maximo, AD, TV se aprovada | Nova especificação e homologação operacional |

## PoC de reconhecimento e framework
1. Inventariar modelos/OS/RAM, requisitos corporativos, permissão para módulos nativos, distribuição privada.
2. Validar Kotlin/Compose (Gradle local) com uma tela de foto, SQLite SQLCipher e chamada de inferência. Verificar Android, manutenção, acessibilidade, build, dependências e licenças.
3. Testar recorte de regiões da ficha, correção de perspectiva, OCR do serial e HTR de manuscritos em português; avaliar modelo visual compacto versus pipeline especializado. SLM textual não lê imagem sozinho.
4. Medir precisão exata por campo (serial, TAG, nomes, datas), CER, taxa de abstenção, tempo p50/p95, RAM e tamanho do modelo; testar letra difícil, sombra, data sem ano, abreviações e campos vazios. Usar amostras sintéticas/consentidas autorizadas e conjunto de teste separado. Sem upload externo.
5. Testar PP-OCRv5 Mobile Latin via ONNX Runtime Mobile como candidato principal; comparar HTR adaptado se necessário; ML Kit somente em laboratório autorizado, por métricas externas. Gemma 3n E2B apenas experimental e local. Testar frio/quente, modo avião, servidor desligado, memória, bateria, tempo limite e edição imediata. Usar metas de docs/mobile-ux-ai.md. Registrar ADR, licença, hash e versão de modelos; nunca validar automaticamente campos críticos. Caso não atinja os gates, otimizar, adaptar modelo ou rever dispositivos com aprovação, sem transferir a inferência mobile ao servidor.

## Organização proposta
```
mobile/          # interface, domínio, armazenamento, reconhecimento, sync
backend/         # API, autenticação, domínio, repos, jobs, adaptador Maximo
web/             # registro, desbloqueio, dashboard e administração
tests/           # contratos, integração, e2e e fixtures sintéticas
```

## Artefatos de desenho
- [Arquitetura](../../docs/architecture.md), [dados](../../docs/data-model.md), [sincronização](../../docs/sync.md), [contratos](../../docs/api-contracts.md).
- [Segurança](../../docs/security.md), [integração futura](../../docs/maximo-integration.md), [NR-10](../../docs/nr10-compliance.md).
- [Testes](../../docs/acceptance-tests.md), [rastreabilidade](../../docs/rastreabilidade.md).

## Constitution check (pré-implementação)
I–XI atendidos em intenção documental; execução não verificada. Verificar ausência de interfaces de comando industrial, egress, autoaprovação e integração real; testes e matriz precisam ser executados. Kotlin/Jetpack Compose é decisão de produto; bibliotecas/modelos e versões serão homologados. Não avançar para uso real enquanto P01–P21 aplicáveis não forem aprovadas.

## Stack selecionada e bibliotecas candidatas rc7
Android nativo em Kotlin, Jetpack Compose e MVVM, Room sobre SQLite com SQLCipher, WorkManager, FastAPI em Python, FastAPI com Jinja2 para operações web e Streamlit para o dashboard. OCR Android via ONNX Runtime local, OCR do PC via worker CPU interno. Validar versões, pesos, licença e desempenho.

## Plano complementar rc4 — busca local assistida
PoC T005 compara OCR bruto e OCR + matching de catálogo; T026 integra busca por nome/matrícula/TAG, botões de seleção e propostas provisórias. Avaliar índices SQLite, normalização por campo e distância de edição (implementação local, sem SLM adicional). Medir escala de cadastro real, top-1/top-3, falsas sugestões, abstenção e latência foto→sugestões dentro de ADR-008. Testar importação com zeros, atualizações de catálogo, dados faltantes e homônimos. Selecionar limites e pesos após PoC, sem forçar correspondência nem alterar dado oficial. AT41–48 e RF20/RN09 complementam gates anteriores.

## Plano complementar rc5
T027 implementa parser posicional, catálogo hierárquico, busca local, migração de IDs, filtros e testes AT49–56. PoC T005 mede latência e precisão por nível; T021/T023 verificam ausência de propagação de estado e consistência com RF21/RN10. Exceções P12 não devem ser inventadas. Ver docs/tag-hierarchy.md.

## Plano complementar rc6
PoC T028: provar upload de arquivo no PC, OCR interno, ranking no navegador e cancelamento, com CPU/RAM/carga e dados sintéticos, sem egress. T029: implementar web operacional, evidências, RBAC, registros idempotentes e conflitos entre canais. T030: integrar worker isolado, filas e timeout, medir UX web e testar independência mobile. Usar schemas e vetores de teste comuns para validações e ranking; não exigir código de UI idêntico. FastAPI com Jinja2 é baseline web; API FastAPI atrás do proxy corporativo e worker ONNX CPU como proposta; homologar versões e capacidade antes do piloto. Gate AT57–64 e P13 antes de piloto web.

## Gates técnicos e de cibersegurança rc7
Fase 0: T031 threat model, classificação, matriz de fluxos e decisões P14–P19. Fase 1: T032 build assinado, compatibilidade Android/ORT/SQLCipher, PoC OCR conforme ADR-013, testes de ausência de egress. Fases 2–5: T033 identidade/dispositivo/criptografia, T034 hardening/API/web/worker, T035 auditoria/SIEM/backup e cadeia de suprimentos. Fase 6: T036 pentest autorizado, recuperação e evidências AT65–84; T023 depende de T036. T037 apenas futuro: conector Maximo cloud isolado, aprovação contratual/LGPD, homologação e testes AT85–88. Não habilitar egress Maximo no MVP. ADRs registram versão, licença, hash, compatibilidade, CVEs e rollback. [Stack](../../docs/technology-stack.md), [limites IA](../../docs/ai-embedded-limits.md), [baseline](../../docs/cybersecurity-baseline.md).

## Plano rc8 — engenharia e manutenção
T038 na fase 0 antes do bootstrap: ADR de módulos, padrões e CI com lint, strict, max-lines e guard transversal. T039 na fase 1: matriz de versões, pin de ferramentas, lockfiles e build local, inventário/SBOM e validação Android/ORT; estabelecer baseline. T040 nas fases 2–4: contratos e migrations expand-contract, versões N/N-1 propostas, testes de atualização offline com outbox e fotos. T041 fase 6: ensaio de upgrade, rollback/roll-forward, distribuição piloto e regressão, T042 gate final. T023 depende também de T042. Não avançar para piloto sem aprovação P20/P21. Ver [engenharia](../../docs/engineering-standards.md) e [atualização](../../docs/update-lifecycle.md).

## Plano complementar 0.7.0 (10/12/2026)

- **Usuários e senhas (T049, [ADR-028](../../docs/adr/ADR-028.md)).** Fase 2, já entregue: tela `/web/admin/usuarios` para criar, editar, desativar e redefinir senha, sem mudança de esquema. Política de senha, encerramento de sessões e concessões offline ao mudar acesso, proteção contra autorrebaixamento e último ADMIN, auditoria sem senha. Integração AD continua futura (T025, P15).

## Plano complementar 0.6.0 (10/12/2026)

- **PoC da ficha modelo (T048, [ADR-020](../../docs/adr/ADR-020.md)).** Fase 1, junto ao T005. O conjunto de 13 campos é fixo e o layout é dado em `contracts/ficha-layout.json`. Primeiro, imprimir a ficha `ML-ELE-L1` e coletar o corpus sintético. Depois, implementar a localização pelos marcadores e o recorte por campo, que não dependem do modelo. Por fim, quando P17 liberar o modelo, ligar o reconhecimento com alfabeto restrito. Medir por campo e comparar com a ficha atual. Protocolo em [poc-ficha](../../docs/poc-ficha/README.md). Trocar o layout depois é uma nova entrada no JSON, sem mudar código.
- **Exportação e importação de cadastros (T047, [ADR-027](../../docs/adr/ADR-027.md)).** Fase 2, já entregue: XLSX no layout da importação e *upsert* pela chave, com versão, `seq` e auditoria por registro alterado.

- **Ajustes do teste em campo (15/12/2026, propostos).** Fase 4, só no app Android, sem mudar contrato nem servidor: lista de cartões abertos (RF28, [ADR-029](../../docs/adr/ADR-029.md)), desbloqueio sem foto e foto final posterior (RF29, ADR-031 e ADR-034), catálogo completo e busca rápida (RF30, ADR-033 e ADR-035), Voltar, Cancelar e rótulo Eletricista (RNF19, ADR-030 e ADR-032). A leitura no aparelho (RF05) segue pendente de P17; a PoC da ficha (ADR-020) fica para implementação futura. Pendente no servidor: `hasMore` em `catalog.delta` (AT122).
