import sys
import os


sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api_hh import HHAPI, format_employer_data, format_vacancy_data
from database import DatabaseManager
from config import COMPANY_IDS


def setup_database() -> DatabaseManager:
    """ Настраивает базу данных: создает БД и таблицы """
    print("=" * 60)
    print("НАСТРОЙКА БАЗЫ ДАННЫХ")
    print("=" * 60)

    db_manager = DatabaseManager(dbname=None)

    try:
        db_manager.create_database()

        db_manager.create_tables()

        print("База данных и таблицы успешно созданы.")
        return db_manager

    except Exception as e:
        print(f"Ошибка при настройке базы данных: {e}")
        sys.exit(1)


def fetch_and_load_data(db_manager: DatabaseManager) -> None:
    """ Получает данные с hh.ru и загружает их в базу данных """
    print("\n" + "=" * 60)
    print("ПОЛУЧЕНИЕ ДАННЫХ С HH.RU")
    print("=" * 60)

    hh_api = HHAPI()

    print(f"Получение данных для {len(COMPANY_IDS)} компаний...")
    employers_data = hh_api.get_all_employers_data(COMPANY_IDS)

    if not employers_data:
        print("Не удалось получить данные с hh.ru.")
        return

    print(f"\nПолучены данные {len(employers_data)} компаний.")

    print("Очистка таблиц...")
    db_manager.clear_tables()

    print("Загрузка данных компаний...")
    employers_loaded = 0
    for employer_id, data in employers_data.items():
        employer_info = data['employer']
        formatted_employer = format_employer_data(employer_info)
        db_manager.insert_employer(formatted_employer)
        employers_loaded += 1

    print("Загрузка данных вакансий...")
    vacancies_loaded = 0
    for employer_id, data in employers_data.items():
        vacancies = data['vacancies']
        for vacancy in vacancies:
            formatted_vacancy = format_vacancy_data(vacancy, employer_id)
            db_manager.insert_vacancy(formatted_vacancy)
            vacancies_loaded += 1

    print(f"\nЗагрузка завершена:")
    print(f"  - Компаний загружено: {employers_loaded}")
    print(f"  - Вакансий загружено: {vacancies_loaded}")

    counts = db_manager.get_table_counts()
    print(f"\nТекущее состояние базы данных:")
    print(f"  - Компаний в БД: {counts['employers']}")
    print(f"  - Вакансий в БД: {counts['vacancies']}")


def main() -> None:
    """ Основная функция программы.
    Выполняет все необходимые шаги: настройку БД, загрузку данных, запуск интерфейса """
    print("ПРОГРАММА ДЛЯ РАБОТЫ С БАЗОЙ ДАННЫХ ВАКАНСИЙ")
    print("=" * 60)

    db_manager = setup_database()

    fetch_and_load_data(db_manager)

    from user_interface import UserInterface

    try:
        ui = UserInterface()
        ui.run()
    except KeyboardInterrupt:
        print("\n\nПрограмма завершена пользователем.")
    except Exception as e:
        print(f"\nКритическая ошибка в интерфейсе: {e}")
        print("Программа завершена.")


if __name__ == "__main__":
    main()
