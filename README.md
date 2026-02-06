# TRX 能量對換 Telegram Bot 展示頁

這個專案提供一個單頁式的展示網站，用於介紹 Telegram 上的 TRX 能量對換 Bot，包括功能亮點、使用流程、常用指令與安全提醒。

## Bot 後端

`bot/` 內提供一個 `python-telegram-bot` 範例，用於模擬 TRX 能量對換流程。

### 本地啟動（Polling）

1. 安裝依賴：
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. 設定環境變數：
   ```bash
   export TELEGRAM_BOT_TOKEN=你的機器人 Token
   ```
3. 啟動機器人：
   ```bash
   python bot/main.py
   ```

### Webhook 部署（可選）

1. 設定環境變數：
   ```bash
   export TELEGRAM_BOT_TOKEN=你的機器人 Token
   export TELEGRAM_WEBHOOK_URL=https://your-domain.com
   export WEBHOOK_LISTEN=0.0.0.0
   export WEBHOOK_PORT=8080
   ```
2. 啟動 webhook 模式：
   ```bash
   python bot/webhook.py
   ```

#### 反向代理建議（Nginx）

```
location / {
    proxy_pass http://127.0.0.1:8080;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}
```

### systemd 範例

```
[Unit]
Description=TRX Energy Bot
After=network.target

[Service]
Type=simple
WorkingDirectory=/path/to/repo
ExecStart=/path/to/repo/.venv/bin/python bot/main.py
Environment=TELEGRAM_BOT_TOKEN=你的機器人 Token
Restart=always

[Install]
WantedBy=multi-user.target
```

## 部署方式

### GitHub Pages
1. 將此專案推送至 GitHub
2. 在 Settings → Pages 中選擇 `main` 分支與 `/` 目錄
3. 開啟生成的網址即可瀏覽

### Vercel
1. 登入 https://vercel.com 並導入此專案
2. Build Command 保持空白，Output Directory 設為 `.`
3. Deploy 後即可取得公開網址
