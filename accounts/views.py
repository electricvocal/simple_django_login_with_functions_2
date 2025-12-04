import re
from django.shortcuts import render, redirect
from django.http import HttpResponse
from pathlib import Path
from django.conf import settings

USERS_FILE = Path(settings.BASE_DIR) / "users.txt"

USER_REGEX = re.compile(
    r'\(\s*(?P<username>[^,]+)\s*,\s*(?P<email>[^,]+)\s*,\s*(?P<password>[^,]+)\s*,\s*(?P<sub>[^)]+)\s*\)'
)

def ensure_users_file():
    if not USERS_FILE.exists():
        USERS_FILE.write_text("")

def parse_user_line(line):
    m = USER_REGEX.search(line)
    if not m:
        return None
    return {
        "username": m.group("username").strip().strip('"').strip("'"),
        "email": m.group("email").strip().strip('"').strip("'"),
        "password": m.group("password").strip().strip('"').strip("'"),
        "subscription": m.group("sub").strip().strip('"').strip("'"),
    }

def read_all_users():
    ensure_users_file()
    users = []
    for line in USERS_FILE.read_text(encoding='utf-8').splitlines():
        parsed = parse_user_line(line)
        if parsed:
            users.append(parsed)
    return users

def append_user(username, email, password, subscription="basic"):
    ensure_users_file()
    line = f"({username}, {email}, {password}, {subscription})\n"
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(line)

def home(request):
    return redirect("login")

def register_view(request):
    message = ""
    if request.method == "POST":
        username = request.POST.get("username","").strip()
        email = request.POST.get("email","").strip()
        password = request.POST.get("password","").strip()

        if not username or not email or not password:
            message = "Todos los campos son obligatorios."
        else:
            users = read_all_users()
            dup = next((u for u in users if u["username"]==username or u["email"]==email), None)
            if dup:
                message = "El usuario o email ya existe."
            else:
                append_user(username, email, password, "basic")
                return render(request, "register.html", {"message": "Registro exitoso.", "success": True})

    return render(request, "register.html", {"message": message})


def login_view(request):
    message = ""
    if request.method == "POST":
        identifier = request.POST.get("identifier","").strip()
        password = request.POST.get("password","").strip()
        users = read_all_users()

        found = None
        for u in users:
            if (u["username"] == identifier or u["email"] == identifier) and u["password"] == password:
                found = u
                break

        if found:
            request.session['username'] = found["username"]
            request.session['subscription'] = found["subscription"]
            return redirect("dashboard")
        else:
            message = "Credenciales inválidas."

    return render(request, "login.html", {"message": message})


def dashboard(request):
    username = request.session.get("username")
    subscription = request.session.get("subscription")

    if not username:
        return redirect("login")

    return render(request, "dashboard.html", {
        "username": username,
        "subscription": subscription
    })


def logout_view(request):
    request.session.flush()
    return redirect("login")


# ------------------------------------------------------------
#  FUNCIÓN A (presupuesto sueldos)
# ------------------------------------------------------------

def calc_presupuesto_view(request):
    resultado = None

    # Primer POST → cantidad de puestos
    if request.method == "POST" and "cantidad_puestos" in request.POST and "sueldo_0" not in request.POST:
        cantidad = int(request.POST.get("cantidad_puestos", "0"))
        return render(request, "funcion_a.html", {
            "cantidad": cantidad,
            "indices": range(cantidad)
        })

    # Segundo POST → cálculo de sueldos
    elif request.method == "POST" and "sueldo_0" in request.POST:
        try:
            cantidad = int(request.POST.get("cantidad_puestos"))
            total = 0

            for i in range(cantidad):
                sueldo = float(request.POST.get(f"sueldo_{i}", "0"))
                cant = int(request.POST.get(f"cant_{i}", "0"))
                total += sueldo * cant

            resultado = f"Presupuesto total: ${total}"
        except:
            resultado = "Error en los datos."

    return render(request, "funcion_a.html", {
        "resultado": resultado,
        "cantidad": None,
        "indices": []
    })


# ------------------------------------------------------------
#  FUNCIÓN B (área o volumen)
# ------------------------------------------------------------

def calc_geometria_view(request):
    resultado = None
    tipo = request.GET.get("tipo", "")  # rectangulo o prisma

    if request.method == "POST":
        tipo = request.POST.get("tipo")

        try:
            largo = float(request.POST.get("largo"))
            ancho = float(request.POST.get("ancho"))

            if tipo == "rectangulo":
                resultado = f"Área del rectángulo = {largo * ancho}"

            elif tipo == "prisma":
                alto = float(request.POST.get("alto"))
                resultado = f"Volumen del prisma = {largo * ancho * alto}"

        except:
            resultado = "Error en los datos ingresados."

    return render(request, "funcion_b.html", {
        "tipo": tipo,
        "resultado": resultado
    })
