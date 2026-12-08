## ✨ Features

*   🎫 **Ticket System:** Users can submit support requests (text or photo) via a structured FSM dialogue.
*   🛡️ **Admin Panel:** Admins receive new tickets instantly. They can reply directly to the user, close the ticket, or view all open requests using inline buttons.
*   🧠 **AI Assistant:** Integrated with **Groq API** (Llama 3). AI can chat with users directly or generate smart reply suggestions for the admin.
*   📊 **Google Sheets Integration:** Automatically logs every new support request into a Google Spreadsheet for easy CRM and analytics.
*   📧 **Email Notifications:** Sends an instant email alert to the admin when a new request is created (via SMTP).
*   🌤️ **Weather API:** Users can check the real-time weather in any city using the Open-Meteo API.
*   🗄️ **Database:** Uses **SQLite** (via `aiosqlite`) to persistently store user requests, statuses, and admin replies.

## 🛠️ Tech Stack 

*   **Framework:** Aiogram 3.x (Asynchronous)
*   **Database:** SQLite / `aiosqlite`
*   **AI:** Groq API (OpenAI compatible)
*   **External APIs:** Google Sheets API, Open-Meteo, SMTP (Gmail)
*   **Architecture:** Modular (Routers, Handlers, Keyboards, Services)

## 📸 Screenshots

<p align="center">
  <img src="screenshots/menu.jpg" width="280" />
  <img src="screenshots/chatting.jpg" width="280" />
</p>
<p align="center">
  <img src="screenshots/admin_panel.jpg" width="350" />
  <img src="screenshots/email.jpg" width="420" />
</p>
  
## 📂 Project Structure

```text
├── handlers/        # User and Admin routers (FSM logic)
├── keyboards/       # Inline keyboards and UI buttons
├── services/        # External APIs (AI, Weather, Email, Sheets)
├── database.py      # SQLite database queries
├── main.py          # Entry point
└── requirements.txt # Dependencies 
```

## 🚀 Installation & Setup

### 1. Clone the repository
```bash
git clone https://github.com/Codaris3/Telegram-support-bot.git
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Create a `.env` file in the root directory and add your secrets
```env
TOKEN=your_telegram_bot_token
ADMIN_ID=your_telegram_id
AI_API_KEY=your_groq_api_key
ADMIN_EMAIL=your_email@gmail.com
EMAIL_USER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
```

### 4. Run the bot
```bash
python main.py
```