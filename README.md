# Bot — migração para BinaryOptionsTools V2

Este repositório está migrando da biblioteca antiga `pocketoptionapi_async` para **BinaryOptionsTools V2**, mantida pela ChipaDevTeam.

## Código novo

O projeto novo foi incluído como submódulo Git em:

`BinaryOptionsTools-v2/`

Repositório de origem: https://github.com/ChipaDevTeam/BinaryOptionsTools-v2

Commit de origem fixado nesta migração: `300569e50ece8cae1b88a5525e9268263141446f`.

Para clonar o projeto já trazendo o código do submódulo:

```bash
git clone --recurse-submodules https://github.com/js2038303-art/Bot.git
```

Se você já clonou sem os submódulos:

```bash
git submodule update --init --recursive
```

## Importante

A biblioteca antiga permanece neste repositório como legado nesta etapa, e foi preservada também na branch `backup/pocketoption-api-2026-11-30`.

**Esta migração não significa que o código esteja integrado à ChipaTrade BTC.** O BinaryOptionsTools V2 documenta suporte a plataformas como Pocket Option e ExpertOption; a compatibilidade com ChipaTrade precisa ser confirmada separadamente. Também não significa que credenciais ou tokens antigos da Pocket Option sejam válidos no projeto novo.

Consulte o README do submódulo para instalação, dependências Rust/Python, exemplos e requisitos de cada plataforma.
