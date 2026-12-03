# Maximo Lock | SDD 1.0-rc13

**Implementação:** começar por [create.md](create.md). Consultar o [registro de ADRs e referências](docs/adr/README.md). O web operacional e o dashboard usam Tailwind CSS compilado localmente com CLI standalone.

Especificação para implementação. Comece pelas [decisões de arquitetura](docs/adr/README.md), pelo [plano](specs/001-mvp/plan.md) e pelos [testes de aceitação](docs/acceptance-tests.md). O piloto móvel assume frota Android. A TI deve confirmar essa premissa em P14. O PC mantém operações em Jinja2 e ganha painel Streamlit de leitura sobre FastAPI.

## Requisitos das partes interessadas (stakeholders)

- Usuários autorizados (eletricistas, operadores e solicitantes) podem registrar bloqueios elétricos, mecânicos e cartões FORCE em celulares e tablets corporativos Android, ou pelo aplicativo web em PCs da intranet.
- Cada cartão poderá ser associado a uma única OS, e cada OS a um único cartão. Vários cartões simultâneos podem referenciar o mesmo equipamento.
- Usuários podem fotografar a ficha, selecionar uma imagem ou preencher os campos manualmente. No mobile, o reconhecimento ocorre no próprio aparelho, sem rede; modelo disponível offline antes do uso. No PC, selecionar imagem salva (sem câmera) ou preencher manualmente; OCR/HTR executado apenas no servidor corporativo, com revisão no navegador. Nenhuma IA externa.
- Os campos reconhecidos são editáveis e exigem revisão humana. A leitura é assistida pelos cadastros SQLite de TAGs, departamentos/centros de custo e pessoas. Funcionários podem ser pesquisados pelo nome ou matrícula de quatro dígitos (texto, zeros preservados). Em caso de dúvida, mostrar opções em botões de toque único, pesquisa e entrada manual; novos itens são propostas provisórias, nunca oficiais automaticamente.
- O cadastro de TAGs é hierárquico: área (ex.: `W2`), equipamento/grupo (ex.: `N3M03`) e dispositivo. Todos são alvos válidos; usar estrutura e catálogo para sugestões locais, busca por nível e filtros no dashboard, sem inferir bloqueio físico de descendentes.
- O número de bloqueio é o serial impresso no cartão. O número de lacre é opcional. Devem ser registradas datas e horas da abertura e do desbloqueio, respectivos responsáveis e evidências fotográficas inicial e final.
- Cadastros ausentes podem ser propostos localmente e validados no servidor. Antes da integração, os cadastros são mantidos pelo servidor e por importação CSV/Excel.
- O aplicativo mobile funciona offline com SQLite, fotos privadas e sincronização posterior com servidor corporativo Windows Server 2019 e banco SQLite (ADR-009).
- O dashboard web da intranet, acessível a todos os usuários autorizados, apresenta todos os bloqueios elétricos, mecânicos e cartões FORCE ativos conhecidos pelo servidor, em cor destacada, sem limite de idade, até desbloqueio e baixa documental confirmada. Após a baixa, apresenta o cartão em cor neutra no dia civil do desbloqueio e nos dois dias seguintes; depois, apenas no histórico autorizado, sem exclusão. Pendências de baixa/sincronização permanecem destacadas.
- Somente administradores podem corrigir registros após o desbloqueio, sempre com justificativa e auditoria.
- O aplicativo não substitui procedimentos físicos, autorizações de trabalho ou medidas de segurança. Em contingência, seguir procedimento formal da empresa.

No futuro, porém, NÃO NESTE MOMENTO, o projeto incluirá integração real com o IBM Maximo para consultar cadastros, criar previamente ou vincular OS existentes, enviar fotografias inicial e final, atualizar a OS ou solicitar encerramento segundo o tipo de OS, e integração de autenticação com Active Directory. A utilização em TVs está a definir.

## Estado do projeto

Versão documental 1.0-rc13 — 02/12/2026. Implementação sintética 0.1.0-mvp em 03/12/2026 (código e testes automatizados, sem homologação nem piloto): ver [registro de tarefas](docs/implementacao/registro-tarefas.md), [comandos testados](docs/implementacao/operacao.md) e [divergências e pendências](docs/implementacao/decisoes.md). A primeira entrega inclui aplicativo mobile e web operacional, SQLite, servidor e dashboard, com reconhecimento manuscrito embarcado obrigatório no MVP, sujeito à aprovação da PoC (não pode ser eliminado sem mudança formal de escopo); entrada manual sempre disponível. Nenhuma OS real é criada no MVP. Modelos de cartões mecânico e FORCE, regras de autorização e política de retenção dependem de aprovação.

## Código (0.1.0-mvp)

| Pasta | Conteúdo |
|---|---|
| `backend/` | API FastAPI, web Jinja2, domínio, migrations Alembic e testes |
| `ocr_worker/` | Worker interno de OCR do PC (modelo pendente de aprovação) |
| `dashboard/` | Painel Streamlit somente leitura |
| `mobile/` | App Android Kotlin/Compose (`domain` puro + `app`) |
| `contracts/` | Vetores e regras compartilhados (TAG, matrícula, janela civil, ranking, hash canônico) |
| `assets/`, `tools/` | Entradas Tailwind, bootstrap da CLI fixada e guard de linhas |
| `Dockerfile`, `docker/` | Imagem única dos serviços Python para Docker/Easypanel ([ADR-008](docs/adr/ADR-008.md)) |
| `executar.bat` | Execução local no Windows (API/web, worker OCR e painel) para demonstração |

Início rápido e gates: [docs/implementacao/operacao.md](docs/implementacao/operacao.md). No Windows, dê duplo clique em `executar.bat`; no Easypanel, siga a seção abaixo. O app Android permite configurar o servidor na tela de login ("Configurar servidor").

## Publicar no Easypanel

Uma imagem única ([ADR-008](docs/adr/ADR-008.md)) atende os serviços. O `Dockerfile` fica na raiz do repositório. O banco é SQLite no volume `/data` ([ADR-009](docs/adr/ADR-009.md)).

> Fora da rede corporativa, use somente dados fictícios até a decisão P-10 da TI ([decisões](docs/implementacao/decisoes.md)).

### 1. Gerar as chaves

Gere três chaves novas e guarde-as no cofre. Nunca as coloque no Git. Rode um dos comandos abaixo:

```bash
docker run --rm <imagem> gen-keys --print
# ou, sem Docker, na raiz do projeto (Git Bash):
PYTHONPATH=backend .venv/Scripts/python -m maximolock.cli gen-keys --print
```

Sem essas chaves, as fotos guardadas e os backups não podem ser lidos. Não as troque depois que houver dados.

### 2. Criar o serviço `api` (App)

| Aba | Campo | Valor |
|---|---|---|
| Source (GitHub) | Owner / Repository / Branch | `ztechbr` / `app-manutencao` / `main` |
| Source | Build Path | `/` |
| Build | Tipo / File | Dockerfile / `Dockerfile` |
| Mounts | Volume → Mount Path | `/data` (use *Volume*, não *Bind*) |
| Domains | Port | `8000` (HTTPS pelo Easypanel) |
| Deploy | Réplicas | **1** (o SQLite aceita uma instância gravando) |

Em Environment:

```
MAXIMOLOCK_EVIDENCE_KEY=<gerada>
MAXIMOLOCK_UPLOAD_KEY=<gerada>
MAXIMOLOCK_GRANT_KEY=<gerada>
MAXIMOLOCK_SERVICE=api
MAXIMOLOCK_SEED_PASSWORD=<senha de demonstração, mínimo 10 caracteres>
```

`MAXIMOLOCK_SEED_PASSWORD` cria os usuários fictícios `op.demo`, `consulta.demo` e `admin.demo` no primeiro início. Remova essa variável depois. O cookie de sessão já sai como `Secure`; não defina `MAXIMOLOCK_COOKIE_SECURE=false`.

### 3. Criar o serviço `painel` (opcional)

Use o mesmo repositório, o mesmo Build Path `/` e o mesmo `Dockerfile`. Esse serviço não usa volume nem chaves. Aponte o domínio para a porta `8501` e defina em Environment:

```
MAXIMOLOCK_SERVICE=dashboard
MAXIMOLOCK_API_URL=http://<nome interno do serviço api>:8000
```

O nome interno aparece no Easypanel, normalmente no formato `<projeto>_api`.

### 4. Usar

- Web operacional: `https://<domínio do api>/web`.
- Painel: `https://<domínio do painel>`.
- Celular: na tela de login, toque em "Configurar servidor", informe `https://<domínio do api>` e depois "Testar e salvar".
- Backup:

  ```bash
  docker exec <contêiner api> /app/docker/entrypoint.sh backup --out /data/backup-AAAAMMDD
  ```

  Depois copie a pasta para fora do servidor.
- Detalhes e comandos testados: [operacao.md, seção 5](docs/implementacao/operacao.md#5-docker-e-easypanel-adr-008).

## Comece aqui

1. Leia [decisões e pendências](docs/esclarecimentos.md) e [constituição](.specify/memory/constitution.md).
2. Revise [especificação](specs/001-mvp/spec.md), [plano](specs/001-mvp/plan.md) e [tarefas](specs/001-mvp/tasks.md).
3. Use [prompts e instruções](speckit-prompts.md) para iniciar o Spec Kit em repositório privado autorizado. São documentos de entrada, não saída executada do CLI.
4. Consulte [referências](docs/referencias.md) e [matriz de rastreabilidade](docs/rastreabilidade.md).

Não copie fotografias reais, nomes, TAGs, endereços internos ou credenciais para repositórios ou agentes externos. Este pacote usa dados sintéticos e não inclui as fotos originais.

## Revisão 1.0-rc2 — dashboard
Alteração solicitada: destaque contínuo de bloqueios e FORCE ativos até desbloqueio e baixa; cor neutra nos três dias civis do desbloqueio e histórico depois. A confirmação central, uso da data efetiva em baixa tardia, paleta sugerida e status textual são detalhamentos técnicos; não alteram o escopo de integração futura com o Maximo. Ver `specs/001-mvp/spec.md` (RF11/RN06), `docs/architecture.md` e `docs/acceptance-tests.md`.

## Prioridade de adoção — rc3
- Interface em português simples, ações grandes, fluxo Foto → Conferir → Salvar, preenchimento manual disponível imediatamente e sugestões de cadastros locais. A IA não bloqueia o uso nem confirma campos críticos.
- O processamento mobile não requer conexão; sincronização assíncrona não atrasa o registro. Metas propostas e critérios de homologação: [UX e IA embarcada](docs/mobile-ux-ai.md).

## Hierarquia de TAGs — rc5
Consulte [estrutura, busca e escopo documental](docs/tag-hierarchy.md).

## Aplicativo web operacional — rc6
Além do dashboard de consulta, o PC oferece abertura, desbloqueio, pesquisa de cartões, revisão de sugestões, edição permitida, matrícula, TAG hierárquica, propostas de cadastro e evidências inicial/final. O navegador processa a interface, validação de formato e seleção/ranking de candidatos do catálogo autorizado; o servidor executa OCR/HTR da imagem enviada pelo web e valida/persiste os registros. Web depende da intranet; não exige câmera nem promete funcionamento offline. Mobile mantém reconhecimento e busca locais, sem fallback remoto. Mesmas regras de domínio, permissões e auditoria. Ver [aplicativo web](docs/web-app.md).

## Revisão rc7 — tecnologia e segurança
Kotlin/Jetpack Compose é a escolha oficial mobile, FastAPI com Jinja2 web; versões e OCR especializados sujeitos à PoC. SQLite protegido com SQLCipher; fotos criptografadas. Maximo está na nuvem; MVP exclusivamente intranet, sem integração externa. Futuramente apenas conector segregado de saída aprovado poderá transmitir dados mínimos e anexos à instância contratada. Sem publicação externa, tráfego OT ou IA em nuvem. Aplicar princípio IX e gates de segurança. Ver [stack](docs/technology-stack.md), [limites da IA](docs/ai-embedded-limits.md), [baseline](docs/cybersecurity-baseline.md).

## Revisão rc8 — código limpo e evolução segura
- Até 3000 linhas físicas por arquivo próprio. A partir de 2500, emitir alerta. Verificação transversal na CI.
- Domínio isolado, contratos HTTP e exemplos de conformidade compartilhados. Cada plataforma valida a entrada e o servidor revalida as regras.
- Atualizações por PR e versões suportadas fixadas; matriz de compatibilidade, testes offline, migrações seguras, preservação de registros/fotos/outbox, build assinado, piloto interno e recuperação homologada.
- [Padrões de engenharia](docs/engineering-standards.md) · [Ciclo de atualização](docs/update-lifecycle.md) · [Guard de linhas (exemplo)](tools/check_source_lines.py).


### Revisão rc9 — terminologia corporativa
Padronização de **DESBLOQUEIO** nos três tipos de cartão. Mantidos os requisitos, IDs, janela civil do dashboard, confirmação central de baixa, evidências e limites de segurança.

## Layout rc12

Consultar o [inventário visual e regras de implementação](docs/layout.md).
