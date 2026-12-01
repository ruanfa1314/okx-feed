# 欧易 API 免费中转（部署到 Render）

这台机所在网络对 `www.okx.com` 是 **DNS 空路由(169.254.0.2) + IP 级封锁**（裸 TCP 80/443/8080/8443 全被 RST），
但 **`*.onrender.com` 从这台机实测可达**（1.2s 拿到 200）。Render 的服务器在海外，能正常连欧易。
所以：把这三行代码部署到 Render 免费档，就等于白嫖一个海外出口。

## 文件

- [app.py](app.py) —— 通用透传：`/api/v5/<任意路径>` → `https://www.okx.com/api/v5/<任意路径>`，
  转发 method / query / body / 请求头（含 `OKX-ACCESS-*`），过滤逐跳头。
  欧易签名只签 `timestamp + method + requestPath + body`，**不含 Host**，所以透传后私有接口照样能签验。
- [requirements.txt](requirements.txt) —— flask + requests + gunicorn
- [render.yaml](render.yaml) —— Render 免费档配置（Blueprint，一键建服务）

## 部署（5 分钟，全程免费）

1. 注册 https://render.com —— 用 GitHub 账号登录即可，免费档不需要信用卡
2. 在 GitHub 建一个私有仓库，把这三个文件推上去
3. Render 控制台 → **New → Web Service** → 选这个仓库 → 它会自动读 `render.yaml`（Blueprint）→ Create
4. 部署完拿到 URL，形如 `https://okx-relay-xxxx.onrender.com`
5. 浏览器打开 `https://<你的域名>/` 应返回 `{"ok":true,"upstream":[{"ts":"..."}]}`

## 接回机器人

把 URL 告诉 YG 的助手即可，改动是：

```json
"exchange": {
  "id": "okx",
  "data_source": "okx",
  "relay_base": "https://<你的域名>"
}
```

机器人里加 3 行（`make_exchange` 里，`okx` 且填了 `relay_base` 时执行）：

```python
if sid == "okx" and ec.get("relay_base"):
    base = str(ec["relay_base"]).rstrip("/") + "/api/v5"
    ex.urls["api"]["rest"] = base          # ccxt 4.5: urls["api"]["rest"] 是字符串
    ex.headers["x-simulated-trading"] = "1"
```

## 免费档的限制（都可控）

- **闲置 15 分钟会休眠**，下次第一请求冷启动 30–60 秒 → 机器人是 1d 周期，一天只在收盘时刻前后调用几次，
  冷启动只影响第一次；我在调用侧加退避重试即可。
- 免费实例 **750 实例·月/小时**，一天几次调用远远用不完。
- 想避免休眠：每天用 curl 打一次 `/`（可以塞进 Windows 计划任务，我帮你建）。

## 验收

部署完跑：

```powershell
& 'C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' `
  '_tools\okx_verify.py' 'https://<你的域名>'
```

出 `PASS 6/6` 就说明欧易链路通了。
