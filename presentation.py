

import getpass
from typing import Optional

from business_logic import BusinessLogicLayer


def _input(prompt: str) -> str:
    """Wrapper around :func:`input` that strips whitespace."""
    return input(prompt).strip()


def _password_input(prompt: str) -> str:
    """Read a password without echoing it to the terminal."""
    return getpass.getpass(prompt).strip()


def _print_separator() -> None:
    print("-" * 50)


def _show_user_record(data: dict, login: Optional[str] = None) -> None:
    """Pretty-print a single user record."""
    _print_separator()
    if data.get("id") is not None:
        print(f"  ID       : {data['id']}")
    if login:
        print(f"  Логин    : {login}")
    print(f"  ФИО      : {data.get('full_name', '')}")
    print(f"  E-mail   : {data.get('email', '')}")
    print(f"  Телефон  : {data.get('phone', '')}")
    print(f"  Роль     : {data.get('role', '')}")
    _print_separator()


def login_screen(bll: BusinessLogicLayer) -> Optional[str]:
    print("\n=== Система защиты персональных данных ===")
    for attempt in range(3):
        login = _input("Логин: ")
        password = _password_input("Пароль: ")
        ok, result = bll.authenticate(login, password)
        if ok:
            print(f"\nДобро пожаловать, {login}! (роль: {result})")
            return result
        print(f"Ошибка: {result}")
    print("Превышено число попыток входа.")
    return None


def _user_view_data(bll: BusinessLogicLayer) -> None:
"
    login = bll.get_current_user()
    ok, result = bll.get_user_data(login)
    if ok:
        print("\nВаши данные:")
        _show_user_record(result) 
    else:
        print(f"Ошибка: {result}")


def _user_edit_data(bll: BusinessLogicLayer) -> None:
    login = bll.get_current_user()
    print("\nЧто хотите изменить?")
    print("  1. ФИО")
    print("  2. E-mail")
    print("  3. Телефон")
    choice = _input("Выбор: ")
    field_map = {"1": "full_name", "2": "email", "3": "phone"}
    label_map = {"1": "ФИО", "2": "E-mail", "3": "Телефон"}
    if choice not in field_map:
        print("Неверный выбор.")
        return
    new_value = _input(f"Новое значение ({label_map[choice]}): ")
    ok, msg = bll.update_user_data(login, {field_map[choice]: new_value}) 
    print(msg)


def _user_change_password(bll: BusinessLogicLayer) -> None:
    login = bll.get_current_user()
    old_pwd = _password_input("Текущий пароль: ")
    new_pwd = _password_input("Новый пароль: ")
    new_pwd2 = _password_input("Повторите новый пароль: ")
    if new_pwd != new_pwd2:
        print("Пароли не совпадают.")
        return
    ok, msg = bll.change_password(login, old_pwd, new_pwd)  
    print(msg)


def user_menu(bll: BusinessLogicLayer) -> None:
    while True:
        print("\n=== Меню пользователя ===")
        print("  1. Просмотреть свои данные")
        print("  2. Изменить свои данные")
        print("  3. Сменить пароль")
        print("  0. Выйти из системы")
        choice = _input("Выбор: ")

        if choice == "1":
            _user_view_data(bll)
        elif choice == "2":
            _user_edit_data(bll)
        elif choice == "3":
            _user_change_password(bll)
        elif choice == "0":
            bll.logout()
            print("Вы вышли из системы.")
            break
        else:
            print("Неверный выбор. Попробуйте снова.")


def _su_list_users(bll: BusinessLogicLayer) -> None:
    ok, result = bll.get_all_users()
    if not ok:
        print(f"Ошибка: {result}")
        return
    users: list = result  
    print(f"\nВсего пользователей: {len(users)}")
    for u in users:
        login = u.get("login", "?")
        _show_user_record(u, login=login)


def _su_create_user(bll: BusinessLogicLayer) -> None:
    
    print("\n--- Создание нового пользователя ---")
    login = _input("Логин: ")
    password = _password_input("Пароль: ")
    print("Роль: 1 — user  /  2 — superuser")
    role_choice = _input("Выбор роли: ")
    role = "superuser" if role_choice == "2" else "user"
    full_name = _input("ФИО: ")
    email = _input("E-mail: ")
    phone = _input("Телефон: ")
    ok, msg = bll.create_user(login, password, role, full_name, email, phone)
    print(msg)


def _su_edit_user(bll: BusinessLogicLayer) -> None:
    
    try:
        user_id = int(_input("ID пользователя для редактирования: "))
    except ValueError:
        print("Неверный ID.")
        return
    ok, login_or_err = bll.find_login_by_id(user_id)
    if not ok:
        print(f"Ошибка: {login_or_err}")
        return
    login: str = login_or_err  
    ok, data = bll.get_user_data(login)
    if not ok:
        print(f"Ошибка: {data}")
        return
    print("\nТекущие данные:")
    _show_user_record(data, login=login)  

    print("\nВведите новые значения (оставьте пустым — без изменений):")
    fields = {
        "full_name": "ФИО",
        "email": "E-mail",
        "phone": "Телефон",
        "role": "Роль (user/superuser)",
        "password": "Пароль",
    }
    new_data: dict = {}
    for key, label in fields.items():
        val = _password_input(f"  {label}: ") if key == "password" else _input(f"  {label}: ")
        if val:
            new_data[key] = val

    if not new_data:
        print("Нет изменений.")
        return

    ok, msg = bll.update_user(login, new_data)
    print(msg)


def _su_delete_user(bll: BusinessLogicLayer) -> None:
 
    try:
        user_id = int(_input("ID пользователя для удаления: "))
    except ValueError:
        print("Неверный ID.")
        return
    ok, login_or_err = bll.find_login_by_id(user_id)
    if not ok:
        print(f"Ошибка: {login_or_err}")
        return
    login: str = login_or_err 
    confirm = _input(f"Удалить пользователя с ID {user_id} (логин: '{login}')? (да/нет): ")
    if confirm.lower() not in ("да", "yes", "y"):
        print("Удаление отменено.")
        return
    ok, msg = bll.delete_user(login)
    print(msg)


def _su_view_log(bll: BusinessLogicLayer) -> None:

    ok, result = bll.get_event_log()
    if not ok:
        print(f"Ошибка: {result}")
        return
    events: list = result  
    print(f"\n=== Журнал событий ({len(events)} записей) ===")
    _print_separator()
    for event in events:
        print(
            f"[{event['timestamp']}] {event['action']:20s} | "
            f"пользователь: {event['username']:15s} | {event['details']}"
        )
    _print_separator()


def superuser_menu(bll: BusinessLogicLayer) -> None:

    while True:
        print("\n=== Меню суперпользователя ===")
        print("  1. Список всех пользователей")
        print("  2. Добавить пользователя")
        print("  3. Редактировать пользователя")
        print("  4. Удалить пользователя")
        print("  5. Просмотреть свои данные")
        print("  6. Изменить свои данные")
        print("  7. Сменить пароль")
        print("  8. Журнал событий")
        print("  0. Выйти из системы")
        choice = _input("Выбор: ")

        if choice == "1":
            _su_list_users(bll)
        elif choice == "2":
            _su_create_user(bll)
        elif choice == "3":
            _su_edit_user(bll)
        elif choice == "4":
            _su_delete_user(bll)
        elif choice == "5":
            login = bll.get_current_user()
            ok, data = bll.get_user_data(login)  
            if ok:
                _show_user_record(data, login=login)  
            else:
                print(f"Ошибка: {data}")
        elif choice == "6":
            _user_edit_data(bll)
        elif choice == "7":
            _user_change_password(bll)
        elif choice == "8":
            _su_view_log(bll)
        elif choice == "0":
            bll.logout()
            print("Вы вышли из системы.")
            break
        else:
            print("Неверный выбор. Попробуйте снова.")



def run(bll: BusinessLogicLayer) -> None:
    while True:
        role = login_screen(bll)
        if role is None:
            break
        if role == "superuser":
            superuser_menu(bll)
        else:
            user_menu(bll)

        again = _input("\nВойти снова? (да/нет): ")
        if again.lower() not in ("да", "yes", "y"):
            break
    print("До свидания!")
