# Hierarquia de TAGs industriais — rc5

Fonte: complemento do stakeholder. Exemplos W2 (Forno 2) e N3M03 (Moinho) foram informados; demais exemplos são sintéticos. A regra formal é proposta para homologação P12.

## Estrutura e aceitação
- Estrutura informada: área = uma letra e um dígito; equipamento/grupo = código da área seguido de uma letra e dois dígitos; dispositivo = código do equipamento seguido de ao menos uma letra e eventual sequência alfanumérica. Exemplos: `W2` (Forno 2), `N3M03` (Moinho), `N3M03LS01` (dispositivo fictício).
- Aceitar os três níveis como alvo do registro, sem exigir sufixo de dispositivo. Validar a estrutura e a existência do código separadamente. Exceções legadas, escopo por site e extensão mínima do sufixo devem ser homologados; permitir entrada manual e proposta provisória identificada.
- A hierarquia serve para busca e contexto documental. Nunca deduzir isolamento físico, aplicar FORCE, criar cartões filhos automaticamente ou propagar baixa aos níveis pai/filho. Cada cartão mantém serial, estado, evidência e relação OS próprios.

| Nível | Formato | Regex candidata (full match) | Exemplo |
|---|---|---|---|
| AREA | L D | `^[A-Z][0-9]$` | `W2` |
| EQUIPAMENTO | L D L D D | `^[A-Z][0-9][A-Z][0-9]{2}$` | `N3M03` |
| DISPOSITIVO | L D L D D L + alfanuméricos | `^[A-Z][0-9][A-Z][0-9]{2}[A-Z][A-Z0-9]*$` | `N3M03LS01` |

L = letra ASCII (maiúscula na chave de busca); D = dígito ASCII. A regex de dispositivo admite uma única letra após o equipamento como hipótese permissiva; confirmar se deve existir ao menos mais um caractere. Aplicar fullmatch, preservar original e não remover separadores indiscriminadamente. Não usar regex como prova de existência nem rejeitar exceções oficiais. Área e grupo são códigos completos, não truncamentos por padrão.

## Busca assistida offline
1. Extrair TAG via OCR e manter leitura bruta.
2. Classificar formatos possíveis, ponderar confusões visuais por posição (por exemplo N3MO3 → N3M03 como sugestão), consultar igualdade, prefixo e similaridade no catálogo SQLite. Não completar TAG nem substituir letra/dígito automaticamente.
3. Mostrar até três candidatos iniciais, com código, descrição e nível; se necessário indicar área/equipamento relacionado. Não excluir candidato plausível apenas pelo nível inferido. Campo sem candidato permite busca completa, digitação e proposta provisória.
4. Confirmação explícita, salvar ID e snapshot; não transformar um alvo de grupo em um de seus dispositivos. Se a TAG for W2, não exigir equipamento. Seleção hierárquica opcional: área → equipamento → dispositivo, podendo parar em qualquer nível. A digitação direta continua disponível.

## Dashboard e estados
Colunas sugeridas: cartão, tipo, TAG, nível, descrição, situação, datas. Filtros opcionais por área, equipamento e nível; explicitar se inclui descendentes e se mostra registros de ancestrais relacionados. Usar vínculos confirmados do catálogo, não simples prefixo como garantia de escopo. Cartão de área/grupo é exibido uma vez, no alvo registrado. Todos os ativos conhecidos permanecem destacados até baixa confirmada individual; desbloqueios confirmados em cor neutra no dia efetivo e dois dias seguintes; histórico preservado. A baixa do grupo não baixa nenhum dispositivo, nem a baixa do dispositivo altera o grupo. Não mostrar estado 'liberado' por ausência de cartão.

## Dados e integração
AlvoTAG com UUID, site, código original, chave de busca, nível, pai opcional, descrição, status, versão e referências oficiais. Vínculo pai validado por cadastro; não inventar pai se não existir. Cartão usa alvo_tag_id e snapshot; proposta provisória não é cadastro oficial. Maximo poderá mapear área/grupo/dispositivo a ativos, locais ou outro campo após homologação. Uma OS por cartão, sem expansão automática.

## Gate P12 e critérios de PoC
Confirmar exceções, sufixos, caracteres, sites, hierarquia oficial, mapeamento externo. Testar AT49–56; medir precisão por nível, top-1/top-3, erro de nível, latência e número de toques. A estrutura pode melhorar as sugestões, mas nenhum ganho foi medido. Modelo HTR e framework seguem condicionados à PoC. Não usar imagens reais fora do ambiente autorizado.
