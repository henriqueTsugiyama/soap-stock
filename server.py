"""
SOAP Stock Market Server (Flask + lxml, no spyne)
==================================================
Run with:  python server.py
WSDL at:   http://localhost:8000/stock?wsdl

Instead of a framework generating the XML for us, we parse and build
SOAP envelopes by hand with lxml. This makes the protocol transparent.

Flow for every request:
  1. Parse the XML envelope from the POST body
  2. Find the operation element inside <Body>
  3. Dispatch to the matching handler function
  4. Wrap the result in a SOAP response envelope and return it
"""

import os
from flask import Flask, Response, request
from lxml import etree

# XML namespaces we'll encounter in every SOAP message
SOAP_NS = "http://schemas.xmlsoap.org/soap/envelope/"
TNS     = "stock.market"

STOCKS = {
    "AAPL": {"name": "Apple Inc.",       "price": 189.50, "volume": 52_000_000},
    "GOOG": {"name": "Alphabet Inc.",    "price": 141.80, "volume": 23_000_000},
    "TSLA": {"name": "Tesla Inc.",       "price": 248.42, "volume": 98_000_000},
    "MSFT": {"name": "Microsoft Corp.",  "price": 415.20, "volume": 31_000_000},
    "AMZN": {"name": "Amazon.com Inc.",  "price": 186.95, "volume": 45_000_000},
}

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Helpers for building SOAP envelopes
# ---------------------------------------------------------------------------

def soap_response(body_xml: str, status: int = 200) -> Response:
    """Wrap arbitrary XML in a SOAP envelope and return a Flask Response."""
    envelope = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"'
        '               xmlns:tns="stock.market">'
        "  <soap:Body>"
        f"    {body_xml}"
        "  </soap:Body>"
        "</soap:Envelope>"
    )
    return Response(envelope, status=status, content_type="text/xml; charset=utf-8")


def soap_fault(message: str) -> Response:
    """Return a SOAP Fault — the protocol's equivalent of an error response."""
    body = (
        "<soap:Fault>"
        "  <faultcode>Client</faultcode>"
        f" <faultstring>{message}</faultstring>"
        "</soap:Fault>"
    )
    return soap_response(body, status=500)


# ---------------------------------------------------------------------------
# Operation handlers — one function per WSDL operation
# ---------------------------------------------------------------------------

def handle_get_stock_price(op_el: etree._Element) -> Response:
    symbol = op_el.findtext(f"{{{TNS}}}symbol", "").upper()
    stock  = STOCKS.get(symbol)
    if not stock:
        return soap_fault(f"Unknown symbol: {symbol}")
    return soap_response(
        f"<tns:get_stock_price_response>"
        f"  <tns:price>{stock['price']}</tns:price>"
        f"</tns:get_stock_price_response>"
    )


def handle_get_stock_info(op_el: etree._Element) -> Response:
    symbol = op_el.findtext(f"{{{TNS}}}symbol", "").upper()
    stock  = STOCKS.get(symbol)
    if not stock:
        return soap_fault(f"Unknown symbol: {symbol}")
    return soap_response(
        f"<tns:get_stock_info_response>"
        f"  <tns:stock>"
        f"    <tns:symbol>{symbol}</tns:symbol>"
        f"    <tns:name>{stock['name']}</tns:name>"
        f"    <tns:price>{stock['price']}</tns:price>"
        f"    <tns:volume>{stock['volume']}</tns:volume>"
        f"  </tns:stock>"
        f"</tns:get_stock_info_response>"
    )


def handle_list_stocks(_op_el: etree._Element) -> Response:
    items = "".join(
        f"<tns:stocks>"
        f"  <tns:symbol>{sym}</tns:symbol>"
        f"  <tns:name>{d['name']}</tns:name>"
        f"  <tns:price>{d['price']}</tns:price>"
        f"  <tns:volume>{d['volume']}</tns:volume>"
        f"</tns:stocks>"
        for sym, d in STOCKS.items()
    )
    return soap_response(f"<tns:list_stocks_response>{items}</tns:list_stocks_response>")


# Map WSDL element names → handler functions
DISPATCH = {
    "get_stock_price_request": handle_get_stock_price,
    "get_stock_info_request":  handle_get_stock_info,
    "list_stocks_request":     handle_list_stocks,
}

# ---------------------------------------------------------------------------
# Flask routes
# ---------------------------------------------------------------------------

@app.route("/stock", methods=["GET"])
def serve_wsdl():
    """Serve the WSDL contract so clients know what operations exist."""
    wsdl_path = os.path.join(os.path.dirname(__file__), "wsdl.xml")
    with open(wsdl_path) as f:
        return Response(f.read(), content_type="text/xml; charset=utf-8")


@app.route("/stock", methods=["POST"])
def handle_soap():
    """Receive a SOAP envelope, dispatch to the right handler, return a response."""
    try:
        root = etree.fromstring(request.data)
    except etree.XMLSyntaxError as e:
        return soap_fault(f"Malformed XML: {e}")

    body = root.find(f"{{{SOAP_NS}}}Body")
    if body is None or len(body) == 0:
        return soap_fault("Missing or empty SOAP Body")

    # The first child of <Body> identifies the operation being called
    operation_el   = body[0]
    operation_name = etree.QName(operation_el).localname   # strip namespace

    handler = DISPATCH.get(operation_name)
    if handler is None:
        return soap_fault(f"Unknown operation: {operation_name}")

    return handler(operation_el)


if __name__ == "__main__":
    print("Stock Market SOAP server on http://localhost:8000")
    print("WSDL: http://localhost:8000/stock?wsdl")
    app.run(host="0.0.0.0", port=8000, debug=False)
