# Chrome no Windows e referências de movimento

Atualização de 18/12/2026. O rascunho preserva a integração existente do estúdio e mantém o envio de comandos de geração desativado. A verificação do Windows confirmou o executável assinado pelo Google, o proprietário da sessão interativa e a correspondência do motor CDP instalado com a fonte histórica. O perfil dedicado ainda não existia. As evidências do host permanecem privadas.

## Integração com o PCRA

O adaptador é uma biblioteca. O host privado fornece a raiz confiável, o módulo CDP já conferido e a validação das permissões vigentes. Esses dados ficam fora dos argumentos do agente e dos recibos públicos. Os métodos de leitura legados vinculados a projetos do Opera permanecem intocados.

1. `chrome_owner_windows.check_first_run(root, engine)` verifica assinatura, sessão do proprietário, caminhos, HOLD e ocupação por processos pesados. Não cria o provedor. Se já houver um registro ou diretório, retorna `RECONCILE_EXISTING`. Não tente remover os arquivos ou lançar um segundo Chrome.
2. Para uso futuro, o host precisa reservar com exclusividade o navegador e a sessão interativa. Deve fornecer uma função `check_lease` que valide as permissões de abertura e de observação separadamente, além de registrar os resultados no canal privado. As chaves internas `interactive_chrome` e `observe_flow` são intenções do adaptador, sem registro no kernel. A implementação privada da concessão e a retomada após encerrar o processo ainda estão pendentes.
3. `first_run` exige consentimento local em console interativo sem elevação e rejeita execução subordinada a um Job Object. A supervisão do PowerShell delegado pode encerrar os processos filhos ao sair. Não usar esse canal para manter uma janela viva. Não mudar as políticas do supervisor.
4. A criação do perfil é exclusiva. O adaptador chama `BrowserCDPProvider.start` com Chrome explícito. A prévia histórica com porta zero permanece apenas ilustrativa. O motor escolhe uma porta livre em loopback e restringe a origem do WebSocket à mesma porta. O adaptador confere o PID, o instante real de criação do processo, a linha de comando, o executável, a sessão do proprietário, o registro e o único listener IPv4 local. Falha parcial exige revisão privada. Nunca repetir o início automaticamente.
5. O proprietário entra no Google diretamente na nova janela e abre um projeto de teste. A função devolvida por `first_run` aceita o UUID esperado do projeto. Só funciona durante a sessão atual, com nova verificação da permissão e da identidade do processo. Não usar a data de gravação do registro como identificador do processo.
6. `chrome_flow_observer.observe_project` usa o mesmo `CDPSession` do PCRA, limita a leitura de metadados, confere o ID do alvo e a URL e envia uma expressão fixa de leitura. O código confere a origem e o caminho dentro da página e volta a conferir o alvo após a leitura. Não coleta textos livres, credenciais, imagens ou valores digitados. Não seleciona, preenche, envia ou baixa conteúdo.

A presença de um rótulo, o estado de seleção acessível e a capacidade funcional são três evidências distintas. Os sinais booleanos só indicam o que foi observado naquele momento. Um seletor oculto ou controle sem rótulo pode resultar em falso negativo. Um campo de arquivo compatível também pode pertencer a outro painel. Autenticação, limites, custo efetivo e controle de região requerem ensaios próprios. Nenhum desses sinais autoriza uma ação.

## Teste artístico proposto para uma referência descartável

O [comparativo de Grigory Androsov](https://grigoryandrosov.xyz/expressions/) usa uma animação 3D como guia temporal e um retrato como referência visual no HappyWan. Aos 6,29 e 7,29 segundos a elevação muda de ombro. Aos 21,38 segundos o resultado suaviza a abertura da mandíbula. O autor relata três quadros a menos no resultado bruto de 28 segundos. Isso motiva a conferência de duração e atuação separadamente.

Para avaliar o método no estúdio, preparar uma tomada original de quatro segundos em 24 fps, com 96 quadros e câmera fixa. Manter o enquadramento do retrato no primeiro quadro. Registrar os pontos de ação antes do teste.

| Quadros a partir de zero | Ação prevista | O que comparar |
| --- | --- | --- |
| 0–17 | Olhar lateral antes do giro | Direção da íris e estabilidade das pupilas |
| 18–41 | Cabeça acompanha o olhar | Silhueta, cabelo e acessórios |
| 42–65 | Sorriso assimétrico e um ombro elevado | Lado correto, pálpebras e cantos da boca |
| 66–95 | Soltar o ombro e estabilizar o rosto | Continuidade do contorno e pose final |

O [editor de vídeo do Flow](https://support.google.com/flow/answer/16935718?hl=pt-BR) documenta vídeo de entrada e elementos adicionais com Omni Flash 1.2. O [editor de imagens](https://support.google.com/flow/answer/16729550?hl=pt-BR) é uma operação separada. O estúdio já tem preparação offline em `cloud/flow_free_adapter.py`. Manter o guia de movimento e o retrato separados. Não usar estimativas estáticas como cotação ao vivo.

Após autorização específica, comparar o guia e o resultado em pistas alinhadas. Registrar a diferença em quadros no início e no pico de cada ação, a duração original e qualquer perda de identidade. Corrigir a causa de um desvio no meio da atuação antes de ajustar o último quadro. Nenhuma geração faz parte do pré-voo.

## Validação offline

Na raiz do repositório, execute `python3 -m unittest discover -s integrations/google_flow -p 'test_*.py' -v` e `python3 -m compileall -q integrations/google_flow`. Com Node disponível, a suíte também executa a expressão fixa em um DOM simulado. Os testes do provedor usam dados sintéticos e não abrem um navegador.
