from collections import UserDict
from datetime import datetime, timedelta
import re

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Phone(Field):
    def __init__(self, value):
        # Валідація: рівно 10 цифр
        if not re.fullmatch(r'\d{10}', value):
            raise ValueError("Phone number must contain exactly 10 digits")
        super().__init__(value)

class Record:
    def __init__(self, name, birthday=None):
        self.name = name
        self.phones = []
        self.birthday = birthday

    # remove_phone тепер працює стабільно як з рядками, так і з об'єктами
    def remove_phone(self, phone_number):
        original_len = len(self.phones)
        self.phones = [p for p in self.phones if p.value != phone_number]
        if len(self.phones) == original_len:
            raise ValueError("Phone number not found")

    def edit_phone(self, old_phone, new_phone):
        for i, phone in enumerate(self.phones):
            if phone.value == old_phone:
                # Створюємо новий об'єкт Phone (він автоматично пройде валідацію)
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError("Phone number not found")

class AddressBook(UserDict):
    def delete(self, name):
        # Більш інформативна помилка для інтерфейсу користувача
        if name not in self.data:
            raise ValueError(print(f"Contact {name} not found."))
        del self.data[name]

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming_birthdays = []

        for record in self.data.values():
            if not record.birthday or not record.birthday.value:
                continue

            birthday = record.birthday.value
            
            # Спроба встановити день народження на поточний рік
            try:
                birthday_this_year = birthday.replace(year=today.year)
            except ValueError:
                # Обробка 29 лютого для невисокосного року (переносимо на 1 березня)
                birthday_this_year = birthday.replace(year=today.year, month=3, day=1)

            # Якщо день народження вже минув у цьому році
            if birthday_this_year < today:
                try:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)
                except ValueError:
                    # Якщо наступний рік знову не високосний (для 29 лютого)
                    birthday_this_year = birthday.replace(year=today.year + 1, month=3, day=1)

            delta_days = (birthday_this_year - today).days

            # Перевірка, чи святкування відбудеться протягом наступних 7 днів
            if 0 <= delta_days <= 7:
                congratulation_date = birthday_this_year

                # Перенесення на понеділок, якщо припадає на вихідні
                if congratulation_date.weekday() == 5:    # Субота
                    congratulation_date += timedelta(days=2)
                elif congratulation_date.weekday() == 6:  # Неділя
                    congratulation_date += timedelta(days=1)

                upcoming_birthdays.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                })

        return upcoming_birthdays