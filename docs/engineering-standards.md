# Engenharia e Clean Code

Organizar por comportamento de negócio. Os nomes AbrirCartao, RegistrarDesbloqueio e ConfirmarEvidencia devem identificar operações distintas. Persistir a matrícula como texto. Identificar o cartão pelo UUID, inclusive quando vários cartões compartilham uma TAG.

| Pasta proposta | Responsabilidade | Fronteira de revisão |
|---|---|---|
| mobile/ | Compose renderiza estado imutável. ViewModel recebe intenções e observa Flow do repositório. Casos de uso coordenam regras. | Composable e ViewModel não executam SQL, HTTP ou inferência. Room e WorkManager são adaptadores. Injete relógio e gerador de UUID quando necessário para teste. |
| backend/ | Routers FastAPI traduzem HTTP. Casos de uso validam permissão e transição. Repositórios controlam persistência. | Sessão SQL por unidade de trabalho. O caso de uso define o commit. DTOs Pydantic na fronteira, entidades de domínio independentes de FastAPI e SQLAlchemy. |
| web/ e dashboard/ | Jinja2 conduz operação humana. Streamlit renderiza consultas. | Sem acesso a SQL, sem segredo privilegiado no cliente e sem cópia da regra de baixa no painel. |
| ocr-worker/ | Extração de sugestões a partir de jobs do PC. | Resultado tardio nunca sobrescreve edição humana. |
| contracts/ e tests/ | OpenAPI versionada, exemplos e fixtures sintéticas compartilhadas. | Implementações Kotlin e Python devem concordar nos mesmos casos de fronteira. |

Use composição e nomes de domínio. Extraia portas onde há dependência externa ou necessidade concreta de substituição. Evite classes-base genéricas, wrappers sem comportamento, tratamento amplo de exceção que retorne sucesso e lógica duplicada por canal. Diferencie indisponibilidade transitória, rejeição de autorização e conflito de versão. Registre código de erro e correlação sem payload pessoal.

## Revisão e CI proposta

- Kotlin: formatter ktlint, detekt, Android Lint, testes unitários de domínio, instrumentados Room/migrations e Compose em build representativo.
- Python: Ruff, verificação estática com mypy, pytest, testes de contrato e integração no banco SQLite do servidor (mesma configuração de produção: WAL, `BEGIN IMMEDIATE`). Testar disputa entre transações, reenvio e interrupção entre arquivo e commit.
- Web: pytest com TestClient, testes de formulário e Selenium via Python em navegador homologado. Painel: teste de sessão e autorização com duas unidades.
- Executar o guard fornecido com `python tools/check_source_lines.py` na raiz Git. Máximo de 3000 linhas físicas por arquivo próprio, incluindo comentários e vazias. Alerta a partir de 2500 (era 300/250 até 03/12/2026). Exclusão de gerados somente por caminho exato aprovado. A extensão do guard deve acompanhar as linguagens introduzidas.
- PR exige requisito e cenário de falha associados, revisão humana e evidência de teste. Gerar SBOM, verificar dependências e segredos antes de assinar. Registrar ADR quando mudar fronteira, persistência, plataforma ou autoridade sobre o estado. Meta proposta de 80% de cobertura no domínio crítico, sujeita a aprovação. Casos de erro permanecem obrigatórios.

Para estilos de todas as interfaces web, seguir o [ADR-021](adr/ADR-021.md). A CI compila os estilos e inclui os arquivos resultantes nos artefatos.

Critério de conclusão de cada mudança: revisar o README no mesmo PR e atualizar comandos, dependências, status, testes e implantação afetados. Atualizar o índice de ADRs e create.md quando houver nova decisão ou Markdown normativo. Validar referências locais e documentar pendências reais.
