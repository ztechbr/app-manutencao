# Evidência — fluxo integrado no emulador Android (2026-12-03)

Ambiente: AVD `test_api34` (Android 14, x86_64, emulador 37.2.12, sem hardware real), APK debug
`0.1.0-mvp`, API local `uvicorn maximolock.asgi:app` em 127.0.0.1:8000 (SQLite `var/dev.db`, seed sintético),
acesso pelo emulador via 10.0.2.2 (cleartext apenas no build debug). Interação por `adb shell input` e
`uiautomator dump`. **Simulação**: não substitui teste em aparelho homologado, MDM, luvas, luz de campo ou rede da fábrica.

| Passo | Resultado observado |
|---|---|
| Login online `op.demo` + dispositivo provisionado | Início exibido; concessão offline até +12 h |
| Abertura ELETRICO, CameraX (câmera virtual), "Usar foto" | Foto cifrada no cofre; leitura informa "Modelo de leitura não provisionado" e cai para manual |
| Busca TAG "N3MO3" (catálogo local) | Sugestões N3M03, N3M08, N3M09 — igual a `contracts/fixtures/ranking.json` |
| Busca solicitante "0047" | João Silva · Matrícula 0047 · Manutenção Elétrica |
| Salvar abertura 91001 | "Salvo no aparelho — envio pendente" → em segundos "Confirmado pelo servidor" |
| DESBLOQUEIO com foto final | Detalhe "Desbloqueio confirmado"; servidor: `DESBLOQUEIO_REGISTRADO` v2, canal MOBILE, painel conta 1 desbloqueio recente |
| Modo avião; abertura manual 91002, TAG "w2" → W2, solicitante provisório "Pedro Exemplo" (0099) | Ranking offline correto; marcação "Provisório — pendente de validação"; Início "1 registro(s) aguardando envio" |
| `am force-stop` + reabrir offline | Pendência preservada (1 registro) |
| Desligar modo avião | WorkManager drenou sozinho: `catalog-proposals` + `sync/events` 200; servidor tem 91002 v1 e proposta PESSOA PENDENTE |
