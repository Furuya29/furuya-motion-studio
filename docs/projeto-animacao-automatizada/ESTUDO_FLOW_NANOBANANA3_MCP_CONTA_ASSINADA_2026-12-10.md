# Estudo de viabilidade — controle do Flow/Nano Banana 3 pela assinatura do proprietário via ChatGPT/PCRA

**Data:** 10/12/2026. **Pedido:** o usuário deseja que o ChatGPT controle sua conta assinada do Google Flow e o novo Nano Banana 3, por MCP ou outro meio, preferencialmente sem pagar API adicional.  
**Status:** **VIÁVEL EM PRINCÍPIO / SOMENTE ESTUDO**. Não foi conectada conta, instalado MCP, usado crédito, testada a UI do Nano Banana 3, acessado computador ou liberada a fila PCRA.

## Caminhos verificados

### 1. Servidor MCP comunitário controlando navegador autenticado — rota que reutiliza assinatura

Projetos independentes (verificar segurança antes de escolher, não executar simplesmente por existir):
- https://github.com/felipedamacenoteodoro/mcp-google-flow — Node.js 20+, Chrome com perfil de login isolado, navegador via CDP local, MCP stdio para listar projetos, gerar imagem/vídeo, baixar mídia, câmera/modos/configuração e fluxo de confirmação de gastos. Em SECURlTY.md descreve cofre restrito de arquivos, localhost, mascaramento de logs e orçamento/quote single-use para ações pagas. O próprio README avisa que automação da UI **não é oficial**, pode contrariar termos do Google e provocar restrições na conta. A versão inspecionada descreve rótulos UI validados em 08/10/2026, antes do Nano Banana 3 de 08/12.
- https://github.com/miyakejima/google-flow-mcp — MCP comunitário local para Codex/Antigravity e clientes MCP stdio; inspeciona opções de modelos e resolução na conta e usa assinatura existente sem API key. Declara fase alpha, integração por Chrome, download/filas. Conector de login com extensão manipula cookies do navegador sob clique do usuário, portanto requer auditoria de segurança rigorosa; algumas opções de auto-aprovação das confirmações internas do Flow precisam ser alinhadas à política do proprietário. README consultado em 10/12.
- https://github.com/GabrielGargiuloDev/google-flow-mcp — Playwright/CDP, Chrome dedicado, imagens e vídeos gerados no Flow e salvos. O README avisa explicitamente sobre possíveis termos/limites e inclui medida antidetecção, portanto **não é candidato preferido** para configuração produtiva por risco adicional.
- Outros projetos citados no índice da web existem, mas não foram auditados aqui; não pressupor que sejam confiáveis apenas por estarem no GitHub.

**Limite do que já foi demonstrado:** projetos MCP acima alegam/implementam fluxos reais de Google Flow. **Não foi comprovada a manipulação específica do editor de seleção de objetos, decomposição de camadas e geração Nano Banana 3 lançado em 08/12/2026**. É preciso teste read-only de identificação do modelo e verificação de cada controle antes de gastar cota ou afirmar suporte total.

### 2. API oficial do modelo Nano Banana 3 (diferente da assinatura)

Google confirma Nano Banana 3 em Gemini API e AI Studio: https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/ . Tabela https://ai.google.dev/gemini-api/docs/pricing/ indica modelo `gemini-nano-banana-3` sem camada gratuita de API padrão, imagem 1K a cerca de US$0,0336 na modalidade standard (+entrada). **Assinatura de consumidor Google AI Plus/Pro/Ultra/Flow não inclui automaticamente os créditos/billing de API**. É integração mais estável para produção com API oficial, mas não satisfaz prioridade de evitar gastos adicionais. AI Studio tem opção de testes sem equivaler a cotas de Flow.

### 3. Controle de UI por agente navegador

Como contingência para ações que MCP não exponha: automação de navegador em sessão assinada do próprio usuário (com prova de permissão/termos/limites), ou Work/Cloud Browser se usuário o autorizar explicitamente; **não presumir que ChatGPT normal controle navegador local de maneira direta**. Não usar o Desktop Commander, não criar transporte adicional nem exigir plano Work conforme preferências registradas. Sessão web de terceiro, APIs de automação e credenciais nunca devem ser expostas a GitHub, issue, logs ou chat.

## Arquitetura visada, sem substituir sistemas atuais

`ChatGPT normal → GitHub/Cloudflare/PCRA autenticado → cliente/orquestrador MCP do PCRA → servidor comunitário MCP local em Windows → Chrome com sessão Google Flow de perfil dedicado → geração/edição via assinatura Google → arquivo PNG/MP4 → pasta de assets privados de Aenvarath → QA/Blender/Krita/OpenToonz`.

- Manter no PCRA as operações tipadas, grants, recibos e rollback. Executar apenas com **host online e canal comprovadamente produtivo**.
- Teste primeiro read-only: presença de login, plano, modelos disponíveis (Nano Banana 3 exato, não Nano Banana 2/Pro), opções de resoluções, créditos e recursos do editor. Verificar fornecedor do projeto/código e licenças.
- Etapa de testes com autorização explícita: criar projeto de prova isolado, upload apenas de assets canônicos consentidos, solicitar **uma imagem de teste** da personagem Nólyrien com versão canônica; garantir ausência de alterações indesejadas em rosto, coroa, cabelo, roupa; segundo teste edita só uma região, comparando hashes semânticos e imagem antes/depois.
- Gestão de cota: confirmação humana por preço/ação paga, orçamento máximo por job, quotas do Flow, observabilidade e rate limiting. Nunca assumir que gerar imagens é sempre gratuito/ilimitado; contas, credenciais e suspensão são riscos. Sem tentativa de contornar antifraude/bloqueio/captcha.
- Autenticação: login manual no Chrome em **perfil isolado**; credenciais, cookies e DevTools apenas locais e restritos a localhost, logs sanitizados; não instalar extensão com acesso a cookies sem auditoria.
- Se serviço Google alterar interface, FAIL CLOSED e marcar “indisponível”; não substituir modelo ou consumir créditos de outro modo sem aprovação.
- Saída: mídia, registro de modelo, prompt de tomada, semente se exposta, entrada, data, validação de identidade, autoria/licença, recibo de execução PCRA.
- Não aprovar acesso persistente sem auditar segurança, regras do Google e procedimentos de restauração. Automação por navegador é frágil e **pode gerar bloqueios de conta**; não há confirmação de autorização do Google para o fluxo comunitário.

## Evidências
- Google Flow recursos Nano Banana 3 / ferramentas: https://support.google.com/flow/answer/16729550?hl=pt-br
- Google Nano Banana 3 no Flow 08/12/2026: https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/
- API modelo e preços: https://ai.google.dev/gemini-api/docs/pricing/
- Projeto 1 README e Security: https://github.com/felipedamacenoteodoro/mcp-google-flow
- Projeto 2 README: https://github.com/miyakejima/google-flow-mcp
- OS PCRA já existente e com prioridade secundária: https://github.com/Furuya29/desktop-tutorial/issues/320

**Efeito desta nota:** preservar oportunidade de integração. Nenhuma instalação, execução, aceite de Termos, consumo de créditos, modificação no próprio Google Flow, fusão do PR #13 ou reordenação de backlog.
