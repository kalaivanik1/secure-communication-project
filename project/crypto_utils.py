# crypto_utils.py
# Caesar Cipher Encryption & Decryption

def encrypt_text(plain_text, key):
    encrypted_text = ""
    key = key % 26   # normalize key

    for char in plain_text:
        if char.isalpha():
            if char.isupper():
                encrypted_text += chr((ord(char) - 65 + key) % 26 + 65)
            else:
                encrypted_text += chr((ord(char) - 97 + key) % 26 + 97)
        else:
            encrypted_text += char

    return encrypted_text


def decrypt_text(cipher_text, key):
    decrypted_text = ""
    key = key % 26   # normalize key

    for char in cipher_text:
        if char.isalpha():
            if char.isupper():
                decrypted_text += chr((ord(char) - 65 - key) % 26 + 65)
            else:
                decrypted_text += chr((ord(char) - 97 - key) % 26 + 97)
        else:
            decrypted_text += char

    return decrypted_text
