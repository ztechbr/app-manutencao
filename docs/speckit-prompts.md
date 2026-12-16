# Prompts para GitHub Spec Kit — Maximo Lock

## Preparação
Use um repositório privado autorizado e dados sintéticos. Não disponibilize fotos reais ou dados industriais a agentes externos, inclusive por contexto automático. A versão do Spec Kit deve ser validada e fixada pela equipe. No Mac ou estação de desenvolvimento autorizada, com uv instalado, o quickstart oficial apresenta:

```bash
uv tool install specify-cli
specify init MaximoLock --integration copilot
cd MaximoLock
specify --help
```

Copilot é exemplo, não escolha obrigatória; `specify init` permite seleção interativa. Confirme opções na versão instalada. Copie os Markdown deste pacote para o projeto inicializado, preservando scaffolding e revendo colisões (principalmente constitution.md); faça commit local/privado. Não sobrescreva sem diff. O pacote não é instalação completa do Spec Kit e não contém scripts, skills ou configuração de agente. A feature `001-mvp` é baseline manual: se o CLI gerar outro diretório, leve o conteúdo aprovado para o diretório ativo e mantenha apenas uma fonte oficial. Verifique `.specify/feature.json` quando utilizado pela versão instalada; não dependa apenas do branch. Não crie arquivos duplicados de spec/plan/tasks.

Os prompts seguintes são para o chat do agente de programação, não para o shell. Execute um por vez e revise o diff. A sintaxe `/speckit-...` corresponde ao exemplo Copilot e ao material do professor; outros agentes podem usar `/speckit....` ou `$speckit-...`. Confirme os comandos registrados.

## 1. Constituição
```text
/speckit-constitution Preserve os onze princípios, os ADRs (docs/adr, série única ADR-001–ADR-035), a governança e os limites industriais. Marque as decisões ADR-001–ADR-035 e as pendências P01–P24 (docs/decisoes.md) segundo seu status real.
```

## 2. Especificação
```text
/speckit-specify Mantenha IDs de requisitos, histórias e aceitação, incluindo RF20–27 e RNF09–18. Especifique Android offline, PC operacional e dashboard de leitura.
```

## 3. Esclarecimentos
```text
/speckit-clarify Leia docs/esclarecimentos.md. Não repita as 23 respostas. Priorize pendências P01–P24 de docs/decisoes.md que afetam segurança, permissões, serial, fotos, identidade offline, fuso, critérios de PoC e sincronização. Para cada decisão, proponha opções com impacto, aguarde aprovação e registre no spec. Não invente modelos físicos ou regras operacionais; delimite protótipo sintético e piloto real.
```

## 4. Plano
```text
/speckit-plan Leia os ADRs, plano, contratos, dados e sincronização. Planeje a PoC Android, worker exclusivo do PC, API, painel e ensaio de upgrade.
```

## 5. Checklist
```text
/speckit-checklist Gere checklists de qualidade dos requisitos para segurança, privacidade, evidências, offline/sync, unicidade, destaque de ativos até baixa, janela civil de desbloqueados em neutro, histórico preservado e acessibilidade, permissões, contingência e rastreabilidade. Considere checklists já fornecidos; diferencie checklist de requisitos de teste de implementação. Não marque aprovado sem revisão do responsável.
```

## 6. Tarefas
```text
/speckit-tasks Use o backlog em specs/001-mvp/tasks.md. Gere tarefas incrementais com IDs, dependências, caminhos (após ADR de módulos e versões), teste e requisito associado. Separe fases 0–6, PoC e gates; use tarefas futuras apenas como backlog não executável nesta feature. Não declare tarefas concluídas. Preserve matriz de rastreabilidade.
```

## 7. Análise
```text
/speckit-analyze Analise constituição, spec, plan e tasks da feature ativa. Verifique requisitos sem tarefa/teste, conflitos de estados, 1:1 cartão/OS, cadastro provisório, fotos, destaque permanente dos ativos até baixa confirmada, janela de três dias civis somente para desbloqueios confirmados em neutro, histórico e testes AT11/22/31–35, ausência de comando físico, privacidade, integração futura, princípio VIII, RF05 P1, RF20/RN09, RF21/RN10, RNF05/06 e AT36–64, RF22/RF23/RN11. Classifique criticidade. Não edite artefatos automaticamente neste passo. Corrija no documento de origem com aprovação e repita análise antes de implementação.
```

## 8. Implementação por fase
```text
/speckit-implement Execute somente a fase de PoC aprovada (T038 previamente aprovado e tarefas correspondentes a T003–T005 e T028/T032) com dados sintéticos, sem integração Maximo ou rede externa não autorizada. Respeite os checklists e gates. Registre resultados, testes AT36–40 aplicáveis, latência fria/quente, sucesso sem ajuda, uso offline e ADR proposto. Pare antes da fase seguinte para revisão humana; não marque atividades não executadas.
```

Após aprovação da PoC, repetir o comando com a fase/tarefas específicas autorizadas, preservando os critérios. Não executar backlog futuro. Nunca implantar automaticamente em ambiente industrial.

## 9. Convergência
```text
/speckit-converge Verifique o código implementado contra constituição, spec, plan e tasks da feature ativa. Registre lacunas e tarefas corretivas; não alegue homologação industrial. Reexecute implementação somente das tarefas aprovadas e convergência até ausência de gaps, com revisão humana e evidências de testes.
```

## Próximas features (não agora)
Integração Maximo real (cadastros, OS prévia/vínculo, anexos, workflow), AD e TV se aprovada. Criar novas especificações com o mesmo fluxo completo, sem alterar princípios silenciosamente. Nenhum comando foi executado na preparação deste pacote.

## Gate de adoção rc3
Em todos os comandos, preservar docs/mobile-ux-ai.md como fonte de metas propostas. Proibir inferência remota no mobile, download em uso e espera por sincronismo no mobile; permitir apenas OCR web no servidor corporativo. Não substituir o HTR por digitação exclusiva para declarar MVP concluído.

## Complemento obrigatório rc4 — incluir nos prompts acima
- Constitution/specify: formalizar RF20/RN09, catálogo local de TAGs, nomes, matrículas de quatro dígitos e departamento; sugestões em botões, busca e digitação/proposta, confirmação humana e preservação de zeros. Não exigir mudança do cartão físico.
- Clarify/plan: verificar escopo da matrícula e mapeamento Maximo/RH, índices e normalização, contexto sem exclusão indevida, homônimos, divergências, cache antigo. ADR-009 (até três candidatos iniciais e pesos) a validar; não inventar limiar de confiança.
- Checklist/tasks/analyze: incluir T026, AT41–48 e matriz; validar caminho crítico local, privacidade, integridade e metas ADR-008; comparar OCR bruto × ranking top-1/top-3 × valor confirmado.
- Implement/converge: executar T005 na PoC antes de homologar bibliotecas/modelo/versões; integrar T026 apenas na fase aprovada, sem rede e sem cadastro automático no Maximo; exigir evidências de testes e revisão humana. Não declarar melhora de precisão sem medição.

## Complemento obrigatório rc5 — incluir nos prompts acima
- Constitution/specify: ler docs/tag-hierarchy.md; RF21/RN10, área L+D, equipamento L+D+L+DD e dispositivo com sufixo iniciado por letra. Aceitar área/grupo sem sufixo; hierarquia informativa, sem cascata ou inferência física. Preservar 1:1 e janela do dashboard.
- Clarify/plan: P12, catálogo oficial, exceções, escopo site e mapeamento Maximo; parser, ranking offline e UX sem etapas obrigatórias extras; migração dos IDs e snapshots.
- Checklist/tasks/analyze: T027, AT49–56 e matriz; detectar confusão de nível, baixa em pai/filho, filtros e riscos; manter ADR-008.
- Implement/converge: PoC antes da homologação de bibliotecas/modelo/versões; evidências de testes por nível, sem alterar dados oficiais automaticamente nem afirmar homologação.

## Complemento obrigatório rc6 — incluir nos prompts acima
- Constitution/specify: ler docs/web-app.md, RF22/RF23/RN11; incluir web operacional no MVP, sem câmera, upload de imagem, OCR/HTR interno para web apenas, ranking/revisão navegador e persistência central. Mobile sempre embarcado. Mesmas regras e perfis.
- Clarify/plan: ADR-011/P13, compatibilidade browser, worker CPU/concorrência, escopos de acesso, temporários, metas ponta a ponta e ausência de promessa offline web. Compartilhar domínio/validação se viável; manter SQL e API centrais.
- Checklist/tasks/analyze: T028–T030, AT57–64, conflitos cross-channel, ACK, egress, falha do worker, ausência de câmera, status do dashboard. Verificar que nenhum prompt transfere OCR mobile ao servidor.
- Implement/converge: PoC mobile e web antes de homologar bibliotecas/modelo/versões; executar somente tarefas aprovadas; exigir testes nos dois canais e ausência de egress, sem dados reais ou integração Maximo.

## Complemento obrigatório rc7 para todos os comandos
Leia os ADRs e o baseline de segurança. Maximo permanece futuro. Relacione RNF09–14 a tarefas, testes, responsáveis e evidências.

## Complemento obrigatório rc9 para todos os comandos
Leia os padrões de engenharia e ciclo de atualização. Aplique princípios X/XI e testes AT89–100. Preserve requisitos de manutenção durante migrações.

## Prompt adicional — feature de atualização
```text
/speckit-specify Especifique a manutenção segura do Maximo Lock com base nos princípios X/XI, RNF15–17 e docs/update-lifecycle.md: atualização de SDK/dependências/modelo/backend, compatibilidade de API, migrations, preservação de outbox/fotos, piloto interno e recuperação. Defina critérios observáveis, tarefas e evidências AT89–100. Não executar upgrade, publicar artefatos ou alterar ambiente real sem autorização explícita.
```
Depois aplicar clarify/plan/checklist/tasks/analyze; implementação somente em branch aprovada, homologação antes de release.

**Terminologia obrigatória rc9:** usar DESBLOQUEIO nas interfaces, documentação e contratos preliminares para os três tipos de cartão. Preservar os IDs e as regras de baixa documental e janela civil.

## Complemento obrigatório 0.7.0 (10/12/2026) — incluir nos prompts acima
- Constitution/specify: RF27 ([ADR-028](adr/ADR-028.md)) — tela de usuários e senhas na administração web (somente ADMIN, canal WEB, dentro das próprias unidades): criar, editar nome/perfil/unidades/ativo e redefinir senha; política de senha (10–128, letras e números, sem o login), hash Argon2id, sem exclusão.
- Plan/tasks: T049 e AT113–AT115; verificar encerramento de sessões e concessões offline ao mudar acesso ou senha, proteção contra autorrebaixamento e último ADMIN, CSRF e auditoria sem senha.
- Constitution/specify/tasks: RF28–RF30, RNF19, T050–T056 e AT116–AT122 ([ADR-029](adr/ADR-029.md) a [ADR-035](adr/ADR-035.md)) — ajustes do teste em campo no app Android. Não inventar medições: os testes foram manuais, sem cronômetro. RF05 segue pendente (P17) e a PoC do ADR-020 fica para implementação futura.

## Complemento obrigatório 0.6.0 (10/12/2026) — incluir nos prompts acima
- Constitution/specify: RF25 ([ADR-027](adr/ADR-027.md)) — exportar cadastros em XLSX no layout da importação e, na importação, atualizar quando a chave já existir (`id`, senão chave natural), sem exclusão pela planilha. RF26 ([ADR-020](adr/ADR-020.md), emenda) — ficha modelo de OCR com 13 campos fixos em português (BLOQUEIO: NÚMERO DO BLOQUEIO, DEPTO, NOME DA PESSOA, TAG, OPERADOR, ELETRICISTA, DATA DD/MM/AA, HORA HH:MM, NR LACRE; SOLICITANDO O DESBLOQUEIO: SOLICITANTE, ELETRICISTA, DATA, HORA). O layout pode mudar depois, com os mesmos campos.
- Clarify/plan: P24 (aprovação da ficha modelo) e P17 (modelo); ler [poc-ficha](poc-ficha/README.md) e `contracts/ficha-layout.json`. Não inventar campos nem trocar o conjunto de campos sem novo ADR.
- Checklist/tasks/analyze: T047, T048, AT110–112 e matriz; verificar que o OCR devolve as chaves do `fieldSet`, que todos os campos passam por conferência humana e que a importação não duplica nem apaga.
- Implement/converge: T048 começa pelos marcadores e recortes (sem modelo); reconhecimento só com modelo aprovado. Mudança de layout = nova entrada no JSON + `python tools/render_ficha.py`, sem alterar o reconhecimento.
