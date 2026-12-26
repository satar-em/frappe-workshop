"""Read model IDs or probe a harmless tool call. No ERP data. Standard library only."""
from urllib.parse import urlsplit
import json, http.client, ssl, getpass, argparse, sys

def request(base, key, path, body=None):
    url = urlsplit(base.rstrip("/"))
    if (url.scheme not in ("http","https") or not url.hostname or url.username is not None
        or url.query or url.fragment or not url.path.endswith("/v1")):
        sys.exit("Supply a gateway base URL ending in /v1 without credentials or query string.")
    if url.scheme=="http" and url.hostname not in ("localhost","127.0.0.1","::1"):
        sys.exit("Use HTTPS outside loopback.")
    client = http.client.HTTPSConnection if url.scheme=="https" else http.client.HTTPConnection
    conn=client(url.hostname,url.port,timeout=60)
    try:
        headers={"Content-Type":"application/json","Accept":"application/json"}
        if key: headers["Authorization"]="Bearer "+key
        conn.request("POST" if body else "GET",url.path+path,
                     json.dumps(body) if body else None,headers)
        reply=conn.getresponse()
        if reply.status!=200: sys.exit("Gateway HTTP "+str(reply.status))
        return json.load(reply)
    finally: conn.close()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("base",help="For example, http://127.0.0.1:20128/v1")
    parser.add_argument("--tool",action="store_true",help="Send one synthetic model request; may incur cost.")
    a=parser.parse_args()
    key=getpass.getpass("Gateway API key (hidden): ")
    ids=[r["id"] for r in request(a.base,key,"/models")["data"]]
    if not a.tool:
        print(*ids,sep="\n")
        return
    model=input("Exact model ID: ").strip()
    if model not in ids:sys.exit("Model not in /models")
    tool={"name":"read_demo","description":"Read the synthetic demo. No data.",
          "parameters":{"type":"object","properties":{"code":{"type":"string"}},"required":["code"]}}
    data=request(a.base,key,"/chat/completions",{
        "model":model,"stream":False,
        "messages":[{"role":"user","content":"Use read_demo once with code LAB42. Do not reply with text."}],
        "tools":[{"type":"function","function":tool}],"tool_choice":"auto"})
    calls=data["choices"][0]["message"].get("tool_calls") or []
    if not calls:sys.exit("No structured tool call returned. Check model and routing.")
    if len(calls) != 1:sys.exit("Expected exactly one tool call.")
    fn=calls[0]["function"]
    args=fn["arguments"]
    if isinstance(args,str):args=json.loads(args)
    if fn["name"]!="read_demo" or args!={"code":"LAB42"}:
        sys.exit("Tool name or arguments did not match.")
    print("PASS: structured tool call received. No tool executed.")
if __name__=="__main__":
    try: main()
    except (OSError, ValueError, KeyError, IndexError, TypeError, http.client.HTTPException) as err:
        sys.exit("Check endpoint, connection and response format: "+type(err).__name__)
