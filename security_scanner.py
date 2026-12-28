
import os
import json
from pathlib import Path

def check_file_permissions():
    print("\n[1] Checking File Permissions")
    for file in Path(".").rglob("*"):
        if file.is_file():
            try:
                permissions = oct(file.stat().st_mode)[-3:]
                print(f"{file}: permissions {permissions}")
            except OSError:
                print(f"Could not inspect: {file}")

def check_sensitive_files():
    print("\n[2] Checking for Sensitive Files")
    sensitive_names = [
        ".env",
        "credentials.json",
        "secrets.json",
        "id_rsa"
    ]

    found = False
    for name in sensitive_names:
        if Path(name).exists():
            print(f"[WARNING] Sensitive file found: {name}")
            found = True

    if not found:
        print("No common sensitive files found.")

def check_secrets_in_code():
    print("\n[3] Checking for Possible Hardcoded Secrets")
    keywords = ["password =", "api_key =", "secret_key ="]

    found = False
    for file in Path(".").rglob("*.py"):
        try:
            content = file.read_text(errors="ignore").lower()
            for keyword in keywords:
                if keyword in content:
                    print(f"[WARNING] Review {file}: possible {keyword.strip()}")
                    found = True
        except OSError:
            continue

    if not found:
        print("No matching hardcoded-secret patterns found.")

def main():
    print("================================")
    print(" CLOUD SECURITY SCANNER")
    print("================================")

    check_file_permissions()
    check_sensitive_files()
    check_secrets_in_code()

    print("\nSecurity scan completed.")

if __name__ == "__main__":
    main()
