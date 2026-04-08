from db_manager import DBManager


class UserInterface:
    """ Класс для взаимодействия с пользователем.
    Предоставляет текстовый интерфейс для работы с данными о вакансиях """

    def __init__(self) -> None:
        """ Инициализация интерфейса пользователя """
        self.db_manager = DBManager()

    def display_menu(self) -> None:
        """ Отображает главное меню программы """
        print("\n" + "=" * 60)
        print("ПРОГРАММА ДЛЯ РАБОТЫ С БАЗОЙ ДАННЫХ ВАКАНСИЙ")
        print("=" * 60)
        print("1. Показать список компаний и количество вакансий")
        print("2. Показать все вакансии")
        print("3. Показать среднюю зарплату по вакансиям")
        print("4. Показать вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("6. Выход")
        print("=" * 60)

    def display_companies_and_vacancies_count(self) -> None:
        """ Отображает список компаний и количество вакансий у каждой """
        print("\n" + "-" * 60)
        print("СПИСОК КОМПАНИЙ И КОЛИЧЕСТВО ВАКАНСИЙ")
        print("-" * 60)

        companies_data = self.db_manager.get_companies_and_vacancies_count()

        if not companies_data:
            print("Нет данных о компаниях.")
            return

        for i, company in enumerate(companies_data, 1):
            print(f"{i}. {company['company_name']}")
            print(f"   Вакансий: {company['vacancies_count']}")
            print()

    def display_all_vacancies(self) -> None:
        """ Отображает все вакансии с подробной информацией """
        print("\n" + "-" * 60)
        print("ВСЕ ВАКАНСИИ")
        print("-" * 60)

        vacancies_data = self.db_manager.get_all_vacancies()

        if not vacancies_data:
            print("Нет данных о вакансиях.")
            return

        for i, vacancy in enumerate(vacancies_data, 1):
            print(f"{i}. Компания: {vacancy['company_name']}")
            print(f"   Вакансия: {vacancy['vacancy_name']}")
            print(f"   Зарплата: {vacancy['salary']}")
            print(f"   Ссылка: {vacancy['vacancy_url']}")
            print()

    def display_avg_salary(self) -> None:
        """ Отображает среднюю зарплату по вакансиям """
        print("\n" + "-" * 60)
        print("СРЕДНЯЯ ЗАРПЛАТА ПО ВАКАНСИЯМ")
        print("-" * 60)

        avg_salary = self.db_manager.get_avg_salary()

        if avg_salary:
            print(f"Средняя зарплата: {avg_salary:,.2f} руб.")
        else:
            print("Не удалось рассчитать среднюю зарплату.")
            print("Возможно, в базе нет данных о зарплатах.")

    def display_vacancies_with_higher_salary(self) -> None:
        """ Отображает вакансии с зарплатой выше средней """
        print("\n" + "-" * 60)
        print("ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ")
        print("-" * 60)

        vacancies_data = self.db_manager.get_vacancies_with_higher_salary()

        if not vacancies_data:
            print("Нет вакансий с зарплатой выше средней.")
            return

        print(f"Найдено {len(vacancies_data)} вакансий с зарплатой выше средней:")
        print()

        for i, vacancy in enumerate(vacancies_data, 1):
            print(f"{i}. Компания: {vacancy['company_name']}")
            print(f"   Вакансия: {vacancy['vacancy_name']}")
            print(f"   Зарплата: {vacancy['salary']}")
            if vacancy['avg_salary']:
                print(f"   Средняя зарплата: {vacancy['avg_salary']:,.2f} руб.")
            print(f"   Ссылка: {vacancy['vacancy_url']}")
            print()

    def search_vacancies_by_keyword(self) -> None:
        """ Запрашивает ключевое слово и отображает найденные вакансии """
        print("\n" + "-" * 60)
        print("ПОИСК ВАКАНСИЙ ПО КЛЮЧЕВОМУ СЛОВУ")
        print("-" * 60)

        keyword = input("Введите ключевое слово для поиска: ").strip()

        if not keyword:
            print("Ключевое слово не может быть пустым.")
            return

        print(f"\nПоиск вакансий по слову '{keyword}'...")

        vacancies_data = self.db_manager.get_vacancies_with_keyword(keyword)

        if not vacancies_data:
            print(f"Вакансий по запросу '{keyword}' не найдено.")
            return

        print(f"Найдено {len(vacancies_data)} вакансий:")
        print()

        for i, vacancy in enumerate(vacancies_data, 1):
            print(f"{i}. Компания: {vacancy['company_name']}")
            print(f"   Вакансия: {vacancy['vacancy_name']}")
            print(f"   Зарплата: {vacancy['salary']}")
            print(f"   Ссылка: {vacancy['vacancy_url']}")
            print()

    def run(self) -> None:
        """ Запускает основной цикл программы """
        print("Добро пожаловать в программу работы с базой данных вакансий!")

        while True:
            self.display_menu()

            try:
                choice = input("\nВыберите действие (1-6): ").strip()

                if choice == '1':
                    self.display_companies_and_vacancies_count()
                elif choice == '2':
                    self.display_all_vacancies()
                elif choice == '3':
                    self.display_avg_salary()
                elif choice == '4':
                    self.display_vacancies_with_higher_salary()
                elif choice == '5':
                    self.search_vacancies_by_keyword()
                elif choice == '6':
                    print("\nСпасибо за использование программы. До свидания!")
                    break
                else:
                    print("Неверный выбор. Пожалуйста, выберите действие от 1 до 6.")

                input("\nНажмите Enter для продолжения...")

            except KeyboardInterrupt:
                print("\n\nПрограмма прервана пользователем.")
                break
            except Exception as e:
                print(f"\nПроизошла ошибка: {e}")
                input("Нажмите Enter для продолжения...")


def main() -> None:
    """Основная функция для запуска интерфейса пользователя """
    try:
        ui = UserInterface()
        ui.run()
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        print("Программа завершена.")


if __name__ == "__main__":
    main()
