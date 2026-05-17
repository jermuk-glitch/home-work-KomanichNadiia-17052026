import re
from datetime import datetime, timedelta
from collections import defaultdict

#  ДЕКОРАТОР ДЛЯ ОБРОБКИ ПОМИЛОК 

def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except IndexError:
            return "Error: Enter user name and the required information (e.g., phone or birthday)."
        except KeyError as e:
            return f"Error: Contact with name {e} not found."
        except Exception as e:
            return f"An unexpected error occurred: {e}"
    return inner

#  КЛАСИ ДЛЯ СТРУКТУРИ ДАНИХ 

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    def __init__(self, value):
        if not value:
            raise ValueError("Error: Name cannot be empty.")
        super().__init__(value)


class Phone(Field):
    def __init__(self, value):
        # Валідація: телефон має складатися рівно з 10 цифр
        if not re.fullmatch(r'\d{10}', value):
            raise ValueError("Error: Phone number must contain exactly 10 digits.")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            # Валідація: перевірка формату DD.MM.YYYY
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Error: Birthday must be in DD.MM.YYYY format.")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_number):
        self.phones.append(Phone(phone_number))

    def remove_phone(self, phone_number):
        phone_to_remove = self.find_phone(phone_number)
        if phone_to_remove:
            self.phones.remove(phone_to_remove)
        else:
            raise ValueError(f"Phone {phone_number} not found.")

    def edit_phone(self, old_phone, new_phone):
        phone_to_edit = self.find_phone(old_phone)
        if not phone_to_edit:
            raise ValueError(f"Phone {old_phone} not found.")
        
        # Створення нового об'єкта Phone автоматично запустить валідацію 10 цифр
        new_phone_obj = Phone(new_phone)
        self.phones[self.phones.index(phone_to_edit)] = new_phone_obj

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None

    def add_birthday(self, birthday_string):
        self.birthday = Birthday(birthday_string)

    def __str__(self):
        birthday_str = f", birthday: {self.birthday}" if self.birthday else ""
        phones_str = '; '.join(p.value for p in self.phones)
        return f"Contact name: {self.name.value}, phones: {phones_str}{birthday_str}"


class AddressBook(dict):
    def add_record(self, record):
        self[record.name.value] = record

    def find(self, name):
        return self.get(name)

    def delete(self, name):
        if name in self:
            del self[name]
        else:
            raise KeyError(name)

    def get_upcoming_birthdays(self):
        upcoming_birthdays = defaultdict(list)
        today = datetime.today().date()
        
        for record in self.values():
            if not record.birthday:
                continue
            
            birthday_this_year = record.birthday.replace(year=today.year)
            
            # Якщо день народження вже пройшов цього року, дивимось на наступний рік
            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)
            
            # Перевіряємо, чи день народження припадає на наступні 7 днів
            days_until = (birthday_this_year - today).days
            if 0 <= days_until <= 7:
                # Якщо припадає на вихідні, переносимо на понеділок
                congratulation_date = birthday_this_year
                if congratulation_date.weekday() == 5:  # Субота
                    congratulation_date += timedelta(days=2)
                elif congratulation_date.weekday() == 6:  # Неділя
                    congratulation_date += timedelta(days=1)
                
                upcoming_birthdays[congratulation_date].append(record.name.value)
        
        # Форматуємо результат для виведення
        result = []
        for date in sorted(upcoming_birthdays.keys()):
            names = ", ".join(upcoming_birthdays[date])
            result.append(f"{date.strftime('%d.%m.%Y')} ({date.strftime('%A')}): {names}")
            
        return result

#  ФУНКЦІЇ-ОБРОБНИКИ КОМАНД = "

def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


@input_error
def add_contact(args, book: AddressBook):
    if len(args) < 2:
        raise IndexError
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args, book: AddressBook):
    if len(args) < 3:
        raise ValueError("Error: Give me name, old phone and new phone please.")
    name, old_phone, new_phone = args[:3]
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    record.edit_phone(old_phone, new_phone)
    return f"Phone number changed from {old_phone} to {new_phone} for contact {name}."


@input_error
def show_phone(args, book: AddressBook):
    if len(args) < 1:
        raise IndexError
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    phones = ", ".join(p.value for p in record.phones)
    return f"Phones for {name}: {phones if phones else 'No phones saved'}"


@input_error
def show_all(book: AddressBook):
    if not book:
        return "Address book is empty."
    return "\n".join(str(record) for record in book.values())


@input_error
def add_birthday(args, book: AddressBook):
    if len(args) < 2:
        raise IndexError
    name, birthday_str = args[:2]
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    record.add_birthday(birthday_str)
    return f"Birthday added for contact {name}."


@input_error
def show_birthday(args, book: AddressBook):
    if len(args) < 1:
        raise IndexError
    name = args[0]
    record = book.find(name)
    if record is None:
        raise KeyError(name)
    if not record.birthday:
        return f"Contact {name} doesn't have a birthday set."
    return f"{name}'s birthday is {record.birthday}"


@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays in the next 7 days."
    return "Upcoming birthdays next week:\n" + "\n".join(upcoming)

def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ").strip()
        if not user_input:
            continue
            
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()