# Task 4 – File Protection Utility

A Python command-line utility that encrypts and decrypts files using a password.

## Features
- PBKDF2HMAC with SHA-256, a random 16-byte salt, and 600,000 iterations.
- Fernet authenticated encryption from the `cryptography` library.
- Stores the salt at the beginning of each encrypted file, followed by the Fernet token.
- Handles an incorrect password without creating a decrypted output file.
- Provides SHA-256 hashing to verify file integrity.

## Requirements
- Python 3
- `cryptography`

Install the dependency:

```bash
python -m pip install cryptography
```

## How to run

Run commands from this project folder.

Encrypt a file:

```bash
python protect.py encrypt test_files/sample_note.txt
```

Decrypt the encrypted file:

```bash
python protect.py decrypt test_files/sample_note.txt.enc
```

The decrypted output is saved as `sample_note.dec.txt`.

Show a SHA-256 hash:

```bash
python protect.py hash test_files/sample_note.txt
```

When prompted, enter the same test password for decryption. Password characters may not appear while typing; this is normal.

## File format
Each encrypted file contains:

1. 16 random bytes used as the salt.
2. The Fernet token containing authenticated encrypted data.

The key is derived from the entered password and salt using PBKDF2HMAC-SHA256 (32-byte key, 600,000 iterations), then URL-safe Base64 encoded for Fernet.

## Test files and SHA-256 verification
The `test_files/` directory contains a text file, an image, and a CSV file. `SHA256SUMS.txt` lists the SHA-256 hash of each original test file.

For each file:
1. Run the `hash` command on the original.
2. Encrypt it.
3. Decrypt the `.enc` file.
4. Run the `hash` command on the decrypted `.dec` file.
5. Confirm that the original and decrypted SHA-256 values are identical.

Example:

```bash
python protect.py hash test_files/sample_note.txt
python protect.py hash test_files/sample_note.dec.txt
```

A matching SHA-256 hash demonstrates that the decrypted file is byte-for-byte identical to the original.

## Wrong-password test
Try decrypting an encrypted file with a different password. The program displays an error and does not create a decrypted output file.

## Security notes
- Do not store passwords or derived keys in the source code.
- Do not upload personal or confidential files.
- Do not overwrite the original files; decrypted files are written separately.
