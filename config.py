import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_CLIENT_ID = os.environ["GOOGLE_CLIENT_ID"]
GOOGLE_CLIENT_SECRET = os.environ["GOOGLE_CLIENT_SECRET"]
GOOGLE_REFRESH_TOKEN = os.environ["GOOGLE_REFRESH_TOKEN"]

SHEET1_ID = os.environ["SHEET1_ID"]
SHEET2_ID = os.environ["SHEET2_ID"]

SHEET1_TAB = "Lên dàn ý + viết"
SHEET2_CHECKLIST_TAB = "BTVN 1"
OUTPUT_TAB = "Kết quả Check"
