import getpass
import os
import datetime
import time
import openai
import json  # JSON modülü eklendi

# ========== SET YOUR OPENAI API KEY HERE ==========
openai.api_key = ""
# ==================================================

# JSON dosya yolları
USERS_FILE = "users.json"
VFS_FILE = "vfs.json"

# Başlangıç verileri
USERS = {
    "Kullanıcı": {
        "password": "TedKoleji",
        "wallpaper": (
            "########################################\n"
            "#                                      #\n"
            "#         TEDos'a hosgeldin!           #\n"
            "#                                      #\n"
            "########################################"
        )
    }
}

VFS = {
    "root": {
        "readme.txt": "Welcome to PyOS virtual file system."
    }
}

current_path = ["root"]
current_user = None

# ----------------- JSON Kaydet ve Yükle -----------------

def load_data():
    """JSON dosyalarından USERS ve VFS verilerini yükler."""
    global USERS, VFS
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            USERS = json.load(f)
    if os.path.exists(VFS_FILE):
        with open(VFS_FILE, "r", encoding="utf-8") as f:
            VFS = json.load(f)

def save_data():
    """USERS ve VFS verilerini JSON dosyalarına kaydeder."""
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(USERS, f, indent=4, ensure_ascii=False)
    with open(VFS_FILE, "w", encoding="utf-8") as f:
        json.dump(VFS, f, indent=4, ensure_ascii=False)

# ----------------- Temel Fonksiyonlar -----------------

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def get_current_dir():
    ptr = VFS
    for folder in current_path:
        ptr = ptr[folder]
    return ptr

def pause():
    input("\nPress Enter to continue...")

def show_wallpaper():
    clear()
    print(USERS[current_user]["wallpaper"])

def print_taskbar():
    now = datetime.datetime.now().strftime("%H:%M:%S")
    bar = f" User: {current_user} | Path: {'/'.join(current_path)} | Time: {now} "
    try:
        width = os.get_terminal_size().columns
    except OSError:
        width = 80
    if len(bar) < width:
        bar += "-" * (width - len(bar))
    print(bar)

def login():
    clear()
    print("=== PyOS Win Login ===")
    username = input("Username: ")
    try:
        password = getpass.getpass("Password: ")
    except Exception:
        password = input("Password: ")

    if username in USERS and USERS[username]["password"] == password:
        global current_user
        current_user = username
        return True
    else:
        print("Login failed.")
        pause()
        return False

# ----------------- File Explorer -----------------

def file_explorer():
    global current_path
    while True:
        show_wallpaper()
        print(f"\nFile Explorer - Current directory: {'/'.join(current_path)}\n")
        current_dir = get_current_dir()
        items = list(current_dir.keys())

        if not items:
            print("[Empty folder]")
        else:
            print("Contents:")
            print("-" * 40)
            for item in items:
                if isinstance(current_dir[item], dict):
                    print(f"📁  {item}")
                else:
                    print(f"📄  {item}")

        print("\nOptions:")
        print("1. Open Folder")
        print("2. Open File")
        print("3. Edit File")      # Yeni seçenek eklendi
        print("4. Go Up")
        print("5. Create Folder")
        print("6. Create File")
        print("7. Delete Item")
        print("8. Back to Main Menu")

        print_taskbar()
        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            folder = input("Enter folder name to open: ")
            if folder in current_dir and isinstance(current_dir[folder], dict):
                current_path.append(folder)
            else:
                print("Folder not found.")
                pause()

        elif choice == "2":
            filename = input("Enter file name to open: ")
            if filename in current_dir and not isinstance(current_dir[filename], dict):
                show_wallpaper()
                print(f"\n--- {filename} ---")
                print(current_dir[filename])
                pause()
            else:
                print("File not found.")
                pause()

        elif choice == "3":
            filename = input("Enter file name to edit: ")
            if filename in current_dir and not isinstance(current_dir[filename], dict):
                show_wallpaper()
                print(f"\n--- Editing {filename} ---")
                print("Current content:\n")
                print(current_dir[filename])
                print("\nEnter new content (existing content will be replaced):")
                new_content = input()
                current_dir[filename] = new_content
                save_data()  # Değişiklikleri kaydet
                print(f"{filename} has been updated.")
                pause()
            else:
                print("File not found.")
                pause()

        elif choice == "4":
            if len(current_path) > 1:
                current_path.pop()
            else:
                print("Already at root folder.")
                pause()

        elif choice == "5":
            folder = input("New folder name: ")
            if folder in current_dir:
                print("Item already exists.")
            else:
                current_dir[folder] = {}
                save_data()  # kaydet
                print("Folder created.")
            pause()

        elif choice == "6":
            filename = input("New file name: ")
            if filename in current_dir:
                print("Item already exists.")
                pause()
                continue
            content = input("Enter file content:\n")
            current_dir[filename] = content
            save_data()  # kaydet
            print("File created.")
            pause()

        elif choice == "7":
            item = input("Enter item name to delete: ")
            if item in current_dir:
                del current_dir[item]
                save_data()  # kaydet
                print(f"'{item}' deleted.")
            else:
                print("Item not found.")
            pause()

        elif choice == "8":
            break

        else:
            print("Invalid option.")
            pause()

# ----------------- Kullanıcı İşlemleri -----------------

def set_wallpaper():
    show_wallpaper()
    print("\nEnter new wallpaper text (multi-line, end with a single '.' on a new line):")
    lines = []
    while True:
        line = input()
        if line == ".":
            break
        lines.append(line)
    USERS[current_user]["wallpaper"] = "\n".join(lines)
    save_data()  # kaydet
    print("Wallpaper updated.")
    pause()

def change_password():
    print("=== Change Password ===")
    old_pw = getpass.getpass("Current password: ")
    if old_pw != USERS[current_user]["password"]:
        print("Incorrect current password.")
        pause()
        return
    new_pw = getpass.getpass("New password: ")
    confirm_pw = getpass.getpass("Confirm new password: ")
    if new_pw != confirm_pw:
        print("Passwords do not match.")
        pause()
        return
    USERS[current_user]["password"] = new_pw
    save_data()  # kaydet
    print("Password changed successfully.")
    pause()

def change_username():
    global current_user
    print("=== Change Username ===")
    new_username = input("New username: ")
    if new_username in USERS:
        print("Username already taken.")
        pause()
        return
    USERS[new_username] = USERS.pop(current_user)
    current_user = new_username
    save_data()  # kaydet
    print(f"Username changed from '{current_user}' to '{new_username}'.")
    pause()

def create_user():
    print("=== Create New User ===")
    username = input("New username: ")
    if username in USERS:
        print("User already exists.")
        pause()
        return
    password = getpass.getpass("New password: ")
    USERS[username] = {
        "password": password,
        "wallpaper": "=== Welcome to PyOS Win ==="
    }
    save_data()  # kaydet
    print(f"User '{username}' created.")
    pause()

def create_file_direct():
    show_wallpaper()
    current_dir = get_current_dir()
    filename = input("Enter new file name to create: ").strip()
    if filename in current_dir:
        print("File already exists.")
        pause()
        return
    content = input("Enter file content:\n")
    current_dir[filename] = content
    save_data()  # kaydet
    print(f"File '{filename}' created in current directory.")
    pause()

def show_time():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\nCurrent System Time: {now}")
    pause()

def create_note():
    show_wallpaper()
    current_dir = get_current_dir()
    note_name = input("Enter note file name (e.g. my_note.txt): ").strip()
    if note_name in current_dir and not isinstance(current_dir[note_name], dict):
        print("File already exists. Content will be appended.")
        current_dir[note_name] += input("Enter note content:\n") + "\n"
    else:
        content = input("Enter note content:\n")
        current_dir[note_name] = content + "\n"
        print(f"Note file '{note_name}' created.")
    save_data()  # kaydet
    pause()

def timer():
    show_wallpaper()
    try:
        total_seconds = int(input("Enter timer duration in seconds: ").strip())
    except ValueError:
        print("Invalid number.")
        pause()
        return
    for remaining in range(total_seconds, 0, -1):
        clear()
        print(f"Timer: {remaining} second(s) remaining...")
        time.sleep(1)
    clear()
    print("Time’s up!")
    pause()

# ----------------- AI Assistant -----------------

def ai_assistant():
    show_wallpaper()
    print("=== Advanced AI Assistant ===")
    print("Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            break
        try:
            response = openai.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": user_input}],
                max_tokens=150,
                temperature=0.7
            )
            reply = response.choices[0].message.content.strip()
            print(f"AI: {reply}")
        except Exception as e:
            print(f"AI: Sorry, I encountered an error: {e}")
    pause()

# ----------------- Main Menu -----------------

def main_menu():
    while True:
        show_wallpaper()
        print("\nMain Menu:")
        print("1. File Explorer")
        print("2. Create File")
        print("3. Set Wallpaper")
        print("4. Create User")
        print("5. Change Password")
        print("6. Change Username")
        print("7. Show Time")
        print("8. Timer")
        print("9. Create Note")
        print("10. AI Assistant")
        print("11. Logout")

        print_taskbar()
        choice = input("Choose an option (1-11): ").strip()

        if choice == "1":
            file_explorer()
        elif choice == "2":
            create_file_direct()
        elif choice == "3":
            set_wallpaper()
        elif choice == "4":
            create_user()
        elif choice == "5":
            change_password()
        elif choice == "6":
            change_username()
        elif choice == "7":
            show_time()
        elif choice == "8":
            timer()
        elif choice == "9":
            create_note()
        elif choice == "10":
            ai_assistant()
        elif choice == "11":
            print("Logging out...")
            pause()
            break
        else:
            print("Invalid option.")
            pause()

# ----------------- Program Başlangıcı -----------------

if __name__ == "__main__":
    load_data()  # JSON’dan verileri yükle
    while True:
        if login():
            main_menu()
