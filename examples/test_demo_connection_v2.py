#!/usr/bin/env python3
"""Read-only Pocket Option DEMO connection check for BinaryOptionsTools V2.

The script refuses to connect unless POCKET_OPTION_SSID_DEMO contains an SSID
whose auth payload explicitly has isDemo=1. It never reads a REAL SSID.
By default it checks connection, demo account balance and recent candles.
A demo-only order can be requested explicitly with both safety flags.
"""

import argparse
import asyncio
import json
import os
import sys


def parse_demo_ssid(value: str) -> dict:
    if not value or not value.startswith("42["):
        raise ValueError(
            "POCKET_OPTION_SSID_DEMO ausente ou em formato inválido. "
            "Configure a sessão DEMO localmente; não cole o SSID no chat."
        )

    try:
        payload = json.loads(value[2:])
    except json.JSONDecodeError as exc:
        raise ValueError("O SSID DEMO não contém JSON válido.") from exc

    if (
        not isinstance(payload, list)
        or len(payload) < 2
        or not isinstance(payload[1], dict)
    ):
        raise ValueError("Estrutura de autenticação do SSID inválida.")

    auth = payload[1]
    if auth.get("isDemo") != 1:
        raise ValueError(
            "BLOQUEADO: o SSID não declara isDemo=1. "
            "Nenhuma conexão foi iniciada."
        )
    return auth


async def run(args: argparse.Namespace) -> int:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass

    ssid = os.getenv("POCKET_OPTION_SSID_DEMO", "").strip()
    parse_demo_ssid(ssid)

    if args.place_demo_order and not args.confirm_demo_order:
        raise ValueError(
            "Para enviar uma ordem DEMO, informe também "
            "--confirm-demo-order. Nenhuma ordem foi enviada."
        )
    if args.amount <= 0:
        raise ValueError("--amount precisa ser maior que zero.")

    from BinaryOptionsToolsV2.pocketoption import PocketOptionAsync

    client = PocketOptionAsync(ssid=ssid)
    try:
        print("Conectando exclusivamente à conta DEMO...")
        await client.wait_for_assets(timeout=args.timeout)

        if not client.is_demo():
            raise RuntimeError(
                "BLOQUEADO: a biblioteca não confirmou uma conta DEMO."
            )
        if not client.is_connected():
            raise RuntimeError("A conexão com a Pocket Option não está ativa.")

        balance = await client.balance()
        if balance < 0:
            raise RuntimeError(
                "Conectou, mas o servidor não forneceu o saldo DEMO."
            )

        candles = await client.candles(args.asset, args.period, count=5)
        if not candles:
            raise RuntimeError(
                f"A conexão está ativa, mas não retornou candles para {args.asset}."
            )

        last = candles[-1]
        print("CONEXÃO DEMO CONFIRMADA")
        print(f"Saldo virtual: {balance}")
        print(f"Ativo: {args.asset} | período: {args.period}s")
        print(
            "Último candle: "
            f"O={last['open']} H={last['high']} "
            f"L={last['low']} C={last['close']}"
        )

        if args.place_demo_order:
            print("Enviando ordem SOMENTE na conta DEMO...")
            trade_id, _trade = await client.buy(
                args.asset, args.amount, args.duration
            )
            result = await client.check_win(
                trade_id, timeout_seconds=args.duration + 30
            )
            print(f"Ordem DEMO encerrada: {result.result}")
            print(f"Resultado virtual: {result.profit}")

        else:
            print("Teste somente de leitura concluído; nenhuma ordem foi enviada.")
        return 0
    finally:
        await client.shutdown()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Teste de conexão real com a conta DEMO da Pocket Option."
    )
    parser.add_argument("--asset", default="EURUSD_otc")
    parser.add_argument("--period", type=int, default=60)
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--place-demo-order", action="store_true")
    parser.add_argument("--confirm-demo-order", action="store_true")
    parser.add_argument("--amount", type=float, default=1.0)
    parser.add_argument("--duration", type=int, default=60)
    args = parser.parse_args()

    try:
        return asyncio.run(run(args))
    except KeyboardInterrupt:
        print("\nTeste interrompido pelo usuário.")
        return 130
    except Exception as exc:
        print(f"FALHA NO TESTE DEMO: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
