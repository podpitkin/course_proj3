import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from psycopg2 import sql
from typing import List, Dict, Any, Optional
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT


class DatabaseManager:
    """Класс для управления базой данных PostgreSQL """

    def __init__(self, dbname: Optional[str] = None) -> None:
        """ Инициализация менеджера базы данных """
        self.dbname = dbname
        self.conn_params = {
            'user': DB_USER,
            'password': DB_PASSWORD,
            'host': DB_HOST,
            'port': DB_PORT
        }

    def create_database(self) -> None:
        """ Создает базу данных, если она не существует """
        conn_params = self.conn_params.copy()
        conn_params['database'] = 'postgres'  # Подключаемся к системной БД

        try:
            conn = psycopg2.connect(**conn_params)
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()

            cursor.execute(
                sql.SQL("SELECT 1 FROM pg_database WHERE datname = %s"),
                [DB_NAME]
            )

            if not cursor.fetchone():
                cursor.execute(
                    sql.SQL("CREATE DATABASE {} ENCODING 'UTF8'").format(
                        sql.Identifier(DB_NAME)
                    )
                )
                print(f"База данных '{DB_NAME}' создана успешно (кодировка: UTF-8).")
            else:
                print(f"База данных '{DB_NAME}' уже существует.")

            cursor.close()
            conn.close()

        except psycopg2.Error as e:
            print(f"Ошибка при создании базы данных: {e}")
            raise

    def connect(self) -> psycopg2.extensions.connection:
        """ Устанавливает соединение с базой данных """
        conn_params = self.conn_params.copy()
        conn_params['database'] = self.dbname or DB_NAME

        try:
            conn = psycopg2.connect(**conn_params)
            conn.set_client_encoding('UTF8')
            return conn
        except psycopg2.Error as e:
            print(f"Ошибка при подключении к базе данных: {e}")
            raise

    def create_tables(self) -> None:
        """ Создает таблицы в базе данных """
        conn = self.connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS employers (
                    employer_id VARCHAR(20) PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(500),
                    description TEXT,
                    area VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    vacancy_id VARCHAR(20) PRIMARY KEY,
                    employer_id VARCHAR(20) NOT NULL,
                    name VARCHAR(500) NOT NULL,
                    url VARCHAR(500),
                    salary_from INTEGER,
                    salary_to INTEGER,
                    avg_salary NUMERIC(10, 2),
                    currency VARCHAR(10),
                    experience VARCHAR(100),
                    employment VARCHAR(100),
                    published_at TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (employer_id) REFERENCES employers(employer_id)
                        ON DELETE CASCADE
                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_vacancies_avg_salary 
                ON vacancies(avg_salary)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_vacancies_name 
                ON vacancies(name)
            """)

            conn.commit()
            print("Таблицы созданы успешно.")

        except psycopg2.Error as e:
            conn.rollback()
            print(f"Ошибка при создании таблиц: {e}")
            raise
        finally:
            cursor.close()
            conn.close()

    def insert_employer(self, employer_data: Dict[str, Any]) -> None:
        """ Вставляет данные компании в таблицу employers """
        conn = self.connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO employers (employer_id, name, url, description, area)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (employer_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    description = EXCLUDED.description,
                    area = EXCLUDED.area
            """, (
                employer_data['employer_id'],
                employer_data['name'],
                employer_data['url'],
                employer_data['description'],
                employer_data['area']
            ))

            conn.commit()

        except psycopg2.Error as e:
            conn.rollback()
            print(f"Ошибка при вставке компании {employer_data['employer_id']}: {e}")
        finally:
            cursor.close()
            conn.close()

    def insert_vacancy(self, vacancy_data: Dict[str, Any]) -> None:
        """ Вставляет данные вакансии в таблицу vacancies """
        conn = self.connect()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO vacancies (
                    vacancy_id, employer_id, name, url, 
                    salary_from, salary_to, avg_salary, currency,
                    experience, employment, published_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    url = EXCLUDED.url,
                    salary_from = EXCLUDED.salary_from,
                    salary_to = EXCLUDED.salary_to,
                    avg_salary = EXCLUDED.avg_salary,
                    currency = EXCLUDED.currency,
                    experience = EXCLUDED.experience,
                    employment = EXCLUDED.employment,
                    published_at = EXCLUDED.published_at
            """, (
                vacancy_data['vacancy_id'],
                vacancy_data['employer_id'],
                vacancy_data['name'],
                vacancy_data['url'],
                vacancy_data['salary_from'],
                vacancy_data['salary_to'],
                vacancy_data['avg_salary'],
                vacancy_data['currency'],
                vacancy_data['experience'],
                vacancy_data['employment'],
                vacancy_data['published_at']
            ))

            conn.commit()

        except psycopg2.Error as e:
            conn.rollback()
            print(f"Ошибка при вставке вакансии {vacancy_data['vacancy_id']}: {e}")
        finally:
            cursor.close()
            conn.close()

    def clear_tables(self) -> None:
        """ Очищает таблицы от данных """
        conn = self.connect()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM vacancies")
            cursor.execute("DELETE FROM employers")

            conn.commit()
            print("Таблицы очищены успешно.")

        except psycopg2.Error as e:
            conn.rollback()
            print(f"Ошибка при очистке таблиц: {e}")
            raise
        finally:
            cursor.close()
            conn.close()

    def get_table_counts(self) -> Dict[str, int]:
        """ Получает количество записей в таблицах """
        conn = self.connect()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT COUNT(*) FROM employers")
            employers_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM vacancies")
            vacancies_count = cursor.fetchone()[0]

            return {
                'employers': employers_count,
                'vacancies': vacancies_count
            }

        except psycopg2.Error as e:
            print(f"Ошибка при получении количества записей: {e}")
            return {'employers': 0, 'vacancies': 0}
        finally:
            cursor.close()
            conn.close()
