#!/usr/bin/env python3
import sys
import os
import getpass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import User
from app.auth import get_password_hash

def create_admin():
    """Создание администратора через консоль"""
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("СОЗДАНИЕ АДМИНИСТРАТОРА")
        print("=" * 60)
        
        # Проверяем существующих пользователей
        users = db.query(User).all()
        if users:
            print("\nСуществующие пользователи:")
            for user in users:
                print(f"  - {user.username} (admin: {'Да' if user.is_admin == 1 else 'Нет'})")
        
        username = input("\nВведите логин администратора [admin]: ").strip()
        if not username:
            username = "admin"
        
        # Проверяем, существует ли пользователь
        existing = db.query(User).filter(User.username == username).first()
        if existing:
            print(f"\nПользователь '{username}' уже существует!")
            choice = input("Перезаписать? (y/N): ").lower()
            if choice != 'y':
                print("Отменено.")
                return
            
            db.delete(existing)
            db.commit()
            print(f"Пользователь '{username}' удален.")
        
        # Запрашиваем пароль
        while True:
            password = getpass.getpass(f"Введите пароль для '{username}': ")
            password_confirm = getpass.getpass("Повторите пароль: ")
            
            if password != password_confirm:
                print("Пароли не совпадают! Попробуйте снова.")
            elif len(password) < 4:
                print("Пароль должен содержать минимум 4 символа!")
            else:
                break
        
        # Создаем пользователя
        hashed_password = get_password_hash(password)
        is_admin = 1  # Администратор
        
        new_user = User(
            username=username,
            hashed_password=hashed_password,
            is_admin=is_admin
        )
        
        db.add(new_user)
        db.commit()
        
        print(f"\n{'='*60}")
        print(f"АДМИНИСТРАТОР СОЗДАН УСПЕШНО!")
        print(f"  Логин: {username}")
        print(f"  Пароль: {'*' * len(password)}")
        print(f"  Роль: Администратор")
        print(f"{'='*60}")
        
    except Exception as e:
        print(f"\nОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

def list_users():
    """Показать всех пользователей"""
    db = SessionLocal()
    try:
        users = db.query(User).order_by(User.created_at).all()
        
        print("=" * 60)
        print("СПИСОК ПОЛЬЗОВАТЕЛЕЙ")
        print("=" * 60)
        
        if not users:
            print("Нет пользователей.")
            return
        
        print(f"{'ID':<5} {'Логин':<20} {'Роль':<15} {'Создан':<20}")
        print("-" * 60)
        
        for user in users:
            role = "Администратор" if user.is_admin == 1 else "Пользователь"
            created = user.created_at.strftime("%Y-%m-%d %H:%M:%S")
            print(f"{user.id:<5} {user.username:<20} {role:<15} {created:<20}")
        
        print(f"\nВсего пользователей: {len(users)}")
        
    finally:
        db.close()

def delete_user():
    """Удалить пользователя"""
    list_users()
    
    db = SessionLocal()
    try:
        user_id = input("\nВведите ID пользователя для удаления: ").strip()
        if not user_id.isdigit():
            print("Некорректный ID!")
            return
        
        user_id = int(user_id)
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            print(f"Пользователь с ID {user_id} не найден!")
            return
        
        confirm = input(f"Удалить пользователя '{user.username}'? (y/N): ").lower()
        if confirm != 'y':
            print("Отменено.")
            return
        
        db.delete(user)
        db.commit()
        print(f"Пользователь '{user.username}' удален.")
        
    finally:
        db.close()

def change_password():
    """Изменить пароль пользователя"""
    list_users()
    
    db = SessionLocal()
    try:
        user_id = input("\nВведите ID пользователя: ").strip()
        if not user_id.isdigit():
            print("Некорректный ID!")
            return
        
        user_id = int(user_id)
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            print(f"Пользователь с ID {user_id} не найден!")
            return
        
        print(f"\nИзменение пароля для пользователя: {user.username}")
        
        # Запрашиваем пароль
        while True:
            password = getpass.getpass("Введите новый пароль: ")
            password_confirm = getpass.getpass("Повторите пароль: ")
            
            if password != password_confirm:
                print("Пароли не совпадают! Попробуйте снова.")
            elif len(password) < 4:
                print("Пароль должен содержать минимум 4 символа!")
            else:
                break
        
        # Обновляем пароль
        user.hashed_password = get_password_hash(password)
        db.commit()
        
        print(f"\nПароль для пользователя '{user.username}' изменен.")
        
    finally:
        db.close()

def main():
    """Главное меню"""
    while True:
        print("\n" + "=" * 60)
        print("УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ")
        print("=" * 60)
        print("1. Создать администратора")
        print("2. Показать всех пользователей")
        print("3. Изменить пароль пользователя")
        print("4. Удалить пользователя")
        print("5. Выйти")
        print("=" * 60)
        
        choice = input("\nВыберите действие (1-5): ").strip()
        
        if choice == "1":
            create_admin()
        elif choice == "2":
            list_users()
        elif choice == "3":
            change_password()
        elif choice == "4":
            delete_user()
        elif choice == "5":
            print("Выход...")
            break
        else:
            print("Некорректный выбор!")

if __name__ == "__main__":
    main()