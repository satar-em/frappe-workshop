"""Use the loopback Frappe API to verify one known follow-up, without printing data."""
import getpass
import http.client
import json
import sys


def get(method, token):
    conn = http.client.HTTPConnection("127.0.0.1", 8000, timeout=10)
    try:
        conn.request("GET", "/api/method/" + method, headers={
            "Host": "development.localhost:8000",
            "Authorization": "token " + token, "Accept": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            sys.exit(f"{method}: HTTP {response.status} (not a passing test)")
        return json.loads(response.read())["message"]
    finally:
        conn.close()


if __name__ == "__main__":
    key = getpass.getpass("Test API key: ")
    secret = getpass.getpass("Test API secret: ")
    token = key + ":" + secret
    expected = input("Expected user ID: ").strip()
    if not expected or get("frappe.auth.get_logged_user", token) != expected:
        sys.exit("Unexpected account")
    ref = input("Known follow-up ID: ").strip()
    mode = input("Expected present or absent? ").strip()
    if not ref or mode not in ("present", "absent"):
        sys.exit("Use a reference and present/absent")
    rows = get("order_lab.api.my_queue", token)
    if not isinstance(rows, list) or len(rows) > 20:
        sys.exit("Unexpected response")
    for row in rows:
        if set(row) != {"ref","order","due","bucket"}:
            sys.exit("Unexpected fields")
    observed = "present" if any(r["ref"] == ref for r in rows) else "absent"
    if observed != mode:
        sys.exit("FAIL: reference " + observed)
    print("PASS:", observed, "in", len(rows), "returned rows")
