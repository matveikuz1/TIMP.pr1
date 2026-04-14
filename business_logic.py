from typing import Dict, List, Optional, Tuple

from data_access import DataAccessLayer


_ROLE_PERMISSIONS: Dict[str, List[str]] = {
    "user": [
        "view_own_data",
        "edit_own_data",
        "change_own_password",
    ],
    "superuser": [
        "view_own_data",
        "edit_own_data",
        "change_own_password",
        "view_all_users",
        "create_user",
        "edit_any_user",
        "delete_user",
        "view_log",
    ],
}


class BusinessLogicLayer:

    def __init__(self, dal: DataAccessLayer) -> None:
        self._dal = dal
        self._current_user: Optional[str] = None
        self._current_role: Optional[str] = None

    def _log_event(self, action: str, username: str, details: str) -> None:

        self._dal.add_event(action, username, details)

    def _check_permission(self, action: str) -> bool:

        if self._current_role is None:
            return False
        return action in _ROLE_PERMISSIONS.get(self._current_role, [])

    def find_login_by_id(self, user_id: int) -> Tuple[bool, object]:

        if not self._check_permission("view_all_users"):
            return False, "Нет прав для поиска пользователей по ID."
        result = self._dal.get_user_by_id(user_id)
        if result is None:
            return False, f"Пользователь с ID {user_id} не найден."
        login, _ = result
        return True, login

    def authenticate(self, login: str, password: str) -> Tuple[bool, str]:
        user = self._dal.get_user(login)
        if user is None or user["password"] != password:
            self._log_event("login_failed", login, "Invalid credentials")
            return False, "Неверный логин или пароль."
        self._current_user = login
        self._current_role = user["role"]
        self._log_event("login", login, f"Успешный вход, роль: {user['role']}")
        return True, user["role"]

    def get_current_user(self) -> Optional[str]:
        return self._current_user

    def logout(self) -> None:

        if self._current_user:
            self._log_event("logout", self._current_user, "Выход из системы")
        self._current_user = None
        self._current_role = None

    def get_user_data(self, login: str) -> Tuple[bool, object]:

        if not (
            self._check_permission("view_all_users")
            or (
                self._check_permission("view_own_data")
                and login == self._current_user
            )
        ):
            return False, "Нет прав для просмотра данных этого пользователя."

        user = self._dal.get_user(login)
        if user is None:
            return False, f"Пользователь '{login}' не найден."
        data = {k: v for k, v in user.items() if k != "password"}
        return True, data

    def update_user_data(
        self, login: str, new_data: Dict
    ) -> Tuple[bool, str]:
        
        if not (
            self._check_permission("edit_own_data")
            and login == self._current_user
        ):
            return False, "Нет прав для редактирования данных этого пользователя."


        forbidden = {"role", "password", "id"}
        if forbidden & set(new_data.keys()):
            return False, "Нельзя изменить роль или пароль через этот метод."

        ok = self._dal.update_user(login, new_data)
        if not ok:
            return False, f"Пользователь '{login}' не найден."
        self._log_event(
            "update_own_data",
            self._current_user or login,
            f"Обновлены поля: {', '.join(new_data.keys())}",
        )
        return True, "Данные успешно обновлены."

    def change_password(
        self, login: str, old_password: str, new_password: str
    ) -> Tuple[bool, str]:

        if not self._check_permission("change_own_password"):
            return False, "Нет прав для смены пароля."
        if login != self._current_user:
            return False, "Можно менять только собственный пароль."

        user = self._dal.get_user(login)
        if user is None:
            return False, f"Пользователь '{login}' не найден."
        if user["password"] != old_password:
            return False, "Неверный текущий пароль."
        if not new_password:
            return False, "Новый пароль не может быть пустым."

        self._dal.update_user(login, {"password": new_password})
        self._log_event("change_password", login, "Пароль успешно изменён")
        return True, "Пароль успешно изменён."


    def get_all_users(self) -> Tuple[bool, object]:
       
        if not self._check_permission("view_all_users"):
            return False, "Нет прав для просмотра списка пользователей."
        users = self._dal.get_all_users()
        result = [
            {"login": login, **{k: v for k, v in data.items() if k != "password"}}
            for login, data in users.items()
        ]
        return True, result

    def create_user(
        self,
        login: str,
        password: str,
        role: str,
        full_name: str,
        email: str,
        phone: str,
    ) -> Tuple[bool, str]:
       
        if not self._check_permission("create_user"):
            return False, "Нет прав для создания пользователей."
        if not login or not password:
            return False, "Логин и пароль не могут быть пустыми."
        if role not in ("user", "superuser"):
            return False, "Роль должна быть 'user' или 'superuser'."

        ok = self._dal.add_user(login, password, role, full_name, email, phone)
        if not ok:
            return False, f"Пользователь с логином '{login}' уже существует."
        self._log_event(
            "create_user",
            self._current_user or "system",
            f"Создан пользователь '{login}' с ролью '{role}'",
        )
        return True, f"Пользователь '{login}' успешно создан."

    def update_user(
        self, login: str, new_data: Dict
    ) -> Tuple[bool, str]:
       
        if not self._check_permission("edit_any_user"):
            return False, "Нет прав для редактирования пользователей."
        if "role" in new_data and new_data["role"] not in ("user", "superuser"):
            return False, "Роль должна быть 'user' или 'superuser'."
        if "id" in new_data:
            return False, "Нельзя изменить ID пользователя."

        ok = self._dal.update_user(login, new_data)
        if not ok:
            return False, f"Пользователь '{login}' не найден."
        self._log_event(
            "update_user",
            self._current_user or "system",
            f"Обновлены поля пользователя '{login}': {', '.join(new_data.keys())}",
        )
        return True, f"Данные пользователя '{login}' успешно обновлены."

    def delete_user(self, login: str) -> Tuple[bool, str]:
     
        if not self._check_permission("delete_user"):
            return False, "Нет прав для удаления пользователей."
        if login == self._current_user:
            return False, "Нельзя удалить собственную учётную запись."

        ok = self._dal.delete_user(login)
        if not ok:
            return False, f"Пользователь '{login}' не найден."
        self._log_event(
            "delete_user",
            self._current_user or "system",
            f"Удалён пользователь '{login}'",
        )
        return True, f"Пользователь '{login}' успешно удалён."

    def get_event_log(self) -> Tuple[bool, object]:
       
        if not self._check_permission("view_log"):
            return False, "Нет прав для просмотра журнала событий."
        return True, self._dal.get_event_log()
