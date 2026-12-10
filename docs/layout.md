
# Layout das interfaces

O [sistema visual do Stitch](stitch/maximo_lock_design_system.md) e os 28 protótipos abaixo são a referência para composição, hierarquia e estados. Os HTMLs originais são material de design. Na aplicação, empacotar Inter, ícones, estilos e demais recursos aprovados localmente. Não incorporar scripts CDN nem carregar fontes externas. Exemplos de registros e contagens são dados ilustrativos.

## Aplicação por canal

- Android: reproduzir em Compose as telas M01 a M19. Centralizar cores no tema, tipografia em sp, dimensões em dp e estado no ViewModel. Usar alvo de toque mínimo de 48 dp e ação primária de 56 dp. Na conferência, permitir comparar foto e campos sem perder correções. Mapear confirmação local, pendência, conflito e expiração aos respectivos estados persistidos.
- PC: implementar W01 a W08 em templates Jinja2 com CSS compartilhado e arquivos locais. OCR assíncrono, submissão por formulário e revisão por campo seguem os contratos existentes.
- Dashboard Streamlit: reproduzir o painel Bloqueios e FORCE com indicadores de ativos, desbloqueios nos últimos três dias civis e baixa pendente, seguidos dos cartões registrados. Contagens refletem unidade, filtros e dados autorizados da API. Exibir atualização e cobertura. Identificar bloqueios por vermelho, FORCE por âmbar e desbloqueios confirmados por cinza, sempre com rótulo. Uma pendência continua destacada até confirmação central. Verde floresta identifica a marca e as ações.
- Usar fundo #F4F7F5, superfície branca, primária #237A50 e texto #172D24. Para códigos, matrículas e horários usar numerais tabulares. Implementar o tema Streamlit por configuração e componentes suportados, evitando seletores internos instáveis.

## Inventário da exportação

| Tela | Protótipo de referência |
|---|---|
| Dashboard | [Dashboard — Bloqueios e FORCE — Maximo Lock](stitch/dashboard_bloqueios_e_force/code.html) |
| M01 | [M01 — Login Corporativo — Maximo Lock](stitch/m01_login_corporativo/code.html) |
| M02 | [M02 — Início Mobile — Maximo Lock](stitch/m02_in_cio_mobile/code.html) |
| M03 | [M03 — Tipo de Registro — Maximo Lock](stitch/m03_tipo_de_registro/code.html) |
| M04 | [M04 — Escolher Entrada — Maximo Lock](stitch/m04_escolher_entrada/code.html) |
| M05 | [M05 — Câmera Conceitual — Maximo Lock](stitch/m05_c_mera_conceitual/code.html) |
| M06 | [M06 — Revisar Imagem — Maximo Lock](stitch/m06_revisar_imagem/code.html) |
| M07 | [M07 — Lendo a Ficha — Maximo Lock](stitch/m07_lendo_a_ficha/code.html) |
| M08 | [Conferência Mobile — Maximo Lock](stitch/m08_confer_ncia_mobile/code.html) |
| M09 | [M09 — Seletor TAG e Pessoa — Maximo Lock](stitch/m09_seletor_tag_e_pessoa/code.html) |
| M10 | [M10 — Lista de Cartões — Maximo Lock](stitch/m10_lista_de_cart_es/code.html) |
| M11 | [M11 — Localizar Cartão — Maximo Lock](stitch/m11_localizar_cart_o/code.html) |
| M12 | [M12 — Detalhe do Cartão 91002 — Maximo Lock](stitch/m12_detalhe_do_cart_o_91002/code.html) |
| M13 | [M13 — Confirmação de Abertura — Maximo Lock](stitch/m13_confirma_o_de_abertura/code.html) |
| M14 | [M14 — Registrar Desbloqueio — Maximo Lock](stitch/m14_registrar_desbloqueio/code.html) |
| M15 | [M15 — Confirmação de Desbloqueio — Maximo Lock](stitch/m15_confirma_o_de_desbloqueio/code.html) |
| M16 | [M16 — Pendências de Envio — Maximo Lock](stitch/m16_pend_ncias_de_envio/code.html) |
| M17 | [M17 — Conflito de Sincronização — Maximo Lock](stitch/m17_conflito_de_sincroniza_o/code.html) |
| M18 | [M18 — Sessão Offline Expirada — Maximo Lock](stitch/m18_sess_o_offline_expirada/code.html) |
| M19 | [M19 — Novo Item Provisório — Maximo Lock](stitch/m19_novo_item_provis_rio/code.html) |
| W01 | [W01 — Login Web — Maximo Lock](stitch/w01_login_web/code.html) |
| W02 | [W02 — Início Operacional — Maximo Lock](stitch/w02_in_cio_operacional/code.html) |
| W03 | [Web Novo Registro — Maximo Lock](stitch/w03_web_novo_registro/code.html) |
| W04 | [W04 — Reconhecimento e Revisão — Maximo Lock](stitch/w04_reconhecimento_e_revis_o/code.html) |
| W05 | [W05 — Busca de Cartões — Maximo Lock](stitch/w05_busca_de_cart_es/code.html) |
| W06 | [W06 — Detalhe do Cartão 91002 — Maximo Lock](stitch/w06_detalhe_do_cart_o_91002/code.html) |
| W07 | [W07 — Registrar Desbloqueio Web — Maximo Lock](stitch/w07_registrar_desbloqueio_web/code.html) |
| W08 | [W08 — Resultado do Registro — Maximo Lock](stitch/w08_resultado_do_registro/code.html) |

Para estilos de todas as interfaces web, seguir o [ADR-021](adr/ADR-021.md). A CI compila os estilos e inclui os arquivos resultantes nos artefatos.
