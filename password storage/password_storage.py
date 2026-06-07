from cryptography.fernet import Fernet
import os

FILE_NAME = "passwords_encrypted.txt"
KEY_FILE = "key.key"
MASTER_PASSWORD = "admin123"  # Change this to your secure master password


def generate_key():
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)

def load_key():
    if not os.path.exists(KEY_FILE):
        generate_key()
    with open(KEY_FILE, "rb") as f:
        return f.read()

fernet = Fernet(load_key())

def register_user():
    username = input("Enter your username: ")
    password = input("Enter your password: ")
    encrypted_password = fernet.encrypt(password.encode()).decode()

    with open(FILE_NAME, "a") as f:
        f.write(f"Username: {username}\nEncrypted Password: {encrypted_password}\n\n")
    print("✅ User registered with encrypted password!\n")

def delete_user():
    username_to_delete = input("Enter the username to delete: ")
    if not os.path.exists(FILE_NAME):
        print("⚠️ File not found.\n")
        return

    with open(FILE_NAME, "r") as file:
        lines = file.readlines()

    new_lines = []
    skip_next = False
    deleted = False

    for i in range(len(lines)):
        if skip_next:
            skip_next = False
            continue

        if lines[i].strip().startswith("Username:") and username_to_delete in lines[i]:
            skip_next = True  
            deleted = True
            continue
        new_lines.append(lines[i])

    with open(FILE_NAME, "w") as file:
        file.writelines(new_lines)

    if deleted:
        print("🗑️ User deleted successfully!\n")
    else:
        print("❌ Username not found.\n")

def view_users():
    entered_password = input("🔐 Enter master password to view credentials: ")
    if entered_password != MASTER_PASSWORD:
        print("❌ Access Denied! Wrong master password.\n")
        return

    if not os.path.exists(FILE_NAME):
        print("⚠️ No data found.\n")
        return

    with open(FILE_NAME, "r") as f:
        content = [line.strip() for line in f if line.strip() != ""]

    print("📁 Stored Users with Decrypted Passwords:")
    i = 0
    while i < len(content):
        try:
            if content[i].startswith("Username:") and content[i+1].startswith("Encrypted Password:"):
                username = content[i].split("Username: ")[1]
                encrypted_pass = content[i+1].split("Encrypted Password: ")[1]
                decrypted_pass = fernet.decrypt(encrypted_pass.encode()).decode()
                print(f"👤 Username: {username}, 🔑 Password: {decrypted_pass}")
                i += 2
            else:
                i += 1
        except Exception as e:
            print(f"⚠️ Skipped a corrupted entry: {e}")
            i += 1

def main():
    while True:
        print("\n=== Encrypted User Manager ===")
        print("1. Register User")
        print("2. View Saved Credentials (Decrypted)")
        print("3. Delete a User")
        print("4. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            register_user()
        elif choice == "2":
            view_users()
        elif choice == "3":
            delete_user()
        elif choice == "4":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Try again.")

if __name__ == "__main__":
    main()