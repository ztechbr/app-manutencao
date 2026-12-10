# Stack de referência rc11

Android nativo em Kotlin, Jetpack Compose e MVVM, Room sobre SQLite com SQLCipher, WorkManager, FastAPI em Python, FastAPI com Jinja2 para operações web e Streamlit para o dashboard. O servidor interno mantém Windows Server 2019 com banco central SQLite (ADR-025, substituiu SQL Server Express em 03/12/2026). Selecionar versões suportadas em conjunto com TI e registrar as versões efetivamente ensaiadas.
   
| Unidade | Dependências candidatas | Evidência antes do piloto |
|---|---|---|
| Android | CameraX, Compose, ViewModel/StateFlow, Room, driver SQLCipher compatível, WorkManager | Instalar release assinado no aparelho mais antigo. Abrir, fotografar, reiniciar, ler offline, atualizar e sincronizar. |
| Inferência | ONNX Runtime Android, OpenCV quando necessário, PP-OCRv5 Mobile Latin candidato | Paridade de exportação, p95, correções por campo, corpus reservado e memória em sequência de 30 fichas. |
| API | FastAPI, Pydantic, SQLAlchemy, Alembic e SQLite (módulo `sqlite3` do Python) | Concorrência com um escritor (WAL, `BEGIN IMMEDIATE`), migrations e queda de energia no host real. TLS confiável e processos recuperáveis após reinício. |
| PC operacional | FastAPI com Jinja2, assets locais, acesso à API | Upload e edição com autorização por objeto, cancelamento do OCR e conflito entre canais. |
| Painel | Streamlit em processo independente | Escopo por usuário/unidade, ausência de cache cruzado e ensaio do proxy com WebSocket. |
| Worker | Python, runtime ONNX CPU, fila durável e acesso mínimo a evidências | Timeout, repetição e saturação sem indisponibilizar API ou painel. |

Versões, SDK mínimo, ABI, driver, capacidade do host e licenças são itens de homologação. Entregar artefatos internos, manifesto de dependências e modelos. Distribuir app por MDM. Inventariar armazenamento, backup e restauração por serviço.

Para estilos de todas as interfaces web, seguir o [ADR-021](adr/ADR-021.md). A CI compila os estilos e inclui os arquivos resultantes nos artefatos.
