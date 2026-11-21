import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

load_dotenv()

#what api we will use
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

# Загружаем учетные данные из JSON-файла
creds = Credentials.from_service_account_file(
    "google_creds.json", scopes=scope
)
client = gspread.authorize(creds)

# Открываем таблицу по названию и берем первый лист
# (Название должно точно совпадать с тем, что в Google Sheets)
SPREADSHEET_NAME = "Bot Requests Log"
sheet = client.open(SPREADSHEET_NAME).sheet1

async def log_requests_to_sheet(user_id: int, name: str, problem: str, request_id: int):
    """Adds a new line with request to Google sheets"""
    try:
        #Constructing the string to be added
        row = [request_id, user_id, name, problem, "open"]
        #Adding a row to the end of the sheet
        sheet.append_row(row)
        print(f"Successfully logged request #{request_id} to Google Sheets")
    except Exception as e:
        #In case something went wrong
        print(f"Google Sheet Error: {e}")
