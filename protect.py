"""Password-based file encryption and decryption utility.

Usage:
    python protect.py encrypt test_files/sample_note.txt
    python protect.py decrypt test_files/sample_note.txt.enc
    python protect.py hash test_files/sample_note.txt
"""
import argparse
import base64
import hashlib
import os
import sys
from getpass import getpass
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SALT_SIZE = 16
ITERATIONS = 600_000


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def derive_key(password, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


def encrypt_file(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    password = getpass("Enter password: ")
    if not password:
        print("Password cannot be empty.")
        return

    salt = os.urandom(SALT_SIZE)
    key = derive_key(password, salt)
    token = Fernet(key).encrypt(path.read_bytes())

    output = Path(str(path) + ".enc")
    output.write_bytes(salt + token)
    print(f"Encryption successful: {output}")


def decrypted_output_path(path):
    # sample_note.txt.enc -> sample_note.dec.txt
    if path.suffix == ".enc":
        original_name = path.name[:-4]
        original = Path(original_name)
        return path.with_name(original.stem + ".dec" + original.suffix)
    return path.with_name(path.stem + ".dec" + path.suffix)


def decrypt_file(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    encrypted_data = path.read_bytes()
    if len(encrypted_data) <= SALT_SIZE:
        print("Invalid encrypted file.")
        return

    salt = encrypted_data[:SALT_SIZE]
    token = encrypted_data[SALT_SIZE:]
    password = getpass("Enter password: ")
    key = derive_key(password, salt)

    try:
        plaintext = Fernet(key).decrypt(token)
    except InvalidToken:
        print("Wrong password or damaged file. No output file was created.")
        return

    output = decrypted_output_path(path)
    output.write_bytes(plaintext)
    print(f"Decryption successful: {output}")


def main():
    parser = argparse.ArgumentParser(
        description="Encrypt and decrypt files using a password."
    )
    parser.add_argument("command", choices=["encrypt", "decrypt", "hash"])
    parser.add_argument("file")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.is_file():
        sys.exit(f"File not found: {path}")

    if args.command == "hash":
        print(sha256_of(path), path)
    elif args.command == "encrypt":
        encrypt_file(path)
    else:
        decrypt_file(path)


if __name__ == "__main__":
    main()
