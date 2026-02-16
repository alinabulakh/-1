import os

class Person:
    def __init__(self, name, role):
        self._name = name  
        self._role = role
    
    @property
    def name(self):
        return self._name
    
    @property
    def role(self):
        return self._role
    
    def __str__(self):
        return f"{self._role}: {self._name}"

class User(Person):
    def __init__(self, name):
        super().__init__(self, name, "пользователь")
        self._borrowed_books = []
    
    @property
    def borrowed_books(self):
        return self._borrowed_books.copy()
    def borrow_book(self, book_title):
        self._borrowed_books.append(book_title)
    
    def return_book(self, book_title):
        if book_title in self._borrowed_books:
            self._borrowed_books.remove(book_title)
            return True
        return False

class Librarian(Person):
    def __init__(self, name):
        super().__init__(self, name, "библиотекарь")

class Book:
    def __init__(self, title, author, is_available=True):
        self._title = title
        self._author = author
        self._is_available = is_available
        self._borrower = None
    
    @property
    def title(self):
        return self._title
    
    @property
    def author(self):
        return self._author
    
    @property
    def is_available(self):
        return self._is_available
    
    @property
    def borrower(self):
        return self._borrower
    
    def borrow(self, user_name):
        if self._is_available:
            self._is_available = False
            self._borrower = user_name
            return True
        return False
    
    def return_book(self):
        if not self._is_available:
            self._is_available = True
            self._borrower = None
            return True
        return False
    
    def __str__(self):
        status = "доступна" if self._is_available else f"выдана ({self._borrower})"
        return f"'{self._title}' - {self._author} [{status}]"

class LibrarySystem:
    def __init__(self):
        self._books = []
        self._users = []
        self._librarians = []
        self._current_user = None
        self.load_data()
    
    def load_data(self):
        """Загрузить данные из файлов"""
        if os.path.exists("books.txt"):
            with open("books.txt", "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        title, author, status, borrower = line.strip().split("|")
                        book = Book(title, author, status == "доступна")
                        if borrower != "None":
                            book._borrower = borrower
                            book._is_available = False
                        self._books.append(book)
       
        if os.path.exists("users.txt"):
            with open("users.txt", "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        role, name, books = line.strip().split("|")
                        if role == "пользователь":
                            user = User(name)
                            if books:
                                user._borrowed_books = books.split(",")
                            self._users.append(user)
                        elif role == "библиотекарь":
                            self._librarians.append(Librarian(name))
    
    def save_data(self):
        """Сохранить данные в файлы"""
        with open("books.txt", "w", encoding="utf-8") as f:
            for book in self._books:
                status = "доступна" if book.is_available else "выдана"
                borrower = book.borrower if book.borrower else "None"
                f.write(f"{book.title}|{book.author}|{status}|{borrower}\n")
        
        with open("users.txt", "w", encoding="utf-8") as f:
            for user in self._users:
                books_str = ",".join(user.borrowed_books)
                f.write(f"пользователь|{user.name}|{books_str}\n")
            for librarian in self._librarians:
                f.write(f"библиотекарь|{librarian.name}|\n")
    
    def register_user(self, name):
        user = User(name)
        self._users.append(user)
        return user
    
    def find_user(self, name):
        for user in self._users:
            if user.name.lower() == name.lower():
                return user
        return None
    
    def find_book(self, title):
        for book in self._books:
            if book.title.lower() == title.lower():
                return book
        return None
    
    def login(self, name, role):
        if role == "библиотекарь":
            for librarian in self._librarians:
                if librarian.name.lower() == name.lower():
                    self._current_user = librarian
                    return True
            self._current_user = Librarian(name)
            self._librarians.append(self._current_user)
            return True
        
        elif role == "пользователь":
            user = self.find_user(name)
            if user:
                self._current_user = user
                return True
            self._current_user = self.register_user(name)
            return True
        
        return False
    
    def librarian_menu(self):
        while True:
            print("\nМеню библиотекаря:")
            print("1. Добавить книгу")
            print("2. Удалить книгу")
            print("3. Зарегистрировать пользователя")
            print("4. Список пользователей")
            print("5. Список книг")
            print("0. Выйти")
            
            choice = input("Выбор: ")
            
            if choice == "0":
                break
            elif choice == "1":
                title = input("Название: ")
                author = input("Автор: ")
                self._books.append(Book(title, author))
                print("Книга добавлена!")
            elif choice == "2":
                title = input("Название книги для удаления: ")
                for i, book in enumerate(self._books):
                    if book.title == title and book.is_available:
                        del self._books[i]
                        print("Книга удалена!")
                        break
                else:
                    print("Книга не найдена или выдана!")
            elif choice == "3":
                name = input("Имя пользователя: ")
                self.register_user(name)
                print("Пользователь зарегистрирован!")
            elif choice == "4":
                print("\nСписок пользователей:")
                for user in self._users:
                    print(f"- {user.name}")
                    if user.borrowed_books:
                        print(f"  Взятые книги: {', '.join(user.borrowed_books)}")
            elif choice == "5":
                print("\nСписок книг:")
                for book in self._books:
                    print(f"- {book}")
            else:
                print("Неверный выбор!")
    
    def user_menu(self):
        while True:
            print("\nМеню пользователя:")
            print("1. Доступные книги")
            print("2. Взять книгу")
            print("3. Вернуть книгу")
            print("4. Мои книги")
            print("0. Выйти")
            
            choice = input("Выбор: ")
            
            if choice == "0":
                break
            elif choice == "1":
                print("\nДоступные книги:")
                available = [b for b in self._books if b.is_available]
                if available:
                    for book in available:
                        print(f"- '{book.title}' - {book.author}")
                else:
                    print("Нет доступных книг")
            elif choice == "2":
                title = input("Название книги: ")
                book = self.find_book(title)
                if book and book.is_available:
                    book.borrow(self._current_user.name)
                    self._current_user.borrow_book(title)
                    print("Книга взята!")
                else:
                    print("Книга не найдена или уже выдана!")
            elif choice == "3":
                if not self._current_user.borrowed_books:
                    print("Нет взятых книг")
                else:
                    print("Ваши книги:")
                    for i, title in enumerate(self._current_user.borrowed_books, 1):
                        print(f"{i}. {title}")
                    try:
                        idx = int(input("Номер для возврата: ")) - 1
                        if 0 <= idx < len(self._current_user.borrowed_books):
                            title = self._current_user.borrowed_books[idx]
                            book = self.find_book(title)
                            if book:
                                book.return_book()
                                self._current_user.return_book(title)
                                print("Книга возвращена!")
                    except:
                        print("Ошибка!")
            elif choice == "4":
                if self._current_user.borrowed_books:
                    print("Ваши книги:")
                    for title in self._current_user.borrowed_books:
                        print(f"- {title}")
                else:
                    print("Нет взятых книг")
            else:
                print("Неверный выбор!")
    
    def run(self):
        print("БИБЛИОТЕЧНАЯ СИСТЕМА")
        
        while not self._current_user:
            print("\nВыберите роль:")
            print("1. Библиотекарь")
            print("2. Пользователь")
            print("0. Выход")
            
            role_choice = input("Выбор: ")
            
            if role_choice == "0":
                return
            elif role_choice in ["1", "2"]:
                name = input("Ваше имя: ")
                role = "библиотекарь" if role_choice == "1" else "пользователь"
                if self.login(name, role):
                    print(f"Добро пожаловать, {name}!")
                else:
                    print("Ошибка!")
            else:
                print("Неверный выбор!")
        
        if self._current_user.role == "библиотекарь":
            self.librarian_menu()
        else:
            self.user_menu()
        
        self.save_data()
        print("Данные сохранены!")

system = LibrarySystem()
system._librarians.append(Librarian("Иван"))
system._users.append(User("Алина"))
system._books.append(Book("Мастер и Маргарита", "Булгаков"))
system._books.append(Book("Преступление и наказание", "Достоевский"))
system._books.append(Book("Буратино", "Лев Толстой"))
system.save_data()
    
system = LibrarySystem()
system.run()
