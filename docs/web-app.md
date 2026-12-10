# Aplicativo web operacional — rc6

## Escopo aprovado
O mesmo Maximo Lock pode ser usado no PC pelo navegador da intranet, para abertura e desbloqueio documental de bloqueios elétricos, mecânicos e FORCE. O dashboard continua sendo área de consulta. Não oferecer câmera no PC; selecionar imagem salva ou digitar manualmente. As fotos inicial e final permanecem evidências conforme ADR-005. Não confundir registro documental com autorização física.

| Capacidade | Android | PC web |
|---|---|---|
| Capturar pela câmera | Sim | Não |
| Selecionar imagem e digitar | Sim | Sim |
| OCR/HTR | No próprio dispositivo, offline | Worker no servidor corporativo |
| Sugestões, matrícula, TAG hierárquica, edição | SQLite local | Navegador com catálogo autorizado |
| Persistência | SQLite + fila + posterior sync | API central / SQLite do servidor e arquivos |
| Sem servidor | Registro local provisionado | Não promete funcionamento offline |
| Maximo real | Futuro via servidor | Futuro via servidor |

## Fluxo
1. Login e autorização; abrir novo cartão ou localizar cartão para registro de desbloqueio.
2. Selecionar arquivo local; enviar via HTTPS ao worker interno. Formulário manual disponível imediatamente, sem aguardar OCR. Nenhum acesso à câmera.
3. Retornar texto bruto por campo e incerteza quando disponível. No navegador, gerar sugestões usando catálogo autorizado, matrícula textual de 4 dígitos, TAG por nível e ranking. Permitir escolher, buscar, digitar ou propor item. Preservar edição humana se o OCR terminar depois.
4. Confirmar campos e evidência. API valida perfil, versão, idempotência e regras de domínio, persiste evento e foto; somente então exibir salvo. Sem confirmação, mostrar pendência/erro, permitir retry seguro e reconciliar pelo ID. O navegador não cria estado central por conta própria.
5. Dashboard e delta mobile refletem registro aceito. Ativos destacados até baixa confirmada; desbloqueios confirmados em cor neutra no dia e nos dois seguintes. Sem cascata por TAG.

## Arquitetura candidata, não homologada
FastAPI com Jinja2 para formulários, ranking e revisão no PC. FastAPI recebe comandos e enfileira OCR em processo interno isolado com timeout, cancelamento e fila limitada. Banco SQLite e volume de evidências no host interno da API (ADR-025). Streamlit consulta apenas a API de leitura. O mobile executa inferência local.

## Segurança e disponibilidade
TLS, autorização por operação e objeto, sessões seguras, sem cache persistente de dados pessoais no browser por padrão. Uploads com tipo real, tamanho, dimensão, hash, armazenamento privado e expiração de temporários aprovada. Sem envio externo, telemetria ou CDN externa para dados corporativos. Isolar falhas do worker da API e dashboard. Se apenas OCR falhar, entrada manual e salvamento continuam disponíveis com API ativa. Se rede/API falhar, manter edição na sessão enquanto possível, avisar que não foi salvo; não prometer offline web nem contornar contingência formal.

## Metas propostas ADR-011 e gate P13
Feedback ≤200 ms; OCR web p95 ≤5 s medido desde seleção confirmada do arquivo até sugestões (upload, fila, OCR, ranking); opção manual imediata. Avaliar carga simultânea, memória, navegadores corporativos, tempos frios/quentes, privacidade e uso com profissionais representativos. Fixar limites e critérios de aprovação com TI e Manutenção. Retenção temporária, rascunhos e capacidade ainda pendentes. Não substituir metas mobile ADR-008.

Rastreabilidade: RF22/RF23/RN11, T028–T030, AT57–64. Ver [arquitetura](architecture.md), [contratos](api-contracts.md), [segurança](security.md), [testes](acceptance-tests.md). Nenhum código implementado nem teste executado.

## rc7
FastAPI com Jinja2 é baseline. Templates, CSS, fontes e scripts servidos internamente, sem CDN/analytics. API e worker não expostos à internet, upload com limite de bytes/pixels/tempo e isolamento sem egress. Autorização por objeto e canal, CSP, CSRF e sessão segura. Catálogo em memória com escopo mínimo; não persistir dados sensíveis no navegador. Ver cybersecurity-baseline.md.

Aplicar o [layout por canal e os protótipos Stitch](layout.md).

Para estilos de todas as interfaces web, seguir o [ADR-021](adr/ADR-021.md). A CI compila os estilos e inclui os arquivos resultantes nos artefatos.
