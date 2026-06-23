# 📸 Instagram Chatbot for E-commerce

> A Python Flask chatbot that auto-replies to Instagram Direct Messages and Comments using the Meta Instagram Graph API.  
> Supports Arabic, Egyptian Arabic, includes 10 pre-built e-commerce Q&A responses, and works **without real Instagram credentials** via a browser simulator.

---

## 🌟 Project Overview

This is a **portfolio-ready**, beginner-friendly Instagram AI chatbot built for e-commerce stores. It uses simple NLP-based smart replies using keyword and similarity matching — no heavy AI models required.

The chatbot can:
- Auto-reply to Instagram **Direct Messages (DMs)**
- Auto-reply to Instagram **comments on posts**
- Work **entirely in a browser simulator** without any Instagram account
- Log every conversation to local `.log` files
- Display a **real-time dashboard** of all interactions

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 Smart NLP replies | Keyword matching + difflib similarity (built-in Python only) |
| 🇪🇬 Arabic support | Full Arabic + Egyptian Arabic dialect support |
| 💬 DM auto-reply | Handles Instagram Direct Messages via webhook |
| 🗨️ Comment auto-reply | Handles Instagram post comments via webhook |
| 📊 Dashboard | View all conversations and webhook events |
| 🖥️ Browser simulator | Test chatbot without real Instagram account |
| 📝 JSONL logging | All interactions saved to local log files |
| 🔒 No database | Simple file-based storage, no DB setup needed |
| 📦 10 Q&A responses | Pre-built Arabic e-commerce responses |
| 🚀 Optional auto-post | Demo endpoint for Instagram content publishing |

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Web framework | Python Flask |
| HTTP requests | `requests` library |
| NLP matching | Built-in Python: `difflib`, `re` |
| Environment config | `python-dotenv` |
| Production server | `gunicorn` |
| Instagram API | Meta Instagram Graph API |
| Frontend | HTML5 + Vanilla CSS + Vanilla JS |
| Storage | Local JSONL log files |

**No spaCy. No NLTK. No unofficial scrapers. No private APIs.**

---

## 📁 Project Structure

```
instagram-ai-ecommerce-bot/
│
├── app.py                        # Main Flask application (routes, logging)
├── instagram_api.py              # Meta Graph API wrapper (DMs, comments, publishing)
├── responses.py                  # Pre-built Arabic Q&A and greetings
├── ai.py                         # NLP engine (normalize, match, reply)
├── config.py                     # Load environment variables from .env
├── tests.py                      # Simple test suite (plain Python asserts)
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── .env.example                  # Environment variable template
├── .gitignore                    # Git ignore rules
│
├── data/
│   ├── instagram_conversations.log  # All chat interactions (JSONL)
│   └── instagram_events.log         # Raw webhook payloads (JSONL)
│
├── templates/
│   ├── dashboard.html            # Admin dashboard page
│   └── simulator.html            # Browser chat simulator
│
└── static/
    └── style.css                 # Modern Instagram-inspired dark-mode CSS
```

---

## ⚙️ Installation

### 1. Clone or download the project

```bash
cd instagram-ai-ecommerce-bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` with your preferred text editor and fill in your values (see Environment Variables section below).

---

## 🔐 Environment Variables

| Variable | Description | Required |
|---|---|---|
| `SECRET_KEY` | Flask session secret key | Yes |
| `VERIFY_TOKEN` | Token for Instagram webhook verification | Yes |
| `GRAPH_API_VERSION` | Meta Graph API version (e.g. `v23.0`) | Yes |
| `META_APP_ID` | Your Meta Developer App ID | For real Instagram |
| `META_APP_SECRET` | Your Meta Developer App Secret | For real Instagram |
| `INSTAGRAM_ACCOUNT_ID` | Your Instagram Professional Account ID | For real Instagram |
| `PAGE_ID` | Your connected Facebook Page ID | For real Instagram |
| `ACCESS_TOKEN` | Your long-lived Page Access Token | For real Instagram |

> **Simulator works without any Instagram credentials.**  
> Only set `ACCESS_TOKEN` etc. when you're ready to connect real Instagram.

---

## 🚀 How to Run Locally

```bash
python app.py
```

The app will start and print:
```
============================================================
  Instagram AI E-commerce Chatbot
============================================================
  Dashboard : http://127.0.0.1:5000/dashboard
  Simulator : http://127.0.0.1:5000/simulator
  Webhook   : http://127.0.0.1:5000/webhook
============================================================
```

---

## 🖥️ How to Test Using the Simulator

1. Open your browser: **http://127.0.0.1:5000/simulator**
2. Type any message in Arabic or English
3. Choose source type: **DM** or **Comment**
4. Click **Send** or press **Enter**
5. The bot replies instantly using the NLP engine

### Quick test messages:
| Message | Expected Reply |
|---|---|
| `مرحباً` | أهلاً بك! كيف يمكنني مساعدتك اليوم؟ |
| `ما هو السعر؟` | السعر يبدأ من 300 دولار |
| `بكام المنتج؟` | السعر يبدأ من 300 دولار (keyword match) |
| `كم مدة التوصيل؟` | 3–5 أيام |
| `هل يوجد ضمان؟` | نعم، يوجد ضمان 30 يوم |
| `كيف يمكنني الدفع؟` | يمكنك الدفع عبر PayPal أو Transfer أو فوري |

---

## 🧪 How to Run Tests

```bash
python tests.py
```

Expected output:
```
============================================================
  Instagram AI Chatbot - Test Suite
============================================================

✅ PASS | Arabic greeting 'مرحباً' should return welcome message
✅ PASS | Thank you 'شكراً' should return thanks reply
✅ PASS | Price question should return price answer
✅ PASS | Delivery time question should return delivery answer
✅ PASS | Unknown question in English should return fallback
✅ PASS | Egyptian Arabic price question 'بكام المنتج؟' should return price answer
✅ PASS | Egyptian Arabic delivery question 'الشحن بياخد كام يوم؟' should return delivery answer
...

============================================================
  Results: 11/11 tests passed
  🎉 All tests passed!
============================================================
```

---

## 📡 How Instagram Webhook Works

When connected to real Instagram:

```
Instagram User
     │
     │ Sends DM or Comment
     ▼
Instagram/Meta Servers
     │
     │ POST /webhook  (your server)
     ▼
app.py → parse payload → get_bot_reply() → instagram_api.py → send reply
     │
     ▼
data/instagram_conversations.log (logged)
```

### Webhook Verification (one-time setup)
Meta sends a `GET /webhook` request with:
- `hub.mode = "subscribe"`
- `hub.challenge = some_random_number`
- `hub.verify_token = your_VERIFY_TOKEN`

Your app responds with the challenge value to confirm ownership.

---

## 🔧 How to Configure Meta Instagram API

### Step 1: Create a Meta Developer Account
1. Go to [developers.facebook.com](https://developers.facebook.com)
2. Create a developer account
3. Create a new **App** (type: Business)

### Step 2: Add Instagram Product
1. In your app dashboard → **Add Product**
2. Select **Instagram** (Instagram API with Instagram Login or Instagram Platform)
3. Follow the setup wizard

### Step 3: Connect Instagram Professional Account
1. Use an **Instagram Professional account** (Business or Creator)
2. Connect it to a **Facebook Page** if required by your chosen flow
3. Grant the required permissions

### Step 4: Get Your Credentials
- `INSTAGRAM_ACCOUNT_ID`: Found in Instagram API settings
- `PAGE_ID`: Your Facebook Page's numeric ID
- `ACCESS_TOKEN`: Generate a long-lived access token in Graph API Explorer

### Step 5: Configure Permissions
For production use, you'll need Meta App Review for:
- `instagram_manage_messages` (for DMs)
- `instagram_manage_comments` (for comments)
- `instagram_content_publish` (for auto-post)

---

## 🌍 How to Expose Flask Using ngrok (for webhook testing)

1. Install ngrok: https://ngrok.com/download
2. Run your Flask app: `python app.py`
3. In another terminal:
   ```bash
   ngrok http 5000
   ```
4. Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
5. Use this as your webhook URL in Meta Developer Dashboard

---

## 🔗 How to Connect Webhook in Meta Developer Dashboard

1. Go to your Meta App → **Webhooks**
2. Click **Add Callback URL**
3. Enter: `https://your-ngrok-url.ngrok.io/webhook`
4. Enter your `VERIFY_TOKEN` (same as in your `.env`)
5. Click **Verify and Save**
6. Subscribe to:
   - `messages` (for DMs)
   - `comments` (for post comments)

---

## 📮 Example Interactions

### Direct Message Example:
```
User:    مرحباً، ما هو السعر؟
Bot:     أهلاً بك! كيف يمكنني مساعدتك اليوم؟

User:    ما هو السعر؟
Bot:     السعر يبدأ من 300 دولار
```

### Egyptian Arabic Example:
```
User:    بكام المنتج ده؟
Bot:     السعر يبدأ من 300 دولار

User:    الشحن بياخد كام يوم؟
Bot:     3–5 أيام
```

### Fallback Example:
```
User:    أريد أن أعرف عن...؟
Bot:     عذراً، لم أفهم سؤالك. هل تريد التحدث مع موظف؟ (رقم الموظف: 0123456789)
```

---

## 📸 Optional Auto-Post Feature

This feature lets you publish posts to Instagram via the API.

> ⚠️ Requires valid `ACCESS_TOKEN`, `INSTAGRAM_ACCOUNT_ID`, and a publicly accessible image URL.

### Usage:
```bash
curl -X POST http://127.0.0.1:5000/auto-post-demo \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://your-image-url.com/photo.jpg", "caption": "مرحباً بكم في متجرنا!"}'
```

### Success Response:
```json
{
  "ok": true,
  "creation_id": "17890...",
  "publish_data": {"id": "12345..."}
}
```

### Without credentials:
```json
{
  "ok": false,
  "error": "ACCESS_TOKEN is not set. Please configure your .env file with real Meta credentials."
}
```

---

## 🚀 Deployment on Render

1. Push your code to GitHub (make sure `.env` is in `.gitignore`)
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repository
4. Set **Build Command**: `pip install -r requirements.txt`
5. Set **Start Command**: `gunicorn app:app`
6. Add Environment Variables in the Render dashboard (copy from `.env.example`)
7. Deploy!

Your webhook URL will be: `https://your-app.onrender.com/webhook`

---

## 🔮 Future Improvements

- [ ] GPT-4 or Gemini API integration for smarter replies
- [ ] PostgreSQL or MongoDB for persistent conversation storage
- [ ] Multi-language support (English + Arabic auto-detect)
- [ ] Sentiment analysis for unhappy customers
- [ ] Human handoff mode (flag conversations for human agents)
- [ ] Product catalog integration
- [ ] Order tracking integration
- [ ] Admin authentication for dashboard
- [ ] Real-time WebSocket updates for dashboard

---

## 📁 NLP Approach

This project uses **simple NLP-based smart replies** using:

1. **Arabic text normalization** — normalizes letter variants (أإآ→ا, ة→ه, ى→ي)
2. **Exact matching** — direct comparison after normalization
3. **Keyword matching** — detects topic keywords (e.g., "بكام" → price topic)
4. **Similarity matching** — `difflib.get_close_matches()` for typo/paraphrase tolerance

> **Important**: This is not a machine learning model and does not claim guaranteed accuracy. It uses deterministic keyword and similarity matching designed for common e-commerce questions in Arabic.

---

## 💼 Portfolio Description

> **Instagram AI E-commerce Chatbot** — A Python Flask application that integrates with the Meta Instagram Graph API to automatically reply to Instagram Direct Messages and comments for e-commerce businesses. Features Arabic/Egyptian Arabic NLP using built-in Python tools (difflib, regex), a browser-based simulator for testing without API credentials, a real-time admin dashboard, and JSONL conversation logging. Built without external NLP libraries or unofficial Instagram scrapers.

**Tech**: Python · Flask · Meta Graph API · Arabic NLP · HTML/CSS/JS

---

## ⚠️ Important Notes

- ✅ **Simulator works without any Instagram credentials** — start testing immediately
- ⚠️ **Real Instagram DMs/comments require** Meta App permissions, webhook setup, and a Professional account
- ⚠️ **Auto-post requires** `instagram_content_publish` permission and a public image URL
- ❌ **This project does NOT scrape Instagram**
- ❌ **This project does NOT use private/unofficial APIs**
- 📋 **This is a portfolio-ready MVP**, not a fully approved production Meta app

---

## 📄 License

MIT License — free for personal and commercial use.

---

*Built with ❤️ using Python Flask + Meta Instagram Graph API*
