# Criar o MaximoLock com Claude CLI

Execute o Claude CLI na raiz extraída e solicite: “Leia create.md e execute a implementação descrita nele. Trabalhe nesta pasta e valide cada entrega.”

## Instrução ao agente

Leia diretamente todos os documentos abaixo na ordem indicada. Os links constituem a sequência de leitura. Consulte os HTMLs vinculados por layout.md como referência visual. Use os prompts Spec Kit como apoio, sem iniciar uma segunda especificação. A constituição, os requisitos vigentes e os ADRs aplicáveis orientam a implementação. O changelog contém escolhas históricas. Em conflito material registre a divergência, prossiga com trabalho independente e peça decisão somente para o ponto bloqueado.

1. [README.md](README.md)
2. [.specify/memory/constitution.md](.specify/memory/constitution.md)
3. [CHANGELOG.md](CHANGELOG.md)
4. [specs/001-mvp/spec.md](specs/001-mvp/spec.md)
5. [docs/esclarecimentos.md](docs/esclarecimentos.md)
6. [docs/adr/README.md](docs/adr/README.md)
7. [docs/adr/ADR-001.md](docs/adr/ADR-001.md)
8. [docs/adr/ADR-002.md](docs/adr/ADR-002.md)
9. [docs/adr/ADR-003.md](docs/adr/ADR-003.md)
10. [docs/adr/ADR-004.md](docs/adr/ADR-004.md)
11. [docs/adr/ADR-005.md](docs/adr/ADR-005.md)
12. [docs/adr/ADR-006.md](docs/adr/ADR-006.md)
13. [docs/adr/ADR-007.md](docs/adr/ADR-007.md)
14. [docs/architecture.md](docs/architecture.md)
15. [docs/technology-stack.md](docs/technology-stack.md)
16. [docs/nr10-compliance.md](docs/nr10-compliance.md)
17. [docs/cybersecurity-baseline.md](docs/cybersecurity-baseline.md)
18. [docs/security.md](docs/security.md)
19. [docs/data-model.md](docs/data-model.md)
20. [docs/tag-hierarchy.md](docs/tag-hierarchy.md)
21. [docs/sync.md](docs/sync.md)
22. [docs/api-contracts.md](docs/api-contracts.md)
23. [docs/maximo-integration.md](docs/maximo-integration.md)
24. [docs/ai-embedded-limits.md](docs/ai-embedded-limits.md)
25. [docs/mobile-ux-ai.md](docs/mobile-ux-ai.md)
26. [docs/stitch/maximo_lock_design_system.md](docs/stitch/maximo_lock_design_system.md)
27. [docs/layout.md](docs/layout.md)
28. [docs/web-app.md](docs/web-app.md)
29. [docs/engineering-standards.md](docs/engineering-standards.md)
30. [docs/update-lifecycle.md](docs/update-lifecycle.md)
31. [docs/referencias.md](docs/referencias.md)
32. [specs/001-mvp/plan.md](specs/001-mvp/plan.md)
33. [specs/001-mvp/tasks.md](specs/001-mvp/tasks.md)
34. [docs/rastreabilidade.md](docs/rastreabilidade.md)
35. [docs/acceptance-tests.md](docs/acceptance-tests.md)
36. [specs/001-mvp/checklists/requirements.md](specs/001-mvp/checklists/requirements.md)
37. [specs/001-mvp/checklists/security.md](specs/001-mvp/checklists/security.md)
38. [speckit-prompts.md](speckit-prompts.md)
39. [docs/implementacao/registro-tarefas.md](docs/implementacao/registro-tarefas.md)
40. [docs/implementacao/decisoes.md](docs/implementacao/decisoes.md)
41. [docs/implementacao/operacao.md](docs/implementacao/operacao.md)
42. [docs/implementacao/evidencia-emulador-2026-12-03.md](docs/implementacao/evidencia-emulador-2026-12-03.md)
43. [contracts/ranking.md](contracts/ranking.md)
44. [docs/adr/ADR-008.md](docs/adr/ADR-008.md)
45. [docs/adr/ADR-009.md](docs/adr/ADR-009.md)

## Execute a construção do MVP

1. Inventarie a pasta e ferramentas. Preserve trabalho existente. Registre decisões pendentes, prepare dados sintéticos, ferramentas fixadas e gates de qualidade de T038. Mantenha um registro por tarefa com estado, arquivos e evidências.
2. Siga as dependências de tasks.md. Construa as PoCs de captura, leitura local Android e worker interno de OCR no PC. Meça os critérios em hardware disponível. Separe evidência real de teste simulado.
3. Implemente núcleo do domínio, contratos, migrations, FastAPI e banco SQLite do servidor (ADR-009). Entregue um fluxo integrado de abertura, foto, outbox, sincronização idempotente e desbloqueio antes de ampliar as telas.
4. Complete os fluxos móveis em Kotlin/Compose e os fluxos web em FastAPI/Jinja2. Implemente consulta e dashboard Streamlit e compile os estilos Tailwind dos dois canais pelo ADR-007. Teste revisão humana, cadastros provisórios, perfis e conflitos entre canais.
5. Execute testes automatizáveis de domínio, contrato, integração, UI, migração e recuperação. Relacione cada resultado ao requisito e caso AT. Marque hardware, MDM, aprovações e ensaios industriais indisponíveis como pendentes. Escopo completo significa o MVP especificado. Maximo real, AD e demais itens futuros seguem o backlog próprio.
6. Entregue código, dependências fixadas, comandos efetivamente testados de build, inicialização, migração e execução de testes. Atualize README, referências dos ADRs, rastreabilidade e changelog no mesmo conjunto de alterações. Revise os caminhos deste roteiro ao adicionar documentos. Informe o que foi executado, as limitações e os bloqueios de piloto. A criação do projeto não autoriza implantação industrial.
