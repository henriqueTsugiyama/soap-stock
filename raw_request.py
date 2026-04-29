"""
Raw SOAP Request Demo
======================
Run with:  python raw_request.py   (server must be running)

Sends a hand-crafted XML envelope using plain requests.post — no zeep.
This is exactly what travels over the wire, byte for byte.

SOAP envelope anatomy:
  <soap:Envelope>        ← outer wrapper, always required
    <soap:Header>        ← optional: auth tokens, tracing ids, etc.
    <soap:Body>          ← the actual call
      <tns:get_stock_price_request>   ← operation + its arguments
        <tns:symbol>AAPL</tns:symbol>
      </tns:get_stock_price_request>
    </soap:Body>
  </soap:Envelope>
"""

import xml.dom.minidom
import requests

SERVER = "http://localhost:8000/stock"

ENVELOPE = """<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope
    xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"
    xmlns:tns="stock.market">
  <soap:Body>
    <tns:get_stock_price_request>
      <tns:symbol>AAPL</tns:symbol>
    </tns:get_stock_price_request>
  </soap:Body>
</soap:Envelope>"""


def pretty(xml_string: str) -> str:
    return xml.dom.minidom.parseString(xml_string).toprettyxml(indent="  ")


def main():
    print("━" * 60)
    print("REQUEST  (what the client sends — always a POST)")
    print("━" * 60)
    print(ENVELOPE)

    response = requests.post(
        SERVER,
        data=ENVELOPE.encode("utf-8"),
        headers={"Content-Type": "text/xml; charset=utf-8"},
    )

    print("━" * 60)
    print(f"RESPONSE  (HTTP {response.status_code})")
    print("━" * 60)
    print(pretty(response.text))

    print("━" * 60)
    print("REST equivalent:  GET /stocks/AAPL/price  →  189.5")
    print()
    print("Key difference: in SOAP the operation name lives inside")
    print("the XML body, not the URL. Every call hits the same endpoint.")
    print("━" * 60)


if __name__ == "__main__":
    main()
