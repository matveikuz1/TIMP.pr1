
from data_access import DataAccessLayer
from business_logic import BusinessLogicLayer
from presentation import run


def _seed_data(dal: DataAccessLayer) -> None:

    dal.add_user(
        login="admin",
        password="admin",
        role="superuser",
        full_name="Администратор Системы",
        email="admin@example.com",
        phone="+7-000-000-0000",
    )
    dal.add_user(
        login="user1",
        password="pass",
        role="user",
        full_name="Иванов Иван Иванович",
        email="user1@example.com",
        phone="+7-111-111-1111",
    )


def main() -> None:
ы
    dal = DataAccessLayer()
    _seed_data(dal)
    bll = BusinessLogicLayer(dal)
    run(bll)


if __name__ == "__main__":
    main()
