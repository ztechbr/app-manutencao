# Maximo Lock | SDD 1.0-rc13

![Maximo Lock](assets/logo/maximo-lock-horizontal.png)

**Como a IA foi usada neste projeto:** ver [Como a IA apoiou a construção deste projeto](#como-a-ia-apoiou-a-construção-deste-projeto), do levantamento às atualizações. Versão em slides: [apresentação completa](slides/apresentacao.md) (`.pptx` ao lado) e [apresentação curta de 10 minutos](slides/apresentacao-10min.md) (13 slides, com o anexo do modelo entidade-relacionamento; `.pptx` ao lado).

**Implementação:** começar por [create.md](create.md). Consultar o [índice dos ADRs](docs/adr/README.md) (ADR-001 a ADR-035) e as referências. O web operacional e o dashboard usam Tailwind CSS compilado localmente com CLI standalone.

Especificação para implementação. Comece pelas [decisões de arquitetura](docs/adr/README.md), pelo [plano](specs/001-mvp/plan.md) e pelos [testes de aceitação](docs/acceptance-tests.md). O piloto móvel assume frota Android. A TI deve confirmar essa premissa em P14. O PC mantém operações em Jinja2 e ganha painel Streamlit de leitura sobre FastAPI.

## Requisitos das partes interessadas (stakeholders)

- Usuários autorizados (eletricistas, operadores e solicitantes) podem registrar bloqueios elétricos, mecânicos e cartões FORCE em celulares e tablets corporativos Android, ou pelo aplicativo web em PCs da intranet.
- Cada cartão poderá ser associado a uma única OS, e cada OS a um único cartão. Vários cartões simultâneos podem referenciar o mesmo equipamento.
- Usuários podem fotografar a ficha, selecionar uma imagem ou preencher os campos manualmente. No mobile, o reconhecimento ocorre no próprio aparelho, sem rede; modelo disponível offline antes do uso. No PC, selecionar imagem salva (sem câmera) ou preencher manualmente; OCR/HTR executado apenas no servidor corporativo, com revisão no navegador. Nenhuma IA externa.
- Os campos reconhecidos são editáveis e exigem revisão humana. A leitura é assistida pelos cadastros SQLite de TAGs, departamentos/centros de custo e pessoas. Funcionários podem ser pesquisados pelo nome ou matrícula de quatro dígitos (texto, zeros preservados). Em caso de dúvida, mostrar opções em botões de toque único, pesquisa e entrada manual; novos itens são propostas provisórias, nunca oficiais automaticamente.
- O cadastro de TAGs é hierárquico: área (ex.: `W2`), equipamento/grupo (ex.: `N3M03`) e dispositivo. Todos são alvos válidos; usar estrutura e catálogo para sugestões locais, busca por nível e filtros no dashboard, sem inferir bloqueio físico de descendentes.
- O número de bloqueio é o serial impresso no cartão. O número de lacre é opcional. Devem ser registradas datas e horas da abertura e do desbloqueio, respectivos responsáveis e evidências fotográficas inicial e final.
- Cadastros ausentes podem ser propostos localmente e validados no servidor. Antes da integração, os cadastros são mantidos pelo servidor e por importação CSV/Excel.
- O aplicativo mobile funciona offline com SQLite, fotos privadas e sincronização posterior com servidor corporativo Windows Server 2019 e banco SQLite (ADR-025).
- O dashboard web da intranet, acessível a todos os usuários autorizados, apresenta todos os bloqueios elétricos, mecânicos e cartões FORCE ativos conhecidos pelo servidor, em cor destacada, sem limite de idade, até desbloqueio e baixa documental confirmada. Após a baixa, apresenta o cartão em cor neutra no dia civil do desbloqueio e nos dois dias seguintes; depois, apenas no histórico autorizado, sem exclusão. Pendências de baixa/sincronização permanecem destacadas.
- Somente administradores podem corrigir registros após o desbloqueio, sempre com justificativa e auditoria.
- O aplicativo não substitui procedimentos físicos, autorizações de trabalho ou medidas de segurança. Em contingência, seguir procedimento formal da empresa.

No futuro, porém, NÃO NESTE MOMENTO, o projeto incluirá integração real com o IBM Maximo para consultar cadastros, criar previamente ou vincular OS existentes, enviar fotografias inicial e final, atualizar a OS ou solicitar encerramento segundo o tipo de OS, e integração de autenticação com Active Directory. A utilização em TVs está a definir.

## Estado do projeto

Versão documental 1.0-rc13 — 02/12/2026. Implementação sintética 0.1.0-mvp em 03/12/2026 (código e testes automatizados, sem homologação nem piloto): ver [registro de tarefas](docs/implementacao/registro-tarefas.md), [comandos testados](docs/implementacao/operacao.md) e [decisões e pendências](docs/decisoes.md). A primeira entrega inclui aplicativo mobile e web operacional, SQLite, servidor e dashboard, com reconhecimento manuscrito embarcado obrigatório no MVP, sujeito à aprovação da PoC (não pode ser eliminado sem mudança formal de escopo); entrada manual sempre disponível. Nenhuma OS real é criada no MVP. Modelos de cartões mecânico e FORCE, regras de autorização e política de retenção dependem de aprovação.

## Código (0.1.0-mvp)

| Pasta | Conteúdo |
|---|---|
| `backend/` | API FastAPI, web Jinja2, domínio, migrations Alembic e testes |
| `ocr_worker/` | Worker interno de OCR do PC (modelo pendente de aprovação) |
| `dashboard/` | Painel Streamlit somente leitura |
| `mobile/` | App Android Kotlin/Compose (`domain` puro + `app`) |
| `contracts/` | Vetores e regras compartilhados (TAG, matrícula, janela civil, ranking, hash canônico) e layout da ficha de OCR (`ficha-layout.json`) |
| `ScriptsBD/` | Scripts de criação dos objetos do banco: SQLite (em uso), PostgreSQL e SQL Server (versões para migração futura, ainda não executadas em servidor) |
| `slides/` | Apresentação completa e apresentação curta de 10 minutos (`.md` e `.pptx`) |
| `assets/`, `tools/` | Entradas Tailwind, bootstrap da CLI fixada, guard de linhas e gerador da ficha modelo (`render_ficha.py`) |
| `DockerFile_controle`, `DockerFile_dashboard`, `docker/` | Uma imagem por serviço para o Easypanel: controle (API/web/OCR) e dashboard (painel) ([ADR-024](docs/adr/ADR-024.md)). |
| `executar.bat`, `executar.sh` | Execução local para demonstração (API/web, worker OCR e painel): `.bat` no Windows, `.sh` no macOS e no Linux |

### Novidades do teste em campo (15/12/2026, proposta)

Ajustes feitos no app Android depois de testá-lo num celular real contra o servidor publicado. Cada um tem um ADR em estado "Proposta", que aguarda revisão e pull request.

- **Lista de cartões aguardando desbloqueio** ([ADR-029](docs/adr/ADR-029.md)).
- **Campo "Eletricista"** (`executor`) na abertura e no desbloqueio ([ADR-030](docs/adr/ADR-030.md)).
- **Desbloqueio sem foto**, com segunda confirmação; a baixa fica pendente ([ADR-031](docs/adr/ADR-031.md)).
- **Voltar e Cancelar** na conferência ([ADR-032](docs/adr/ADR-032.md)).
- **Busca de TAG rápida** com cerca de 8.700 TAGs ([ADR-033](docs/adr/ADR-033.md)).
- **Foto final depois do desbloqueio**, que confirma a baixa ([ADR-034](docs/adr/ADR-034.md)).
- **Sincronização completa dos cadastros**, que contorna uma falha de contagem do servidor ([ADR-035](docs/adr/ADR-035.md)).
- **Logo e ícone** do app em `assets/logo/`.
- **SDD alinhado ao que foi testado:** requisitos RF28–RF30 e RNF19 e testes AT116–AT122 na [especificação](specs/001-mvp/spec.md) e nos [testes de aceitação](docs/acceptance-tests.md); emenda no [ADR-008](docs/adr/ADR-008.md) e notas nos ADR-005, 009, 013 e 024; pendências P17, P23 e P24 atualizadas em [decisões](docs/decisoes.md). A PoC da ficha (ADR-020) fica para implementação futura.
- **Scripts do banco** em [ScriptsBD/](ScriptsBD/LEIA-ME.md).

Registro detalhado, com como testar cada item: [docs/testes-ricardo/ALTERACOES.md](docs/testes-ricardo/ALTERACOES.md).

### Novidades 0.7.0 (10/12/2026)

- **Usuários e senhas pela administração web** ([ADR-028](docs/adr/ADR-028.md)). Menu "Usuários" (`/web/admin/usuarios`, perfil ADMIN): criar usuário (login, nome, perfil, unidades e senha), editar nome, perfil, unidades e ativo, e redefinir senha, o que também desbloqueia a conta. Senha de 10 a 128 caracteres com letras e números, sem conter o login, gravada só em hash Argon2id. Mudar acesso ou senha encerra as sessões do usuário. O administrador não desativa nem rebaixa a si mesmo, e sempre resta um ADMIN ativo. Não há exclusão: desative o usuário.

### Novidades 0.6.0 (10/12/2026)

- **Exportar e importar cadastros pelo Excel** ([ADR-027](docs/adr/ADR-027.md)). Em `/web/admin` (perfil ADMIN), os botões "Exportar pessoas", "Exportar TAGs" e "Exportar departamentos" baixam um XLSX no mesmo layout da importação, com coluna `id` e células de texto (a matrícula `0099` não vira `99`). Ajuste no Excel e importe o mesmo arquivo: sem marcar "Aplicar" é só prévia. **Se a chave já existir, o registro é atualizado, não duplicado.** A chave é o `id`; sem ele, site + código (departamento), site + TAG (TAG) ou site + código externo/matrícula (pessoa). A coluna `status` aceita `OFICIAL` ou `INATIVO`. Apagar uma linha da planilha não apaga o registro.
- **PoC de OCR com ficha modelo** (emenda do [ADR-020](docs/adr/ADR-020.md)). Ficha sugerida `ML-ELE-L1` ([imprimível](docs/poc-ficha/ML-ELE-L1.html), [protocolo](docs/poc-ficha/README.md)) com campos fixos, preenchidos à mão em português:
  - **BLOQUEIO:** NÚMERO DO BLOQUEIO, DEPTO, NOME DA PESSOA, TAG, OPERADOR, ELETRICISTA, DATA (DD/MM/AA), HORA (HH:MM) e NR LACRE;
  - **SOLICITANDO O DESBLOQUEIO:** SOLICITANTE, ELETRICISTA, DATA e HORA.

  O layout poderá ser alterado depois, **mantendo os mesmos campos**: basta uma nova entrada em [`contracts/ficha-layout.json`](contracts/ficha-layout.json) e `python tools/render_ficha.py`. O reconhecimento em si continua dependendo do modelo aprovado (P17), e o uso da ficha em campo, da aprovação P24.

Início rápido e gates: [docs/implementacao/operacao.md](docs/implementacao/operacao.md). No Windows, dê duplo clique em `executar.bat`; no macOS ou Linux, rode `./executar.sh`; no Easypanel, siga a seção abaixo. O app Android permite configurar o servidor na tela de login ("Configurar servidor"), protegido pela senha da TI `TICONFIG$` ([ADR-026](docs/adr/ADR-026.md)).

## Publicar no Easypanel

São dois serviços, cada um com seu Dockerfile na raiz do repositório ([ADR-024](docs/adr/ADR-024.md)):

| Serviço | Dockerfile | Conteúdo | Porta | Volume |
|---|---|---|---|---|
| `controle` | `DockerFile_controle` | API, web operacional e worker OCR | 8000 | `/data` (banco SQLite e fotos, [ADR-025](docs/adr/ADR-025.md)) |
| `dashboard` | `DockerFile_dashboard` | Painel Streamlit somente leitura | 8501 | nenhum |

O papel de cada imagem já vem definido nela: não é preciso informar `MAXIMOLOCK_SERVICE`.

> Fora da rede corporativa, use somente dados fictícios até a decisão P23 da TI ([decisões](docs/decisoes.md)).

### 1. Gerar as chaves

Gere três chaves novas e guarde-as no cofre. Nunca as coloque no Git. Rode um dos comandos abaixo:

```bash
docker build -f DockerFile_controle -t maximolock-controle .
docker run --rm maximolock-controle gen-keys --print
# ou, sem Docker, na raiz do projeto (Git Bash):
PYTHONPATH=backend .venv/Scripts/python -m maximolock.cli gen-keys --print
```

Sem essas chaves, as fotos guardadas e os backups não podem ser lidos. Não as troque depois que houver dados.

### 2. Criar o serviço `controle` (App)

| Aba | Campo | Valor |
|---|---|---|
| Source (GitHub) | Owner / Repository / Branch | `ztechbr` / `app-manutencao` / `main` |
| Source | Build Path | `/` |
| Build | Tipo / File | Dockerfile / `DockerFile_controle` |
| Mounts | Volume → Mount Path | `/data` (use *Volume*, não *Bind*) |
| Domains | Port | `8000` (HTTPS pelo Easypanel) |
| Deploy | Réplicas | **1** (o SQLite aceita uma instância gravando) |

Em Environment:

```
MAXIMOLOCK_EVIDENCE_KEY=<gerada>
MAXIMOLOCK_UPLOAD_KEY=<gerada>
MAXIMOLOCK_GRANT_KEY=<gerada>
MAXIMOLOCK_SEED_PASSWORD=<senha de demonstração, mínimo 10 caracteres>
```

`MAXIMOLOCK_SEED_PASSWORD` cria os usuários fictícios `op.demo`, `consulta.demo` e `admin.demo` no primeiro início. Remova essa variável depois. O cookie de sessão já sai como `Secure`; não defina `MAXIMOLOCK_COOKIE_SECURE=false`.

### 3. Criar o serviço `dashboard` (App, opcional)

| Aba | Campo | Valor |
|---|---|---|
| Source (GitHub) | Owner / Repository / Branch | `ztechbr` / `app-manutencao` / `main` |
| Source | Build Path | `/` |
| Build | Tipo / File | Dockerfile / `DockerFile_dashboard` |
| Domains | Port | `8501` (HTTPS pelo Easypanel) |

Esse serviço não usa volume nem chaves. Em Environment:

```
MAXIMOLOCK_API_URL=http://<nome interno do serviço controle>:8000
```

O nome interno aparece no Easypanel, normalmente no formato `<projeto>_controle`.

### 4. Usar

- Web operacional: `https://<domínio do controle>/web`.
- Painel: `https://<domínio do dashboard>`.
- Celular: na tela de login, toque em "Configurar servidor", digite a senha da TI (`TICONFIG$`), informe `https://<domínio do controle>` e depois "Testar e salvar".
- Backup:

  ```bash
  docker exec <contêiner controle> /app/docker/entrypoint.sh backup --out /data/backup-AAAAMMDD
  ```

  Depois copie a pasta para fora do servidor.
- Detalhes e comandos testados: [operacao.md, seção 5](docs/implementacao/operacao.md#5-docker-e-easypanel-adr-024).

## Configurar o servidor no app Android (TI)

O endereço do servidor é configurado no próprio celular, em uma área protegida pela senha da TI ([ADR-024](docs/adr/ADR-024.md), [ADR-026](docs/adr/ADR-026.md)).

### Trocar o servidor no celular

1. Antes de trocar, confira que ninguém está logado e que não há pendências de envio. Se houver, faça login, sincronize e saia da sessão.
2. Na tela de login, toque em **Configurar servidor**.
3. Digite a senha da TI e toque em **Desbloquear**. A senha padrão é `TICONFIG$` (maiúsculas, com o `$` no final).
   - Depois de 5 senhas erradas seguidas, o app bloqueia novas tentativas por 60 segundos.
4. Na tela **Servidor**, informe só o endereço do servidor, por exemplo `https://maximolock.suaempresa.com.br` ou `https://servidor:8443`.
   - Sem caminho (`/api`, `/web`), usuário ou senha no endereço.
   - Na versão final do app só é aceito `https://`. `http://` funciona apenas no build de depuração.
5. Toque em **Testar e salvar**. O app testa `/api/v1/health` e só salva se o servidor responder.
6. Volte ao login e entre normalmente.

Para voltar ao endereço que veio no app, use **Voltar ao padrão** na tela Servidor.

O endereço padrão do app é `https://utfpr-api.jd0rwz.easypanel.host` (API publicada no Easypanel). Para gerar o app com outro padrão: `./gradlew assembleRelease -Pmaximolock.apiBaseUrl=https://seu-servidor` (no emulador com API local: `./gradlew assembleDebug -Pmaximolock.apiBaseUrl=http://10.0.2.2:8000`).

Ao trocar de servidor, o app apaga do aparelho os dados do servidor anterior (cartões, catálogo e fotos já enviadas). Por isso a troca é recusada enquanto houver sessão aberta ou pendências.

### Trocar a senha da TI

A senha padrão `TICONFIG$` está documentada neste repositório. **Antes de usar com dados reais, gere o app com uma senha própria e longa.** O app guarda apenas o SHA-256 da senha.

1. Calcule o SHA-256 da nova senha (sem quebra de linha no final):

   ```bash
   # Git Bash ou Linux
   printf '%s' 'NovaSenhaLongaDaTI' | sha256sum
   ```

   ```powershell
   # PowerShell
   $b = [Text.Encoding]::UTF8.GetBytes('NovaSenhaLongaDaTI')
   -join ([Security.Cryptography.SHA256]::HashData($b) | % { $_.ToString('x2') })
   ```

2. Gere o app informando o hash:

   ```bash
   cd mobile
   ./gradlew assembleRelease -Pmaximolock.serverConfigSha256=<hash de 64 caracteres>
   ```

   Sem `-Pmaximolock.serverConfigSha256`, o app usa a senha padrão.
3. Instale o novo app nos aparelhos. A senha vale para todos os aparelhos que receberem esse build.

No piloto, o endereço deve vir do MDM (configuração gerenciada), e a tela Servidor serve para demonstração e implantação assistida.

## Como a IA apoiou a construção deste projeto

Esta seção conta como o Maximo Lock foi feito com IA, da primeira especificação às atualizações. Cada subtítulo (`###`) foi pensado para virar um slide.

### 1. A ideia central: especificar antes de programar

- O projeto segue **SDD — Spec-Driven Development** (desenvolvimento dirigido por especificação), conforme o material SDD do professor ([referências](docs/referencias.md)).
- A especificação é a fonte da verdade. O código é uma consequência dela e é verificado contra ela.
- A IA trabalha nos dois lados: ajuda a **escrever e revisar a especificação** e depois **implementa o código** a partir dela.
- Quem decide continua sendo a pessoa. A [constituição](.specify/memory/constitution.md) diz: *"A constituição prevalece sobre plano, tarefas e sugestões de agentes."*

### 2. O kit de desenvolvimento usado

| Peça | Papel | Onde está |
|---|---|---|
| GitHub Spec Kit | Fluxo e estrutura do SDD: constituição → especificação → esclarecimentos → plano → checklist → tarefas → análise → implementação → convergência | [speckit-prompts.md](docs/speckit-prompts.md), `.specify/`, `specs/001-mvp/` |
| Assistente de IA (chat) | Redação e revisão iterativa dos documentos do SDD, de rc1 a rc13 | [CHANGELOG.md](CHANGELOG.md) |
| Google Stitch (design com IA, usado por MCP) | Sistema visual e 28 protótipos de telas (19 mobile, 8 web, 1 dashboard) | [docs/stitch/](docs/stitch/), [layout.md](docs/layout.md) |
| Claude Code (agente de programação) | Leitura do SDD, implementação, testes, ADRs novos e atualizações | [create.md](create.md), histórico do Git |
| Git + GitHub | Versionamento, revisão por diff, rastreio do que a IA fez | todos os commits têm `Co-Authored-By: Claude` |

### 3. Fase 1 — Levantamento: transformar o problema em requisitos

- Ponto de partida: o problema da fábrica (registro de bloqueios elétricos, mecânicos e cartões FORCE) e fotos da ficha física.
- A IA organizou as necessidades em perguntas objetivas. O solicitante respondeu **23 perguntas** ([esclarecimentos](docs/esclarecimentos.md)).
- Regra dada à IA: **não inventar**. O que não foi respondido vira pendência (P01…P24), não suposição.
- Privacidade desde o início: as fotos reais e os nomes **não** foram entregues a agentes; o desenvolvimento usa dados sintéticos; o teste em campo usou nomes abreviados (primeiro nome e iniciais).

### 4. Fase 2 — Especificação: constituição, requisitos e testes

- **Constituição** com 11 princípios: segurança industrial acima da automação, perímetro corporativo, revisão humana obrigatória, offline-first, rastreabilidade, código limpo, evolução segura etc.
- **Especificação** ([spec.md](specs/001-mvp/spec.md)) com requisitos numerados (RF, RNF, RN), **plano** ([plan.md](specs/001-mvp/plan.md)) e **tarefas** ([tasks.md](specs/001-mvp/tasks.md)).
- **Testes de aceitação** escritos antes do código (AT01–AT105; a implementação acrescentou AT106–AT115, [acceptance-tests.md](docs/acceptance-tests.md)).
- **Matriz de rastreabilidade** ([rastreabilidade.md](docs/rastreabilidade.md)): cada requisito liga a uma tarefa e a um teste.
- **ADRs** (registros de decisão de arquitetura) explicam *por que* cada decisão foi tomada, numa série única e cronológica: ADR-001 (constituição) a ADR-014 vêm da fase de especificação, e ADR-015 a ADR-035 da arquitetura e da implementação (os ADR-029 a ADR-035 são propostas do teste em campo) ([índice](docs/adr/README.md)).

### 5. Fase 3 — Iterar a especificação com a IA (rc1 → rc13)

Cada mudança pedida virou uma nova versão revisada do SDD, sem escrever código:

| Versão | O que mudou |
|---|---|
| rc2 | Regras do dashboard: ativos em destaque até a baixa; desbloqueados por 3 dias civis |
| rc3 | Reconhecimento da ficha obrigatório **no próprio aparelho**, sem servidor |
| rc4–rc5 | Catálogo local de TAGs e matrículas; hierarquia de TAGs |
| rc6 | Aplicativo web operacional no PC, além do dashboard |
| rc7–rc8 | Segurança (defesa em profundidade, LGPD), código limpo e atualização segura |
| rc9 | Terminologia da fábrica: **DESBLOQUEIO** |
| rc10 | Revisão de arquitetura: troca de React Native por **Android nativo** (Kotlin), 6 ADRs |
| rc11–rc13 | Sem Node.js, 28 protótipos Stitch, Tailwind local e roteiro `create.md` |

Lição: **mudar de ideia no documento é barato**. A troca de framework na rc10 custou uma revisão de texto, não uma reescrita de código.

### 6. Fase 4 — Design das telas com IA

- O Google Stitch gerou o **sistema visual** ([design system](docs/stitch/maximo_lock_design_system.md)) e **28 protótipos HTML** (M01–M19 mobile, W01–W08 web e dashboard).
- Os protótipos são **referência**, não código final: a especificação manda empacotar fontes e ícones localmente, sem CDN ([layout.md](docs/layout.md)).
- O agente usou os protótipos para implementar as telas com os mesmos tokens visuais (cores, hierarquia, estados).

### 7. Fase 5 — Implementação com agente: o roteiro `create.md`

- O [create.md](create.md) é o "prompt de projeto": lista **65 documentos em ordem de leitura** (45 na construção do MVP; a lista cresceu com a série completa de ADRs) e **6 passos de construção**.
- Comando único dado ao Claude Code: *"Leia create.md e execute a implementação descrita nele. Trabalhe nesta pasta e valide cada entrega."*
- Regras importantes do roteiro:
  - em conflito, **registrar a divergência**, seguir com o trabalho independente e pedir decisão só do ponto bloqueado;
  - separar **evidência real** de **evidência simulada**;
  - **não marcar como concluído** o que não foi executado.
- Resultado (0.1.0-mvp, 03/12/2026): API FastAPI, web Jinja2, painel Streamlit, worker OCR, app Android Kotlin/Compose, contratos compartilhados Python/Kotlin.

### 8. Como a IA provou o que fez: testes e evidências

- **Testes automatizados**: 90 testes Python, testes de contrato Kotlin com os **mesmos vetores** do Python ([contracts/fixtures](contracts/fixtures/)).
- **Gates de qualidade**: lint (`ruff`), tipos (`mypy` strict), limite de linhas por arquivo, imagem Docker.
- **Fluxo ponta a ponta no emulador Android**: abertura, foto, modo avião, sincronização, desbloqueio ([evidência](docs/implementacao/evidencia-emulador-2026-12-03.md)).
- **Registro por tarefa** com estado honesto: implementado, parcial ou bloqueado ([registro-tarefas.md](docs/implementacao/registro-tarefas.md)).
- O que **não** pôde ser validado ficou escrito: modelo de OCR não aprovado, aparelho físico, MDM, ambiente da fábrica.

### 9. Fase 6 — Atualizações: cada mudança é uma decisão registrada

Depois do MVP, o projeto evoluiu por pedidos curtos ao agente. Cada pedido gerou código, testes **e** documentação no mesmo commit:

| Pedido ao agente | Resultado |
|---|---|
| "Limite de 300 linhas por arquivo está apertado" | Limite 3000/alerta 2500 em constituição, RNF15, testes e guard (ADR-014) |
| "Publicar no Easypanel com Dockerfile" | [ADR-024](docs/adr/ADR-024.md): imagem única, `executar.bat`, servidor configurável no app |
| "Trocar SQL Server Express por SQLite" | [ADR-025](docs/adr/ADR-025.md): SQLite com WAL; o agente achou e corrigiu perda de atualizações concorrentes |
| "Proteger a configuração do servidor com senha da TI" | [ADR-026](docs/adr/ADR-026.md): o agente confirmou o que já existia e acrescentou só o que faltava |
| "Exportar as tabelas e reimportar pelo Excel sem duplicar" | [ADR-027](docs/adr/ADR-027.md): exportação XLSX e importação com atualização pela chave |
| "No menu de administração, criar e editar usuários e senhas" | [ADR-028](docs/adr/ADR-028.md): tela Usuários e senhas, sem exclusão, com encerramento de sessões |
| "Mostrar os cartões pendentes de desbloqueio, incluir o Eletricista e permitir finalizar sem foto" | [ADR-029](docs/adr/ADR-029.md), [ADR-030](docs/adr/ADR-030.md) e [ADR-031](docs/adr/ADR-031.md): lista, campo e confirmação extra; a baixa continua exigindo foto final |
| "Depois de finalizar sem foto, não consigo fotografar o cartão" | [ADR-034](docs/adr/ADR-034.md): botão "Tirar foto final" no detalhe; a baixa é confirmada ao chegar ao servidor |
| "A busca está lenta e as pessoas não aparecem" | [ADR-033](docs/adr/ADR-033.md) e [ADR-035](docs/adr/ADR-035.md): busca mais rápida; o agente achou a falha de contagem do servidor e a contornou no app |
| "Criar uma PoC de OCR com uma ficha modelo de campos fixos" | Emenda do [ADR-020](docs/adr/ADR-020.md): ficha `ML-ELE-L1`, contrato de campos e layout versionado |

- Decisões menores (DI-01…DI-09) e pendências (P01…P24) ficam no [registro de decisões](docs/decisoes.md).
- Nenhum ADR é apagado: o novo diz qual decisão substitui ou complementa ([índice](docs/adr/README.md)).

### 10. Guardrails: os limites dados à IA

- **Dados**: sintéticos no desenvolvimento; no teste em campo, nomes abreviados e TAGs no padrão usado pelas cimenteiras. Fotos reais e nomes completos nunca vão para agentes externos.
- **Autoridade**: constituição > requisitos > ADRs > sugestões do agente. O agente não "flexibiliza princípio para passar em teste".
- **Revisão humana**: cada passo do Spec Kit termina com revisão do diff; o agente pede confirmação antes de ações irreversíveis (push, reiniciar serviços).
- **Honestidade**: o agente registra o que não conseguiu validar e não declara homologação industrial.
- **Produto**: o próprio app não usa IA em nuvem; o reconhecimento da ficha roda no aparelho ou no servidor interno.

### 11. O ciclo, resumido

```
Problema → Perguntas (IA) → Respostas (pessoa) → Constituição + Spec + Testes (IA + revisão)
   → Iterações rc1…rc13 → Protótipos (Stitch) → create.md → Implementação (Claude Code)
   → Testes e evidências → Pedido de mudança → ADR + código + testes + docs → …
```

### 12. Lições para usar IA em desenvolvimento de sistemas

1. **Especifique primeiro.** Requisitos numerados e testes de aceitação dão à IA um alvo verificável.
2. **Escreva as regras do jogo** (constituição): o que a IA pode e não pode decidir sozinha.
3. **Peça perguntas, não suposições.** Pendência registrada vale mais que resposta inventada.
4. **Itere no documento**, onde mudar é barato; programe depois.
5. **Dê um roteiro de leitura** (`create.md`) em vez de um prompt solto.
6. **Exija evidência**: testes, comandos executados, real × simulado.
7. **Registre decisões** (ADR) a cada mudança, no mesmo commit do código.
8. **Proteja os dados**: nada real ou confidencial no contexto do agente.
9. **Mantenha a pessoa no comando**: revisão de diff e aprovação das decisões.

## Comece aqui

1. Leia a [constituição](.specify/memory/constitution.md), os [esclarecimentos do solicitante](docs/esclarecimentos.md), as [decisões de arquitetura](docs/adr/README.md) e o [registro de decisões e pendências](docs/decisoes.md).
2. Revise [especificação](specs/001-mvp/spec.md), [plano](specs/001-mvp/plan.md) e [tarefas](specs/001-mvp/tasks.md).
3. Use [prompts e instruções](docs/speckit-prompts.md) para iniciar o Spec Kit em repositório privado autorizado. São documentos de entrada, não saída executada do CLI.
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

## Usuários e senhas de demonstração

Não existe senha fixa no código. No primeiro início, o serviço `controle` cria usuários fictícios, todos com **a mesma senha: o valor de `MAXIMOLOCK_SEED_PASSWORD`** (10 caracteres ou mais) definido no Environment do `controle`. O mesmo usuário vale para a web, o dashboard e o app Android, porque o dashboard e o app autenticam pela API do `controle`.

| Usuário | Perfil | Unidade | Uso indicado |
|---|---|---|---|
| `admin.demo` | Administrador | A e B | Tudo, inclusive administração e correções |
| `op.demo` | Operador | A | Registrar abertura e desbloqueio (web e celular) |
| `op2.demo` | Operador | A | Segundo operador, para testes com dois usuários |
| `op.b` | Operador | B | Operador de outra unidade |
| `consulta.demo` | Consulta | A | Somente consulta; indicado para o dashboard |
| `consulta.b` | Consulta | B | Consulta da outra unidade |

Onde entrar:

- **Web operacional:** `https://<domínio do controle>/web/login`, com `op.demo` ou `admin.demo`.
- **Dashboard:** `https://<domínio do dashboard>`, com `consulta.demo` ou `admin.demo`.
- **App Android:** `op.demo`. No campo "Identificador do dispositivo (TI)", informe `d0000000-0000-4000-8000-00000000d001` (dispositivo de demonstração vinculado ao `op.demo`). Para outros usuários, veja [Cadastrar dispositivos](#cadastrar-provisionar-dispositivos-para-o-app-android).

Onde a variável vai:

| Serviço | `MAXIMOLOCK_SEED_PASSWORD` |
|---|---|
| `controle` | **Sim**, no primeiro deploy, para criar os usuários. Remova depois. |
| `dashboard` | **Não.** O painel não tem banco nem usuários próprios; ele repassa o login à API do `controle`. |

Se o login não funcionar:

- **Sem usuários:** a variável não estava definida no `controle` durante o deploy. Defina e faça novo deploy; a criação é idempotente.
- **Senha que não muda:** trocar `MAXIMOLOCK_SEED_PASSWORD` depois que os usuários existem **não altera a senha**, porque eles já estão no banco. Use a senha original ou apague o volume `/data` para recomeçar (isso apaga todos os dados).
- **Bloqueio por tentativas:** após 5 senhas erradas seguidas, o usuário fica bloqueado por 15 minutos.

Estes usuários são só para demonstração com dados fictícios. Em uso real, os usuários vêm do cadastro da empresa (e, no futuro, do Active Directory), sem senha compartilhada.

## Cadastrar (provisionar) dispositivos para o app Android

O login no celular exige um **dispositivo cadastrado no nome do usuário**. Se aparecer *"Dispositivo não provisionado para este usuário. Procure a TI."*, a senha está certa, mas o identificador digitado no campo **"Identificador do dispositivo (TI)"**:
- não existe;
- pertence a **outro usuário**;
- ou foi revogado.

O dispositivo de demonstração `d0000000-0000-4000-8000-00000000d001` só vale para `op.demo`. Para `admin.demo`, `op2.demo` ou qualquer outro usuário, cadastre um dispositivo próprio.

### Passo a passo (administrador)

1. No navegador, entre na web operacional com `admin.demo`: `https://<domínio do controle>/web/login`.
2. Abra `https://<domínio do controle>/web/admin` e vá até a seção **Dispositivos**.
3. Em **Usuário**, escolha quem vai usar o celular, por exemplo `op2.demo`, e clique em **Provisionar dispositivo**.
4. A página mostra **"Dispositivo provisionado: `<ID>`"**, um código de 36 caracteres. O mesmo ID aparece na lista da seção, com o usuário e a situação "ativo".
5. Passe esse ID para o celular. Copiar e colar é mais seguro que digitar; o ID precisa ser exato.

### No celular

1. Na tela de login, preencha **Usuário** e **Senha** do usuário para quem o dispositivo foi cadastrado.
2. Em **Identificador do dispositivo (TI)**, cole o ID gerado.
3. Toque em **Entrar**. O app guarda o ID para os próximos logins.

### Regras

- **Um ID por usuário.** Se duas pessoas usam o mesmo celular, cada uma precisa do próprio ID, cadastrado no nome dela.
- **Perfis:**
  - operadores (`op.demo`, `op2.demo`, `op.b`) registram abertura e desbloqueio;
  - administradores também podem entrar pelo celular;
  - usuários de consulta entram, mas não registram.
- **Revogar:** na mesma seção, informe o motivo e clique em **Revogar**, por exemplo quando o celular for perdido. O aparelho deixa de entrar e de sincronizar, e o registro fica na auditoria.
- **Servidor:** o dispositivo é cadastrado no servidor em que o app está configurado (padrão `https://utfpr-api.jd0rwz.easypanel.host`). Um ID cadastrado em outro servidor não vale.
- **Volume apagado:** se o volume `/data` do `controle` for apagado, todos os dispositivos precisam ser cadastrados de novo.
- **No piloto real,** o ID virá do MDM da empresa e não será digitado pelo usuário (P14, DI-09).
