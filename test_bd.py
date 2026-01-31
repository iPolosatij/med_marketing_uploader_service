from app.database import SessionLocal
from app.models import User
from app.auth import verify_password

def test_admin():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print(f"Найден пользователь: {admin.username}")
            print(f"Хэшированный пароль: {admin.hashed_password}")
            print(f"Является админом: {admin.is_admin}")
            
            # Проверяем пароль
            test_passwords = [
                "aszx"
            ]
            
            for pwd in test_passwords:
                result = verify_password(pwd, admin.hashed_password)
                print(f"Проверка пароля '{pwd}': {'✅' if result else '❌'}")
        else:
            print("Админ не найден в базе данных!")
    finally:
        db.close()

if __name__ == "__main__":
    test_admin()