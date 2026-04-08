import os
from dotenv import load_dotenv


load_dotenv()

DB_NAME = os.getenv('DB_NAME', 'hh_vacancies')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', '324012')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')

HH_API_URL = "https://api.hh.ru"
HH_EMPLOYER_URL = f"{HH_API_URL}/employers"
HH_VACANCIES_URL = f"{HH_API_URL}/vacancies"


COMPANY_IDS = [
    '1740',    # Яндекс
    '15478',   # VK
    '78638',   # Тинькофф
    '3529',    # Сбер
    '4181',    # ВТБ
    '3776',    # МТС
    '39305',   # Газпром нефть
    '80',      # Альфа-Банк
    '2180',    # Ozon
    '87021',   # Wildberries

]

HH_PARAMS = {
    'per_page': 100,
    'area': 1,
    'only_with_salary': True
}
