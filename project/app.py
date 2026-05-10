from flask import Flask, render_template, request, redirect
from PIL import Image
from crypto_utils import encrypt_text, decrypt_text
import os, qrcode, socket

app = Flask(__name__)

# ---------- PATHS ----------
ENCRYPTED_TEXT_FILE = "static/secret.txt"
UPLOAD_IMAGE_PATH = "static/uploaded.png"
OUTPUT_IMAGE_PATH = "static/output.png"
QR_IMAGE_PATH = "static/secure_qr.png"

TAP_COUNT = 5   # 🔐 taps required to unlock


# ---------- UTILITY ----------
def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    finally:
        s.close()
    return ip


# ---------- STEGANOGRAPHY ----------
def hide_text_in_image(text):
    if not os.path.exists(UPLOAD_IMAGE_PATH):
        raise FileNotFoundError("Uploaded image not found")

    img = Image.open(UPLOAD_IMAGE_PATH).convert("RGB")
    pixels = img.load()

    text += "#####"
    index = 0

    if len(text) > img.width * img.height:
        raise ValueError("Message too large for image")

    for y in range(img.height):
        for x in range(img.width):
            if index < len(text):
                r, g, b = pixels[x, y]
                pixels[x, y] = (r, g, ord(text[index]))
                index += 1

    img.save(OUTPUT_IMAGE_PATH)


def extract_text_from_image():
    if not os.path.exists(OUTPUT_IMAGE_PATH):
        return ""

    img = Image.open(OUTPUT_IMAGE_PATH).convert("RGB")
    pixels = img.load()

    data = ""
    for y in range(img.height):
        for x in range(img.width):
            data += chr(pixels[x, y][2])
            if data.endswith("#####"):
                return data.replace("#####", "")
    return ""


def generate_qr_code():
    ip = get_local_ip()
    qr_url = f"http://{ip}:5000/secure-image"
    qrcode.make(qr_url).save(QR_IMAGE_PATH)


# ---------- ROUTES ----------

@app.route('/')
def home():
    return render_template('home.html')

# STEP 1 – Index
@app.route("/index")
def index():
    return render_template("index.html")


# STEP 2 – Encrypt Text
@app.route("/encrypt", methods=["POST"])
def encrypt():
    message = request.form["message"]
    key = int(request.form["key"])

    encrypted = encrypt_text(message, key)

    with open(ENCRYPTED_TEXT_FILE, "w") as f:
        f.write(encrypted)

    return render_template(
        "encrypted_text.html",
        original=message,
        encrypted=encrypted
    )


# STEP 3 – Upload Image
@app.route("/upload-image", methods=["GET", "POST"])
def upload_image():
    global TAP_COUNT

    if request.method == "POST":
        image = request.files["image"]
        TAP_COUNT = int(request.form["tap_count"])   # ✅ get taps

        if image.filename == "":
            return "No image selected"

        image.save(UPLOAD_IMAGE_PATH)

        with open(ENCRYPTED_TEXT_FILE) as f:
            encrypted_text = f.read()

        hide_text_in_image(encrypted_text)

        return redirect("/encrypted-image")

    return render_template("upload_image.html")



# STEP 4 – Encrypted Image Page
@app.route("/encrypted-image")
def encrypted_image():
    return render_template("encrypted_image.html")


# STEP 5 – Generate QR
@app.route("/generate-qr", methods=["POST"])
def generate_qr():
    generate_qr_code()
    return redirect("/qr-generated")


@app.route("/qr-generated")
def qr_generated():
    return render_template("qr_show.html")


# STEP 6 – Receiver Secure Image
@app.route("/secure-image")
def secure_image():
    return render_template(
        "qr_image.html",
        tap_count=TAP_COUNT
    )



# STEP 7 – Key Entry Page
@app.route("/qr-decrypt")
def qr_decrypt():
    return render_template("qr_page.html")


# STEP 8 – Decrypt
@app.route("/decrypt", methods=["POST"])
def decrypt():
    key = int(request.form["key"])
    hidden = extract_text_from_image()
    decrypted = decrypt_text(hidden, key)

    return render_template(
        "decrypt_result.html",
        hidden=hidden,
        decrypted=decrypted
    )


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
