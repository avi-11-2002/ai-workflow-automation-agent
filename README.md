# AI Workflow Automation Agent

An automation that reads customer emails and Google Form messages, uses an AI model to understand them, saves them in a Google Sheet, alerts me on Telegram when something is urgent, and sends a reply only after I approve it.

**Built with:** n8n, Python (Flask), Groq LLM API (function calling), Google Sheets, Gmail, Telegram

▶ **[https://github.com/user-attachments/assets/0651f0f5-f7e5-483a-84d1-23cf473d96b7](assets/demo.mp4)**

![Workflow canvas](assets/workflow_canvas.png)

## How it works

1. A customer **emails me** (subject contains "support") or **fills in my Google Form**.
2. n8n sends the message to a small Python program (`app.py`).
3. The AI model chooses which tools to use:
   - `log_record`: sets the topic, the priority and a short summary (always used)
   - `draft_reply`: writes a reply (not used for spam)
   - `send_alert`: raises an alert (only for high priority)
4. n8n saves a row in **Google Sheets** and sends urgent alerts to **Telegram**.
5. Telegram shows the draft reply with **Approve** and **Decline** buttons. **Gmail sends the reply only if I tap Approve.**

The AI only *chooses* what to do. n8n does the real actions, and I approve every reply.

```mermaid
flowchart LR
    A[Gmail or Google Form] --> B[Python + AI model]
    B --> C[Save row in Google Sheet]
    C --> D{High priority?}
    D -- yes --> E[Telegram alert]
    C --> F{Reply drafted?}
    F -- yes --> G[Telegram: Approve or Decline]
    G -- Approve --> H[Gmail sends the reply]
    G -- Decline --> I[Nothing is sent]
```

## Screenshots

| Alert and approval | Approved | Declined |
|---|---|---|
| ![Alert](assets/telegram_alert.png) | ![Approved](assets/request_approved.png) | ![Declined](assets/request_declined.png) |

## Project structure

```
ai-agent/
├── assets/                 video and screenshots
├── app.py                  Python program (AI call and tool loop)
├── workflow.json           main n8n workflow
├── error_workflow.json     n8n workflow that alerts me about failures
├── test_request.py         quick test for the Python program
├── requirements.txt
└── .env.example            copy to .env and add your key
```

## Setup

**You need:** Python 3.10+, Node.js, a free [Groq API key](https://console.groq.com), a Telegram account, a Google account and [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/).

**1. Python program**
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```
Paste your Groq key into `.env` before running `app.py`. On Mac/Linux use `source venv/bin/activate` and `cp`. In a second terminal, run `python test_request.py`. You should see `200`.

**2. Tunnel and n8n** (Telegram's buttons need a public address)
```powershell
cloudflared tunnel --url http://localhost:5678
```
Copy the `https://...trycloudflare.com` address, then in a third terminal:
```powershell
$env:WEBHOOK_URL="https://YOUR-ADDRESS.trycloudflare.com"
$env:N8N_EDITOR_BASE_URL="http://localhost:5678"
npx n8n
```
Open `http://localhost:5678` and create an account.

**3. Telegram bot:** create one with **@BotFather**, press **Start** on it, and get your chat id from `https://api.telegram.org/bot<TOKEN>/getUpdates`.

**4. Google:** enable the Gmail, Sheets and Drive APIs, create an OAuth client, and add your Gmail as a test user. Make a log sheet with these headers in row 1: `source, name, email, subject, intent, priority, summary, reply, alert`. Make a Google Form with the questions `Name`, `Email`, `Message` and link it to a response sheet.

**5. Import the workflows:** import `error_workflow.json` first and publish it, then import `workflow.json`. Choose your own credentials in each node, replace `YOUR_CHAT_ID`, pick your two sheets, and set **Error Workflow** to **Error Alerts** in the main workflow's settings. Then publish it.

**6. Try it:** submit the form with your own second email. After about a minute a row appears in the sheet and Telegram shows the draft reply.

## Error handling

- The Python program and the n8n nodes retry failed requests up to 3 or 4 times.
- If the AI service is rate-limited for too long, the program stops with a clear message.
- If any step fails, a second workflow sends me the error on Telegram.

## Limitations

- It runs only while my computer, the tunnel and n8n are on.
- Gmail and the form are checked about once a minute.
- Google test-mode logins expire after about 7 days.

## Troubleshooting

| Problem | Fix |
|---|---|
| `429 Too Many Requests` | Groq's free limit. Wait a few minutes |
| Telegram `chat not found` | Press **Start** on your bot and use the chat id from `getUpdates` |
| Approve button does not open | `WEBHOOK_URL` must be your current tunnel address. Restart n8n with it |
| `404` at `http://127.0.0.1:5000` | Normal. The only address is `POST /analyze` |


## Author

Github - [**Avinash**](https://github.com/avi-11-2002)
