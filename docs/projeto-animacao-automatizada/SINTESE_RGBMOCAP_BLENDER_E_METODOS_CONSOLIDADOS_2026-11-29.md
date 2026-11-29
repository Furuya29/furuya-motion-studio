# Síntese técnica — RGB MoCap + Blender + arquitetura multimétodo de Aenvarath

**Data:** 29/11/2026
**Decisão/feedback do proprietário:** "Isso pode ser a solução para nós, junto com todas as outras descobertas que fizemos aqui também."
**Estado:** HIPÓTESE PRIORITÁRIA DE PESQUISA / síntese aditiva; **não é autorização de instalar, pagar, executar no Windows, antecipar a OS PCRA #320 nem alterar o cânone**. Integra tecnologias ao planejamento preexistente sem criar projeto/motor paralelo.

## 1. Por que as descobertas se complementam

O estudo mais recente de [RGB MoCap](https://github.com/toyxyz/toyxyz_RGBMocap) mostra um software que extrai movimento em esqueleto 3D a partir de vídeo, permite retarget e exporta FBX/BVH ou projetos Blender; há automação por CLI documentada. O programa não é um gerador de cenas: sua saída alimenta os rigs e a composição que já existiam no núcleo 3D/híbrido de Aenvarath.

Arquitetura, preservando decisões anteriores:

- **ChatGPT normal → PCRA existente**, com grants/recibos e sem recriar Cloudflare/transportes → **Blender Python (bpy)**/CLI; Blender MCP somente adaptador opcional auditado.
- **Asset & Character Consistency**: fichas, turnarounds, rostos, malhas, material, cabelos, roupas e versões imutáveis; locais/câmeras/props em projetos persistentes `.blend`. O controlador, não o modelo generativo, detém autoridade sobre geometria e layout.
- **Fontes de movimento**: (a) keyframes autorais; (b) vídeos de atuação próprios/licenciados → RGB MoCap / FreeMoCap / outros extratores → BVH/FBX/Actions/NLA; (c) vídeo de referência + Wan2.2 Animate, se hardware e licença suportarem. O modo automático determina a técnica por tomada com revisão, sem abandonar outras opções.
- **Correção de movimento**: normalização e retarget entre biótipos, IK/FK, root motion, pé preso ao chão, contato de mão/objeto, colisões, limite de juntas, antecipação/impacto e animação secundária (capa, roupa, cabelo, asas). **Mocap não fornece automaticamente biomecânica perfeita, expressividade ou asa funcional**.
- **Traditional 2D Engine**: Krita, OpenToonz, desenhos-chave e intervalação 2D, inclusive acabamento anime japonês e modo híbrido; 3D não substitui render 2D quando a direção exige.
- **IA local generativa (opcional)**: Wan2.2 Animate, LTX, HunyuanVideo/ComfyUI ou outros candidatos para refinamento condicionado por pose/depth/edges/keyframes, após benchmarks de direitos, desempenho e identidade; nunca permitir drift em materiais/cenário canônico.
- **Cinematic Composition & QA**: Blender EEVEE/Cycles conforme hardware, render passes, simulação de neve/fumaça/fogo com interação volumétrica e luminosa, FFmpeg/ffprobe, Kdenlive/MLT, Remotion, som, controle de tempo/visemas e revisão temporal cross-shot.
- **Prova de continuidade**: cada job salva source assets, rig/actions, cena, JSON de shot, áudio, preview, render, parâmetros de ferramenta, hash, logs de recursos, retakes/erros e recibo do PCRA, permitindo reabertura e correção localizada.

## 2. Limitações e gates reais do RGB MoCap

Fonte oficial verificada neste turno: [README](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/README.md) e [licença MIT do aplicativo](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/LICENSE).

- Programa **local** no Windows, requer **GPU NVIDIA compatível e driver apropriado + OpenGL 4.3**. PC atual AMD RX 580/FX-4300/16GB não satisfaz requisito oficial de NVIDIA. Não instalar e prometer resultado no PC atual.
- Futura RTX 5090 32GB é plataforma plausível de ensaio; necessidade de RAM/disco/CPU depende do modelo/carga real e variantes.
- O repositório tem **CLI, agentes, FBX/BVH e integração Blender**, mas isso **não demonstra instalação e operação via PCRA desta conta**, nem qualidade garantida do vídeo escolhido.
- **MIT cobre o RGB MoCap original**, mas checkpoints, fornecedores, SMPL-X, SMPL-H, FlowHMR, ExMR, GVHMR e complementos podem ter termos de uso independentes, incluindo restrições de finalidade comercial. Fazer auditoria da **cadeia completa** antes de usar material em produto comercial; uso gratuito local ≠ autorização comercial irrestrita.
- Vídeo de movimento encontrado na rede não é automaticamente livre por ausência de aviso de copyright. Usar gravação própria/autorizada ou fonte com direitos documentados.
- Vídeo monocular tem oclusões e ambiguidade de profundidade; rastreamento de mãos/contato pode falhar; correções por IK e keyframes são obrigatórias quando necessárias.

## 3. Encadeamento de pilotos e decisões

**P0 — nenhuma ação nova automática:** a OS [#320 PCRA](https://github.com/Furuya29/desktop-tutorial/issues/320) continua em **BACKLOG / pós-prioridades**, aguardando homologação PowerShell/Windows e liberação. Não habilitar um novo transporte, MCP concorrente, credenciais nem bypass do HOLD.

**P1 — provar controle Blender antes de mocap**: quando autorizado e operacional, inventário PC e assets canônicos; abrir ou criar a vila destruída como cena 3D **real editável** e salvar `.blend`; segunda ordem altera apenas câmera e comprova conservação semântica dos objetos. Efeitos reais no espaço, não overlay superficial.

**P2 — provar corpo real no hardware atual**: caso exista rig/asset canônico e viabilidade, produzir 2–5s de Nyraelis na vila com keyframes/IK reais no Blender; não confundir preview 2D/câmera com movimento de personagem, nem projetar forçosamente a futura ferramenta RTX no RX580.

**P3 — ensaio futuro RGB MoCap em GPU NVIDIA:** vídeo de movimento próprio/licenciado, extração esqueleto (escolher modelo autorizado para uso), export FBX/BVH ou ação Blender, retarget para personagem aprovado, correção IK de pés/mãos e preview 2–5s. Guardar licenças, asset e dados intermediários para reutilização.

**P4 — cinema completo:** comparar take 3D determinístico, take 2D tradicional e gerativo condicionado, escolher pelo critério visual/consistência/tempo/custo; comp, áudio e QA. Só depois expandir para guarda correndo, Nólyrien erguendo-se/caminhando, asas negras na lombar e voo externo sobre a torre.

**Aceitação separada por capacidade:** conexão PCRA real; cena `.blend`; edição cirúrgica; animação corporal; captura mocap; retarget; licença comercial; acabamento anime; QA entre tomadas. **Nenhuma dessas competências está homologada apenas pelo estudo dos tutoriais.**

## 4. Relação com histórico e não substituição

- [Arquitetura consolidada do Estúdio](ARQUITETURA_CONSOLIDADA_MEGA_ESTUDIO_ANIMACAO_2026-11-16.md) continua fonte principal.
- [Protocolo ChatGPT/PCRA/Blender](PROTOCOLO_CHATGPT_PCRA_BLENDER_CENA_3D_REAL_2026-11-28.md) continua sendo requisito de controle direto.
- [Motion Control + retarget por vídeo](REFERENCIA_19_MOTION_CONTROL_VIDEO_MOCAP_BLENDER_2026-11-28.md), [Claude/Blender MCP](REFERENCIA_18_CLAUDE_BLENDER_MCP_CENARIOS_PERSISTENTES_2026-11-28.md), [continuidade e IA local RTX](REFERENCIA_17_AUDITORIA_LOCAL_NUVEM_CONSISTENCIA_TOTAL_E_PIPELINE_RTX5090_2026-11-28.md), [MatteStudio/produção por cenas](REFERENCIA_16_MATTESTUDIO_AUTORIA_CUSTOS_CLOUD_E_ROTA_LOCAL_RTX5090_2026-11-27.md).
- Projeto narrativo Aenvarath (privado) mantém o cânone e os assets aprovados, não transferi-los a este repositório público.
- **Não** substituir rigs, 2D/OpenToonz, IA generativa ou método A/B/C por RGB MoCap; ele é um novo fornecedor possível de animação para o mesmo sistema.
- **Não** fazer merge do PR #13, alterar a OS PCRA, instalar, baixar modelos, gastar créditos ou executar no Windows por esse registro.

**Veredito:** solução **arquitetural plausível e promissora** para consistência e atuação, não uma garantia de perfeição. A integração só será confirmada quando cenas e personagens canônicos permanecerem editáveis e o vídeo aprovado demonstrar movimento verdadeiro, sem deriva crítica, usando software licenciado e recibos reais.
