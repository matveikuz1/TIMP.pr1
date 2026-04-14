

from datetime import datetime
from typing import Dict, List, Optional


class DataAccessLayer:

    def __init__(self) -> None:
        self._users: Dict[str, Dict] = {}
        self._event_log: List[Dict] = []
        self._next_id: int = 1

    def get_user(self, login: str) -> Optional[Dict]:

        return self._users.get(login)

    def get_user_by_id(self, user_id: int) -> Optional[tuple]:
        for login, record in self._users.items():
            if record.get("id") == user_id:
                return login, record
        return None

    def get_all_users(self) -> Dict[str, Dict]:
        return dict(self._users)

    def add_user(
        self,
        login: str,
        password: str,
        role: str,
        full_name: str,
        email: str,
        phone: str,
    ) -> bool:
       if login in self._users:
            return False
        self._users[login] = {
            "id": self._next_id,
            "password": password,
            "role": role,
            "full_name": full_name,
            "email": email,
            "phone": phone,
        }
        self._next_id += 1
        return True

    def update_user(self, login: str, new_data: Dict) -> bool:
       if login not in self._users:
            return False
        self._users[login].update(new_data)
        return True

    def delete_user(self, login: str) -> bool:
       if login not in self._users:
            return False
        del self._users[login]
        return True

    def add_event(self, action: str, username: str, details: str) -> None:
        self._event_log.append(
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action,
                "username": username,
                "details": details,
            }
        )

    def get_event_log(self) -> List[Dict]:
        return list(self._event_log)
