import requests
from typing import Dict, List, Optional, Any
import time
from config import HH_EMPLOYER_URL, HH_VACANCIES_URL, HH_PARAMS


def clean_text(text: Optional[Any]) -> Optional[str]:
    """ Очищает текст от некорректных UTF-8 символов и обрезает до безопасной длины """
    if text is None:
        return None

    try:
        if not isinstance(text, str):
            text = str(text)

        if not text:
            return text

        if isinstance(text, bytes):
            try:
                text = text.decode('utf-8')
            except UnicodeDecodeError:
                text = text.decode('utf-8', errors='replace')

        cleaned = text.encode('utf-8', errors='ignore').decode('utf-8')
 
        import re
        cleaned = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', cleaned)
        if len(cleaned) > 500:
            cleaned = cleaned[:500]
            while cleaned and (0xD800 <= ord(cleaned[-1]) <= 0xDFFF):
                cleaned = cleaned[:-1]

        return cleaned

    except Exception as e:
        print(f"Предупреждение: ошибка при очистке текста: {e}")
        return ""


class HHAPI:
    """ Класс для работы с API HeadHunter"""

    def __init__(self) -> None:
        """ Инициализация класса для работы с API hh.ru """
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'HH-API-Client/1.0',
            'Accept': 'application/json'
        })

    def get_employer_info(self, employer_id: str) -> Optional[Dict[str, Any]]:
        """ Получает информацию о компании по её ID """
        try:
            response = self.session.get(f"{HH_EMPLOYER_URL}/{employer_id}")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Ошибка при получении информации о компании {employer_id}: {e}")
            return None

    def get_employer_vacancies(self, employer_id: str) -> List[Dict[str, Any]]:
        """ Получает список вакансий компании """
        vacancies = []
        page = 0
        pages = 1

        while page < pages:
            params = HH_PARAMS.copy()
            params['page'] = page
            params['employer_id'] = employer_id

            try:
                response = self.session.get(HH_VACANCIES_URL, params=params)
                response.raise_for_status()
                data = response.json()

                vacancies.extend(data.get('items', []))
                pages = data.get('pages', 1)
                page += 1

                time.sleep(0.1)

            except requests.RequestException as e:
                print(f"Ошибка при получении вакансий компании {employer_id}: {e}")
                break

        return vacancies

    def get_all_employers_data(self, employer_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """ Получает данные о всех компаниях и их вакансиях """
        employers_data = {}

        for employer_id in employer_ids:
            print(f"Получение данных компании {employer_id}...")

            employer_info = self.get_employer_info(employer_id)
            if not employer_info:
                continue

            vacancies = self.get_employer_vacancies(employer_id)

            employers_data[employer_id] = {
                'employer': employer_info,
                'vacancies': vacancies
            }

            print(f"  Найдено вакансий: {len(vacancies)}")
            time.sleep(0.5)

        return employers_data


def format_employer_data(employer_data: Dict[str, Any]) -> Dict[str, Any]:
    """ Форматирует данные компании для сохранения в БД """
    description = employer_data.get('description')
    if description:
        description = clean_text(description)

    return {
        'employer_id': employer_data.get('id'),
        'name': clean_text(employer_data.get('name')),
        'url': employer_data.get('alternate_url'),
        'description': description,
        'area': clean_text(employer_data.get('area', {}).get('name') if employer_data.get('area') else None)
    }


def format_vacancy_data(vacancy_data: Dict[str, Any], employer_id: str) -> Dict[str, Any]:
    """ Форматирует данные вакансии для сохранения в БД """
    salary = vacancy_data.get('salary')
    salary_from = salary.get('from') if salary else None
    salary_to = salary.get('to') if salary else None

    avg_salary = None
    if salary_from and salary_to:
        avg_salary = (salary_from + salary_to) / 2
    elif salary_from:
        avg_salary = salary_from
    elif salary_to:
        avg_salary = salary_to

    return {
        'vacancy_id': vacancy_data.get('id'),
        'employer_id': employer_id,
        'name': clean_text(vacancy_data.get('name')),
        'url': vacancy_data.get('alternate_url'),
        'salary_from': salary_from,
        'salary_to': salary_to,
        'avg_salary': avg_salary,
        'currency': salary.get('currency') if salary else None,
        'experience': clean_text(
            vacancy_data.get('experience', {}).get('name') if vacancy_data.get('experience') else None),
        'employment': clean_text(
            vacancy_data.get('employment', {}).get('name') if vacancy_data.get('employment') else None),
        'published_at': vacancy_data.get('published_at')
    }
