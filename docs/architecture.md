# Arquitetura conceitual

```mermaid
flowchart TD
  M[Android corporativo] --> L[Room e evidências privadas]
  M --> H[HTR embarcado obrigatório]
  M <-->|HTTPS intranet| A[FastAPI]
  A --> S[(SQLite - arquivo local)]
  A --> F[Volume protegido de evidências]
  W[Web operacional Jinja2] <-->|HTTPS| A
  D[Dashboard Streamlit] -->|Leitura por identidade| A
  A --> O[Worker OCR/HTR interno: somente web]
  A -. fila futura restrita .-> G[Conector segregado + proxy de saída]
  G -. HTTPS autorizado .-> X[IBM Maximo Cloud]
```

## Limites e responsabilidades
- Mobile: captura, inferência OCR/HTR embarcada, edição, cache, validação de formato, persistência e sync. Modelo pré-provisionado; nenhuma rede no caminho da foto ao salvamento. Nunca acessar SQL ou Maximo diretamente.
- Servidor (OCR/HTR apenas para web PC): autenticação/autorização, validação de domínio e cadastros, idempotência, resolução de conflitos, trilha de auditoria, arquivos e API do dashboard.
- Worker OCR isolado processa apenas uploads web. O futuro conector Maximo terá fila e identidade próprias.
- Streamlit exibe a projeção autorizada pela API. O acesso a comandos administrativos ocorre no web operacional.

## Implantação proposta no Windows Server 2019
Serviços com contas dedicadas, proxy/reverse proxy e TLS aprovados, banco SQLite em disco local do servidor, com ACL restrita à conta do serviço e nunca em compartilhamento de rede (ADR-009), volume de fotos fora do webroot, logs/backup monitorados. Avaliar IIS ou hospedagem de serviço Windows conforme runtime. Ambiente dev/homologação isolado de produção. Sem publicação pública, sem túnel não aprovado. Distribuição mobile via MDM ou canal corporativo autorizado.

## Dashboard
Ativos elétricos/mecânicos e FORCE documental, separados por tipo e estado, permanecem em destaque sem limite temporal até desbloqueio e baixa documental confirmada no servidor. Desbloqueios confirmados ficam em cor neutra no dia do desbloqueio e nos dois dias seguintes; a partir da meia-noite do terceiro dia seguinte passam apenas ao histórico autorizado. A apresentação distingue status também por texto e não depende do status da OS. Filtros TAG, serial, centro de custo, tipo, data, status e OS; exibir duração e atualização do servidor. Mostrar avisos de pendências conhecidas, dispositivos sem contato e cobertura incompleta. Não alegar quantidade de pendências offline desconhecidas. Dados pessoais e evidências por autorização. TV é decisão futura; nenhuma tela pública/sem autenticação presumida.

## Capacidade
Banco central SQLite (ADR-009): um nó, um escritor por vez, sem réplica; reavaliar com mais de uma unidade gravando, exigência de alta disponibilidade, espera de lock acima de 1 s ou banco acima de 20 GB. Dimensionar volume de arquivos pela fórmula: cartões/dia × 2 fotos × tamanho médio × dias de retenção, mais margem, versões e backups. Medir volume real, concorrência e requisitos de SLA. Monitorar disco, banco, filas, certificados, backups, worker OCR, memória e falhas; definir limites com TI. Sem SLA inventado.

### Política de apresentação do dashboard (RF11 / RN06)
- Painel padrão: ativos e baixas pendentes conhecidos em primeiro plano; desbloqueios confirmados da janela civil em seção secundária. Sugestão visual (a validar em acessibilidade): vermelho para bloqueios ativos, laranja para FORCE ativo, cinza para desbloqueio confirmado; rótulos textuais obrigatórios e contraste adequado. Não usar verde como sinal de liberação.
- Filtros explícitos podem restringir a consulta; o padrão não impõe data inicial aos ativos. Ao limpar filtros, todos os ativos conhecidos reaparecem.
- Atualizar a classificação no servidor a cada consulta, inclusive após mudança de dia sem novos eventos. Cliente atualiza na próxima consulta bem-sucedida; em falha, indicar último sucesso e dado desatualizado. SLA de atualização permanece pendente (P10).
- Exemplo: desbloqueio em 29/11/2026, com baixa confirmada, permanece neutra até 01/12 inclusive; em 02/12 às 00:00 (fuso corporativo), passa ao histórico. Desbloqueio ainda sem baixa permanece destacada mesmo em 02/12. Se a baixa chegar nessa data, vai diretamente ao histórico pela data efetiva, com auditoria.

## Caminho crítico mobile
Foto → correção de perspectiva/recorte → OCR/HTR no aparelho → sugestões via SQLite → revisão → transação local + outbox. A interface permanece operável; rede e envio são independentes. Em falha ou limite de espera, disponibilizar edição manual preservando evidência. Não prometer execução em background com aplicativo fechado: usar agendamento permitido pelo SO e retomar ao abrir.

## Reconhecimento assistido (rc4)
No próprio dispositivo: OCR/HTR → normalização por campo → busca/ranking em índices SQLite de TAG/site, nome/matrícula, departamento/centro de custo → candidatos em botões → confirmação ou digitação/proposta → transação local. Nenhum endpoint de busca é necessário durante o registro. Atualização do catálogo ocorre separadamente por sync; versão e snapshots preservam rastreabilidade. Modelo e ranking independentes para comparar qualidade na PoC.

## Hierarquia de alvos rc5
Catálogo de alvos versionado (área, equipamento/grupo, dispositivo), sincronizado ao SQLite. Parser local e ranking por estrutura + catálogo; API recebe alvo/nível confirmado e snapshot. Dashboard mostra TAG, descrição e nível, pesquisa por TAG completa e filtros opcionais por hierarquia confirmada; vínculos são informativos. Uma baixa atua somente no cartão, nunca na árvore. Não filtrar ativos por idade nem ocultar pendências. Ver docs/tag-hierarchy.md.

## Canal web operacional (rc6)
O navegador oferece o mesmo domínio e fluxos autorizados do mobile, exceto câmera e modo offline. Upload de imagem ao serviço interno OCR, retorno de texto bruto por campo; ranking e revisão no navegador usando catálogo autorizado, sem persistência de dados sensíveis no cache do browser por padrão. A API revalida e grava diretamente no banco SQLite e volume privado, usando IDs, versões e idempotência comuns ao mobile. Isolar worker de reconhecimento com limites de CPU/memória, concorrência e tempo; indisponibilidade do worker não impede formulário manual ou dashboard. Sem egress. Não habilitar endpoint OCR para o fluxo mobile. Ver [web-app.md](web-app.md).

## Fronteiras rc7
Segmento clientes corporativos → HTTPS 443 → reverse proxy/API em zona de aplicações TI → banco SQLite e volume protegido no próprio host da API, sem porta de banco exposta; worker OCR web em conta/isolamento próprio sem egress. Admin via rede de gestão/PAM, não via internet. Sem conduíte para OT/CLP/SCADA. Fase futura: serviço de integração segregado, não exposto à internet, consome fila/API interna autenticada e de escopo limitado, inicia TLS ao tenant Maximo via proxy/firewall allowlist; sem acesso direto a SQL, sem callback ou inbound cloud. Não instalar conector em MVP. Política de administração e infraestrutura (MDM/PKI/patching) separada do tráfego de negócio. Diagrama e portas específicas a homologar com TI. [Baseline](cybersecurity-baseline.md).

## rc8 — isolamento para atualização
Clientes dependem de portas de reconhecimento, câmera, repositórios e rede; implementações nativas/HTTP ficam em infraestrutura. Mobile e web compartilham contratos e fixtures versionados; backend revalida. API versionada e migrations expand-contract permitem releases independentes com janela de compatibilidade aprovada. Worker OCR web isolado e modelo embarcado versionado; atualização nunca altera histórico, fila ou estado físico. Ver [padrões](engineering-standards.md) e [ciclo](update-lifecycle.md).

Aplicar o [layout por canal e os protótipos Stitch](layout.md).
