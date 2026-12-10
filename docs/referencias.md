# Referências e base documental

Consultadas em 29/11/2026, salvo material fornecido pelo usuário.

## Materiais de origem
- SDD.pdf do professor, páginas 2–3 (especificação e benefícios), 5 (README/constituição/funcionalidade/implementação), 7–9 (GitHub Spec Kit, fluxo completo e análise). Arquivo original não incluído no ZIP.
- Quatro fotografias da ficha física de bloqueio (modelo PERIGO / EQUIPAMENTO EM MANUTENÇÃO): campos observados no dicionário; sem transcrever nomes ou TAGs reais. Arquivos não incluídos por confidencialidade.
- Respostas 1–23 e complementos do solicitante, consolidados em esclarecimentos.md. O briefing anterior 0.1 foi substituído pelas decisões mais recentes (incluindo FORCE, SQL Express, janela civil e reconhecimento exclusivamente embarcado (rc3)).

## Referências externas oficiais
- GitHub Spec Kit: https://github.com/github/spec-kit
- Quickstart: https://github.com/github/spec-kit/blob/main/docs/quickstart.md — fluxo completo e inicialização.
- Agentic SDD: https://github.com/github/spec-kit/blob/main/docs/reference/agentic-sdd.md — comandos e variação por agente.
- MTE NR-10 (redações, vigência e portarias): https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadoras/normas-regulamentadoras-vigentes/norma-regulamentadora-no-10-nr-10
- SQLite, usos apropriados: https://www.sqlite.org/whentouse.html
- SQLite, WAL: https://www.sqlite.org/wal.html
- SQLite, API de backup online: https://www.sqlite.org/backup.html
- (Histórico até 03/12/2026, antes do ADR-025) Microsoft SQL Server 2022, edições e limites: https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2022
- IBM Maximo Manage API: https://developer.ibm.com/apis/catalog/maximo--maximo-manage-rest-api/api/API--maximo--maximo-manage-rest-api
- IBM anexos REST: https://www.ibm.com/docs/en/masv-and-l/maximo-manage/cd?topic=apis-handling-attachments
- IBM estruturas de objetos e grupos: https://www.ibm.com/docs/en/masv-and-l/cd?topic=groups-object-structures-security

Referências públicas suportam a metodologia, compatibilidade e possibilidades de integração. Não comprovam configuração efetiva da empresa, permissões, homologação, desempenho ou conformidade. As propostas técnicas estão nos [ADRs](adr/README.md) e as pendências no [registro de decisões](decisoes.md).

## Referências da revisão rc3
- PaddleOCR modelos de reconhecimento: https://www.paddleocr.ai/latest/en/version3.x/module_usage/text_recognition.html
- Android: https://www.paddleocr.ai/v3.1.0/en/version3.x/deployment/on_device_deployment.html
- ML Kit: https://developers.google.com/ml-kit/vision/text-recognition/v2
- Gemma 3n: https://huggingface.co/google/gemma-3n-E2B-it-litert-lm
Compatibilidade genérica não comprova qualidade de manuscritos em português ou desempenho nos aparelhos da empresa.

## Referências rc7 — verificação pública
- PaddleOCR reconhecimento: https://www.paddleocr.ai/main/en/version3.x/module_usage/text_recognition.html
- PaddleOCR idiomas: https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md
- ORT mobile: https://onnxruntime.ai/docs/tutorials/mobile/
- ML Kit termos: https://developers.google.com/ml-kit/terms
- IBM API keys: https://www.ibm.com/docs/en/masv-and-l/maximo-manage/cd?topic=apis-api-keys ; SaaS: https://www.ibm.com/support/pages/integration-maximo-public-saas
- ISO 27001: https://www.iso.org/standard/27001 ; IEC 62443: https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards
- NIST OT: https://csrc.nist.gov/pubs/sp/800/82/r3/final ; SSDF: https://csrc.nist.gov/pubs/sp/800/218/final
- OWASP ASVS: https://owasp.org/projects/ASVS ; MASVS: https://mas.owasp.org/MASVS/
- LGPD: https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm ; ANPD incidentes: https://www.gov.br/anpd/pt-br/canais_atendimento/agente-de-tratamento/comunicado-de-incidente-de-seguranca-cis
- ANPD transferências: https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd/resolucao-cd-anpd-no-19-de-23-de-agosto-de-2024
- Windows Server 2019: https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2019 ; SQL 2022 edições: https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2022


## Engenharia rc11
- [Arquitetura offline-first Android](https://developer.android.com/topic/architecture/data-layer/offline-first)
- [Room](https://developer.android.com/training/data-storage/room)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit e autenticação](https://docs.streamlit.io/develop/concepts/connections/authentication)

## Referências por decisão

| Grupo de referências | ADR |
|---|---|
| Materiais de origem (SDD.pdf, briefing 0.1, fotos da ficha), Spec Kit, Quickstart e Agentic SDD | [ADR-001](adr/ADR-001.md) |
| NR-10, IBM Maximo (API, anexos, estruturas, API keys, SaaS) | [ADR-002](adr/ADR-002.md) |
| Windows Server 2019 e SQL Server 2022 (histórico) | [ADR-007](adr/ADR-007.md) |
| PaddleOCR, ML Kit e Gemma 3n (rc3) | [ADR-008](adr/ADR-008.md) |
| ISO 27001, IEC 62443, NIST, OWASP, LGPD e ANPD (rc7) | [ADR-012](adr/ADR-012.md) |
| PaddleOCR idiomas, ONNX Runtime mobile e termos do ML Kit (rc7) | [ADR-013](adr/ADR-013.md), [ADR-020](adr/ADR-020.md) |
| Android offline-first e Room (rc11) | [ADR-015](adr/ADR-015.md), [ADR-016](adr/ADR-016.md), [ADR-017](adr/ADR-017.md) |
| FastAPI e Streamlit com autenticação (rc11) | [ADR-018](adr/ADR-018.md), [ADR-019](adr/ADR-019.md) |
| CLI standalone do Tailwind | [ADR-021](adr/ADR-021.md) |
| SQLite: usos apropriados, WAL e backup online | [ADR-025](adr/ADR-025.md) |