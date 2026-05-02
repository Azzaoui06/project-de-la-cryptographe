from flask import Flask, render_template, request
import re

app = Flask(__name__)

def mod(n, m):
    return ((n % m) + m) % m

# César
def cesar_chiffrer(message, cle):
    resultat = ""
    cle = int(cle)

    for lettre in message.upper():
        if "A" <= lettre <= "Z":
            code = ord(lettre) - 65
            resultat += chr(mod(code + cle, 26) + 65)
        else:
            resultat += lettre

    return resultat

def cesar_dechiffrer(message, cle):
    return cesar_chiffrer(message, -int(cle))


# Vigenère
def vigenere_chiffrer(message, cle):
    resultat = ""
    cle = cle.upper()
    j = 0

    for lettre in message.upper():
        if "A" <= lettre <= "Z":
            code = ord(lettre) - 65
            decalage = ord(cle[j % len(cle)]) - 65
            resultat += chr(mod(code + decalage, 26) + 65)
            j += 1
        else:
            resultat += lettre

    return resultat

def vigenere_dechiffrer(message, cle):
    resultat = ""
    cle = cle.upper()
    j = 0

    for lettre in message.upper():
        if "A" <= lettre <= "Z":
            code = ord(lettre) - 65
            decalage = ord(cle[j % len(cle)]) - 65
            resultat += chr(mod(code - decalage, 26) + 65)
            j += 1
        else:
            resultat += lettre

    return resultat


# Hill dynamique
def inverse_mod_26(n):
    for i in range(1, 26):
        if (n * i) % 26 == 1:
            return i
    return None

def hill_chiffrer(message, a, b, c, d):
    a, b, c, d = int(a), int(b), int(c), int(d)

    message = "".join([x for x in message.upper() if "A" <= x <= "Z"])

    if len(message) % 2 != 0:
        message += "X"

    resultat = ""

    for i in range(0, len(message), 2):
        x = ord(message[i]) - 65
        y = ord(message[i + 1]) - 65

        r1 = mod(a * x + b * y, 26)
        r2 = mod(c * x + d * y, 26)

        resultat += chr(r1 + 65)
        resultat += chr(r2 + 65)

    return resultat

def hill_dechiffrer(message, a, b, c, d):
    a, b, c, d = int(a), int(b), int(c), int(d)

    det = mod(a * d - b * c, 26)
    inv_det = inverse_mod_26(det)

    if inv_det is None:
        return "Erreur : matrice non inversible."

    inv_a = mod(d * inv_det, 26)
    inv_b = mod(-b * inv_det, 26)
    inv_c = mod(-c * inv_det, 26)
    inv_d = mod(a * inv_det, 26)

    message = "".join([x for x in message.upper() if "A" <= x <= "Z"])

    resultat = ""

    for i in range(0, len(message), 2):
        x = ord(message[i]) - 65
        y = ord(message[i + 1]) - 65

        r1 = mod(inv_a * x + inv_b * y, 26)
        r2 = mod(inv_c * x + inv_d * y, 26)

        resultat += chr(r1 + 65)
        resultat += chr(r2 + 65)

    return resultat


# RSA
def pgcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a

def inverse_modulo(e, phi):
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d

def puissance_modulo(base, exp, mod):
    res = 1
    for _ in range(exp):
        res = (res * base) % mod
    return res

def rsa_chiffrer(message, p, q, e):
    p, q, e = int(p), int(q), int(e)
    n = p * q

    res = []
    for c in message:
        res.append(str(puissance_modulo(ord(c), e, n)))

    return " ".join(res)

def rsa_dechiffrer(message, p, q, e):
    p, q, e = int(p), int(q), int(e)
    n = p * q
    phi = (p - 1) * (q - 1)
    d = inverse_modulo(e, phi)

    nums = re.findall(r"\d+", message)
    resultat = ""

    for num in nums:
        ascii_val = puissance_modulo(int(num), d, n)
        resultat += chr(ascii_val)

    return resultat


@app.route("/", methods=["GET", "POST"])
def index():
    resultat = ""
    methode_utilisee = "Aucune méthode utilisée."

    if request.method == "POST":
        methode = request.form["methode"]
        action = request.form["action"]
        message = request.form["message"]
        cle = request.form.get("cle", "")

        a = request.form.get("a", 0)
        b = request.form.get("b", 0)
        c = request.form.get("c", 0)
        d = request.form.get("d", 0)

        p = request.form.get("p", 0)
        q = request.form.get("q", 0)
        e = request.form.get("e", 0)

        if methode == "cesar":
            methode_utilisee = "César"
            resultat = cesar_chiffrer(message, cle) if action=="chiffrer" else cesar_dechiffrer(message, cle)

        elif methode == "vigenere":
            methode_utilisee = "Vigenère"
            resultat = vigenere_chiffrer(message, cle) if action=="chiffrer" else vigenere_dechiffrer(message, cle)

        elif methode == "hill":
            methode_utilisee = "Hill (matrice personnalisée)"
            resultat = hill_chiffrer(message, a, b, c, d) if action=="chiffrer" else hill_dechiffrer(message, a, b, c, d)

        elif methode == "rsa":
            methode_utilisee = "RSA"
            resultat = rsa_chiffrer(message, p, q, e) if action=="chiffrer" else rsa_dechiffrer(message, p, q, e)

    return render_template("index.html", resultat=resultat, methode=methode_utilisee)


if __name__ == "__main__":
    app.run(debug=True)