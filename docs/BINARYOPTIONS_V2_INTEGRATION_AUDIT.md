# Auditoria das integrações BinaryOptionsTools V2

Data da auditoria: 2026-11-30

## Escopo

O repositório Bot inclui BinaryOptionsTools V2 como submódulo Git:
- Caminho: `BinaryOptionsTools-v2/`
- Origem: https://github.com/ChipaDevTeam/BinaryOptionsTools-v2
- Commit fixado: `300569e50ece8cae1b88a5525e9268263141446f`

Esta auditoria não altera o submódulo nem a integração Pocket Option.

## Achados confirmados no commit fixado

### CloseOption

A biblioteca contém implementação Rust e wrapper Python assíncrono. O wrapper exige SSID com cinco campos: `token|sid|demo|public_code|hidden_code`.

O README upstream classifica CloseOption como Alpha/Beta e descreve Keep-Alive, núcleo WebSocket, negociação e histórico de candles de 30 minutos.

Pontos que precisam de testes/correções antes de considerar estável:
- validar autenticação e formato de SSID com credenciais DEMO reais;
- validar negociação, resposta de ordem e consulta de resultado em DEMO;
- validar candles e períodos: o wrapper Python expõe vários períodos, mas o núcleo Rust consulta uma rota chamada Get30Min; não presumir que todos os períodos funcionem;
- validar reconexão e encerramento de conexão;
- não tratar a mera existência dos métodos como prova de funcionamento no servidor.

### ExpertOption

O código Rust contém cliente, conexão WebSocket, módulo de perfil e alternância DEMO/REAL. Porém:
- o conector tenta regiões listadas e não inclui uma região DEMO separada;
- o método `disconnect` do conector apenas emite aviso e retorna sucesso, sem executar uma desconexão própria;
- o módulo Python publicado pelo binding PyO3 não registra nem exporta classes ExpertOption: o `lib.rs` registra Pocket Option e RawCloseOption, mas não ExpertOptions;
- os testes Rust incluídos no cliente contêm um teste que alterna explicitamente para conta REAL. Esse teste não deve ser executado neste projeto de estudo.

Consequência: não é correto afirmar que ExpertOption está pronta para uso pelo bot Python. É necessária uma implementação/exportação de binding e testes isolados, sempre com DEMO.

### IQ Option

O README e o roadmap do commit fixado indicam IQ Option como planejada, sem módulo de integração implementado. Não há correção pontual a aplicar: seria desenvolvimento de integração nova, fora do escopo desta etapa.

## Próxima etapa técnica

As alterações de implementação precisam ser feitas numa cópia/fork do repositório upstream, porque `BinaryOptionsTools-v2/` é um submódulo externo. Alterar arquivos no repositório Bot não altera o código interno do submódulo.

Ordem segura:
1. Corrigir e testar CloseOption em DEMO, começando por autenticação, conexão, saldo, ativos e candles; não enviar ordens automaticamente.
2. Implementar/exportar o binding Python de ExpertOption e corrigir o fluxo de conexão/desconexão; executar apenas testes de leitura em DEMO.
3. Manter IQ Option marcada como não implementada até existir uma implementação e testes próprios.
4. Preservar Pocket Option e manter qualquer teste de ordem explicitamente bloqueado por padrão.

## Limitação desta auditoria

A leitura estática do código não comprova que os servidores das corretoras aceitem as mensagens nem que as operações funcionem. Isso só pode ser confirmado com credenciais de teste DEMO válidas e execução controlada. Nenhum SSID, token ou credencial deve ser enviado ao chat ou commitado no Git.
