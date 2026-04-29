"""
SOAP Stock Market Client (zeep)
================================
Run with:  python client.py   (server must be running first)

zeep fetches the WSDL, introspects every operation and type,
then gives you a Python proxy where calling a method triggers
the full XML serialization + HTTP POST under the hood.
"""

from zeep import Client

WSDL_URL = "http://localhost:8000/stock?wsdl"


def main():
    client = Client(WSDL_URL)

    # ── get_stock_price ────────────────────────────────────────────────
    print("=== get_stock_price ===")
    price = client.service.get_stock_price(symbol="AAPL")
    print(f"AAPL → ${price:.2f}\n")

    # ── get_stock_info ─────────────────────────────────────────────────
    print("=== get_stock_info ===")
    info = client.service.get_stock_info(symbol="TSLA")
    print(f"Symbol : {info.symbol}")
    print(f"Name   : {info.name}")
    print(f"Price  : ${info.price:.2f}")
    print(f"Volume : {info.volume:,} shares\n")

    # ── list_stocks ────────────────────────────────────────────────────
    print("=== list_stocks ===")
    stocks = client.service.list_stocks()
    print(f"{'Symbol':<8} {'Name':<26} {'Price':>10}  {'Volume':>15}")
    print("-" * 65)
    for s in stocks:
        print(f"{s.symbol:<8} {s.name:<26} ${s.price:>9.2f}  {s.volume:>14,}")


if __name__ == "__main__":
    main()
