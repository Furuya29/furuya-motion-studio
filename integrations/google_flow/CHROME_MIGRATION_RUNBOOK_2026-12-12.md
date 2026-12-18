# Migração da automação Google Flow — Opera GX → Chrome

**Data do estudo:** 12/12/2026. **Estado:** código de preparação e inspeção read-only na PR #18; **sem instalação/ativação no Windows e sem acesso ao Flow**.  
**Objetivo do proprietário:** voltar a controlar Google Flow / Nano Banana 3 pelo ChatGPT normal com PCRA e assinatura Google AI Pro existente, aproveitando a automação previamente funcional no Opera GX, mas substituindo-o pelo Chrome instalado para reduzir duplicação de software e uso de recursos.

## 1. Automação anterior: evidência recuperada

Origem **privada**: `Furuya29/desktop-tutorial`, PR #44, branch `pcra-v014-direct-relay-redesign-20261023`:

| Elemento da implementação anterior | Situação de migração |
| --- | --- |
| `v014/bridge_windows/legacy_browser_cdp_v013.py` | Motor CDP reutilizável da v0.13; não reimplementar cliente WebSocket/DOM por conta própria |
| `v014/bridge_windows/flow_cdp_adapter_v014.py` | Inspetor de aba/projeto Flow e DOM em modo read-only; precisa parametrizar Chrome e remover pressupostos Opera/porta legada |
| `v014/bridge_windows/flow_owner_session_readonly_v014.py` | Descoberta de sessão owner-pinned, porta CDP dinâmica, sem cookies; generalizar identidade de browser |
| `v014/bridge_windows/flow_opera_readonly.mjs` | Inspeção das referências início/fim, hashes e recibos; manter como artefato histórico |
| `v014/legacy_recovery/AVPE002_flow_attach_generate_20261023_r02_source.txt` | Script histórico de upload/geração; **não reexecutar** automaticamente |
| `v014/HANDOFF_P0_FLOW_FFMPEG_CONSOLES_SYNCTHING_20261106.md` | Evidência de um vídeo Flow realmente gerado/baixado/inspecionado com FFmpeg em 06/11; não confundir com teste de browser no Chrome |

**O que já funcionou:** CDP → interface Flow → upload de quadros → preenchimento de prompt → geração autorizada UMA VEZ → download com evento de conclusão → validação FFmpeg. **Não** implica que a mesma sessão ou os mesmos seletores de interface estejam hoje operacionais.

**Atenção à proveniência:** projeto Flow, nomes de arquivos, paths privados, hashes de arte e ID real de conta devem ficar somente no repositório PCRA privado e nos assets do proprietário. Os testes da PR pública usam **identificadores e paths fictícios**.

## 2. Decisão Chrome (sem duplicar instalações)

- Usar o `chrome.exe` **já instalado** e manter uma única sessão de automação dedicada, persistente e identificada por PCRA.
- O Chrome 136+ ignora CDP remote debugging no perfil padrão. Exigir `--user-data-dir` **não padrão**, dedicado ao Flow. Referência oficial: https://developer.chrome.com/blog/remote-debugging-port
- O perfil dedicado não é o navegador cotidiano nem a pasta de perfis Opera GX. **Não copiar/importar cookies, tokens, senhas ou `Local State` entre navegadores**. O proprietário autentica pessoalmente no Google quando necessário.
- O Chrome pessoal do proprietário não deve ser fechado, reiniciado ou deslogado. Não criar segundo launcher/tarefa do PCRA; orquestrar a sessão como recurso existente no agente.
- CDP somente `127.0.0.1`, porta **dinâmica** obtida da sessão owner-verified existente; não fixar as antigas portas de Opera `55870` ou `61354`. Verificar PID/executável/perfil/port pela fonte privada confiável antes de chamar o inspetor.
- Não usar argumentos de remoção do sandbox, bypass de proteções, supressão de verificações de segurança, antidetecção ou DevTools exposto à rede.
- Nenhum programa Opera é removido nesta migração. Perfis/histórico ficam preservados para rollback e inventário. Economias de disco/RAM serão medidas antes/depois; a existência de um perfil Chrome dedicado ainda ocupará espaço.
- Reduzir simultaneidade de jobs, evitar múltiplas instâncias Chrome e reutilizar a sessão, em vez de iniciar navegador a cada prompt.

## 3. Código publicado nesta PR para o Chrome

- `chrome_migration.py`: função pura `plan_dedicated_chrome` fornece **somente preview não executável** de abertura do Chrome com perfil isolado; rejeita perfil padrão, perfil Opera, caminhos inseguros, executável diferente de Chrome; `inspect_flow_tabs` valida metadados CDP de um único alvo `flow.google.com` e WebSocket loopback, sem expor sua URL.
- `chrome_cdp_probe.py`: `probe_chrome_flow_readonly` lê no máximo 150.001 bytes do endpoint **local** `/json/list`, sem proxy/redirecionamento, retornando apenas se há aba Flow compatível. O ponto de entrada não é registrado no PCRA atual e requer fonte autenticada de porta.
- Testes `test_chrome_migration.py` e `test_chrome_cdp_probe.py` executados em GitHub Actions com respostas **simuladas**; não autenticam na conta Google, não confirmam o Nano Banana 3 nem abrem Chrome.
- `flow_contract.py` existente permanece `dispatch_enabled=false`: **nenhuma chamada remota é autorizada neste estágio**.

## 4. Rollout posterior, sem bloquear o PCRA P0

1. Confirmar por recibo assinado que PCRA Gen23/release vigente está disponível, saudável, sem operação concorrente e com contrato de execução produtiva. Consultar a fonte canônica PCRA antes de emitir comando.
2. Inventariar Chrome, portas/sessões/CDP e perfis **somente de leitura**, sem tocar no Opera GX ou Chrome cotidiano.
3. Se não houver perfil Chrome de automação pronto, criar um **único** perfil dedicado após autorização no PCRA e login Google **feito pelo proprietário**; nunca exportar senhas/cookies. Fazer backup antes de qualquer migração de arquivos.
4. Provar que o inspetor local encontra **exatamente uma** aba Flow, que a conta autenticada abre o workspace e que o Nano Banana 3 está disponível; verificar no ambiente real o editor de seleção localizada que apareceu no Chrome móvel. Não confundir aba aberta com login ou compatibilidade do editor.
5. Adaptar o driver CDP v0.13 existente para o Chrome, sem duplicá-lo ou reescrever toda a automação; testes de leitura/seleção de modelo e carregamento de referência **sem clique em Gerar**.
6. Usar os contratos de gasto, idempotência e recibo. Somente após aprovação do custo real de uma geração e autorização do operador, executar um teste mínimo, baixar arquivo, comparar contra referência e salvar hashes em repositório **privado**.
7. Reconciliar créditos/efeitos antes de qualquer retry, marcar falhas por UI alterada e fazer rollback do adaptador se houver regressões, sem apagar o perfil antigo.

## 5. Proteções e pendências

- A migração é **componente subsidiário do estúdio**, não uma nova infraestrutura concorrente do PCRA; não modificar Gen23, PRs prioritárias, OwnerSeal, HOLD, bancos SQLite ou filas.
- Sem assinatura/API adicional: usar a conta Flow já contratada, mas **automação não oficial pela interface pode ter restrições contratuais e riscos para a conta**; verificar termos e privilégios antes do uso produtivo.
- Não afirmar suporte a `select` ou `layer edit` no MCP comunitário sem teste real. O CDP local herdado do PCRA pode suprir funções do navegador, desde que homologado em Chrome e respeitadas as regras do Google.
- **Aprovado pelo proprietário como recurso do estúdio**: versão atual da personagem Nólyrien foi aceita visualmente neste chat. Não refazer imagens nem consumir créditos por conta própria. A primeira fase operacional é inventário/inspeção.
- **Pendente:** integração ao bridge produtivo PCRA, sessão Chrome autenticada, UI/mudança de modelo real, autorização de crédito, execução E2E e QA.

## 6. Definição de pronto

Sucesso só quando existir recibo PCRA real, conta correta confirmada, modelo exato selecionado, controle de UI funcionando no Chrome, um job consentido gerado sem duplicidade, asset baixado e hash/QA reportados. **Green em GitHub Actions comprova apenas o código offline, não esse resultado.**
