import psycopg2
from typing import List, Dict, Any, Optional
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT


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

        return cleaned

    except Exception as e:
        print(f"Предупреждение: ошибка при очистке текста: {e}")
        return ""


class DBManager:
    """ Класс для управления данными в базе данных PostgreSQL.
    Предоставляет методы для получения различных статистик и данных о вакансиях """

    def __init__(self) -> None:
        """ Инициализация менеджера базы данных.
        Устанавливает параметры подключения к БД """
        self.conn_params = {
            'dbname': DB_NAME,
            'user': DB_USER,
            'password': DB_PASSWORD,
            'host': DB_HOST,
            'port': DB_PORT
        }

    def _connect(self) -> psycopg2.extensions.connection:
        """ Устанавливает соединение с базой данных """
        try:
            conn = psycopg2.connect(**self.conn_params)
            conn.set_client_encoding('UTF8')
            return conn
        except psycopg2.Error as e:
            print(f"Ошибка при подключении к базе данных: {e}")
            raise

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """ Получает список всех компаний и количество вакансий у каждой компании """
        conn = self._connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT 
                    e.employer_id,
                    e.name AS company_name,
                    COUNT(v.vacancy_id) AS vacancies_count
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.employer_id, e.name
                ORDER BY vacancies_count DESC, e.name
            """)

            results = cursor.fetchall()

            companies_data = []
            for row in results:
                companies_data.append({
                    'employer_id': row[0],
                    'company_name': clean_text(row[1]),
                    'vacancies_count': row[2]
                })

            return companies_data

        except psycopg2.Error as e:
            print(f"Ошибка при получении данных о компаниях: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """ Получает список всех вакансий с указанием названия компании,
        названия вакансии, зарплаты и ссылки на вакансию """
        conn = self._connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT 
                    e.name AS company_name,
                    v.name AS vacancy_name,
                    v.salary_from,
                    v.salary_to,
                    v.currency,
                    v.url AS vacancy_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                ORDER BY e.name, v.avg_salary DESC NULLS LAST
            """)

            results = cursor.fetchall()

            vacancies_data = []
            for row in results:
                salary_from = row[2]
                salary_to = row[3]
                currency = row[4]

                salary_str = "Не указана"
                if salary_from or salary_to:
                    if salary_from and salary_to:
                        salary_str = f"{salary_from:,} - {salary_to:,} {currency}"
                    elif salary_from:
                        salary_str = f"от {salary_from:,} {currency}"
                    elif salary_to:
                        salary_str = f"до {salary_to:,} {currency}"

                vacancies_data.append({
                    'company_name': clean_text(row[0]),  # Очищаем название компании
                    'vacancy_name': clean_text(row[1]),  # Очищаем название вакансии
                    'salary': salary_str,
                    'vacancy_url': row[5]
                })

            return vacancies_data

        except psycopg2.Error as e:
            print(f"Ошибка при получении данных о вакансиях: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    def get_avg_salary(self) -> Optional[float]:
        """ Получает среднюю зарплату по вакансиям.
        Учитываются только вакансии с указанной зарплатой """
        conn = self._connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT AVG(avg_salary) 
                FROM vacancies 
                WHERE avg_salary IS NOT NULL
            """)

            result = cursor.fetchone()
            avg_salary = result[0] if result and result[0] else None

            return float(avg_salary) if avg_salary else None

        except psycopg2.Error as e:
            print(f"Ошибка при получении средней зарплаты: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """ Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям """
        avg_salary = self.get_avg_salary()
        if not avg_salary:
            return []

        conn = self._connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT 
                    e.name AS company_name,
                    v.name AS vacancy_name,
                    v.salary_from,
                    v.salary_to,
                    v.currency,
                    v.avg_salary,
                    v.url AS vacancy_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE v.avg_salary > %s
                ORDER BY v.avg_salary DESC
            """, (avg_salary,))

            results = cursor.fetchall()

            vacancies_data = []
            for row in results:
                salary_from = row[2]
                salary_to = row[3]
                currency = row[4]

                salary_str = "Не указана"
                if salary_from or salary_to:
                    if salary_from and salary_to:
                        salary_str = f"{salary_from:,} - {salary_to:,} {currency}"
                    elif salary_from:
                        salary_str = f"от {salary_from:,} {currency}"
                    elif salary_to:
                        salary_str = f"до {salary_to:,} {currency}"

                vacancies_data.append({
                    'company_name': clean_text(row[0]),  # Очищаем название компании
                    'vacancy_name': clean_text(row[1]),  # Очищаем название вакансии
                    'salary': salary_str,
                    'avg_salary': float(row[5]) if row[5] else None,
                    'vacancy_url': row[6]
                })

            return vacancies_data

        except psycopg2.Error as e:
            print(f"Ошибка при получении вакансий с высокой зарплатой: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """ Получает список всех вакансий, в названии которых содержатся переданные слова """
        conn = self._connect()
        cursor = conn.cursor()

        try:
            search_pattern = f"%{keyword}%"
            cursor.execute("""
                SELECT 
                    e.name AS company_name,
                    v.name AS vacancy_name,
                    v.salary_from,
                    v.salary_to,
                    v.currency,
                    v.url AS vacancy_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE v.name ILIKE %s
                ORDER BY e.name, v.avg_salary DESC NULLS LAST
            """, (search_pattern,))

            results = cursor.fetchall()

            vacancies_data = []
            for row in results:
                salary_from = row[2]
                salary_to = row[3]
                currency = row[4]

                salary_str = "Не указана"
                if salary_from or salary_to:
                    if salary_from and salary_to:
                        salary_str = f"{salary_from:,} - {salary_to:,} {currency}"
                    elif salary_from:
                        salary_str = f"от {salary_from:,} {currency}"
                    elif salary_to:
                        salary_str = f"до {salary_to:,} {currency}"

                vacancies_data.append({
                    'company_name': clean_text(row[0]),  # Очищаем название компании
                    'vacancy_name': clean_text(row[1]),  # Очищаем название вакансии
                    'salary': salary_str,
                    'vacancy_url': row[5]
                })

            return vacancies_data

        except psycopg2.Error as e:
            print(f"Ошибка при поиске вакансий по ключевому слову: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    def get_vacancies_by_company(self, company_id: str) -> List[Dict[str, Any]]:
        """ Получает список вакансий конкретной компании """
        conn = self._connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT 
                    v.name AS vacancy_name,
                    v.salary_from,
                    v.salary_to,
                    v.currency,
                    v.experience,
                    v.employment,
                    v.url AS vacancy_url
                FROM vacancies v
                WHERE v.employer_id = %s
                ORDER BY v.avg_salary DESC NULLS LAST
            """, (company_id,))

            results = cursor.fetchall()

            vacancies_data = []
            for row in results:
                salary_from = row[1]
                salary_to = row[2]
                currency = row[3]

                salary_str = "Не указана"
                if salary_from or salary_to:
                    if salary_from and salary_to:
                        salary_str = f"{salary_from:,} - {salary_to:,} {currency}"
                    elif salary_from:
                        salary_str = f"от {salary_from:,} {currency}"
                    elif salary_to:
                        salary_str = f"до {salary_to:,} {currency}"

                vacancies_data.append({
                    'vacancy_name': clean_text(row[0]),  # Очищаем название вакансии
                    'salary': salary_str,
                    'experience': clean_text(row[4] or 'Не указан'),  # Очищаем опыт
                    'employment': clean_text(row[5] or 'Не указан'),  # Очищаем тип занятости
                    'vacancy_url': row[6]
                })

            return vacancies_data

        except psycopg2.Error as e:
            print(f"Ошибка при получении вакансий компании: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
