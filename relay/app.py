from flask import Flask, request, Response
import requests

# 通用欧易 API 透传中转：把 /api/v5/... 原样转发到 https://www.okx.com/api/v5/...
# 欧易签名只签 timestamp + method + requestPath + body，不含 Host，所以透传后私有接口照样能签验。
app = Flask(__name__)
UPSTREAM = "https://www.okx.com"
HOP = {"Connection", "Keep-Alive", "Transfer-Encoding", "Content-Length", "Host",
       "Accept-Encoding", "X-Forwarded-For", "X-Forwarded-Proto", "X-Real-IP"}

def forward(path):
    url = UPSTREAM + path
    if request.query_string:
        url += "?" + request.query_string.decode()
    hdrs = {k: v for k, v in request.headers.items() if k not in HOP}
    hdrs.setdefault("x-simulated-trading", "1")          # 模拟盘；要实盘把这行删掉
    body = request.get_data()
    try:
        r = requests.request(request.method, url, headers=hdrs, data=body or None, timeout=15)
    except Exception as e:
        return Response('{"code":"-1","msg":"%s"}' % str(e).replace('"', "'"), 502,
                        {"Content-Type": "application/json"})
    out = Response(r.content, r.status_code, {"Content-Type": r.headers.get(
        "Content-Type", "application/json")})
    for k, v in r.headers.items():
        if k not in HOP:
            out.headers[k] = v
    return out

@app.route("/")
def health():
    try:
        r = requests.get(UPSTREAM + "/api/v5/public/time", timeout=12)
        return {"ok": True, "upstream": r.json().get("data")}
    except Exception as e:
        return {"ok": False, "err": str(e)}, 502

# 任意深度都接：/api/v5/... 以及欧易其它公开路径
@app.route("/api/v5/<path:sub>", methods=["GET", "POST", "PUT", "DELETE"])
def v5(sub):
    return forward("/api/v5/" + sub)

@app.route("/business/<path:sub>", methods=["GET"])
def biz(sub):
    return forward("/business/" + sub)

@app.route("/public/<path:sub>", methods=["GET"])
def pub(sub):
    return forward("/public/" + sub)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
