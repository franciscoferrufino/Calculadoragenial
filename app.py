import streamlit as st
from fractions import Fraction
import base64
import os

# --------- Helper para fracciones ----------
def frac_str(q: Fraction) -> str:
    if q.denominator == 1:
        return str(q.numerator)
    return f"{q.numerator}/{q.denominator}"

# --------- Funciones de álgebra lineal ----------
def format_matrix(M, pivotes=[]):
    texto = []
    for i, fila in enumerate(M):
        fila_str = []
        for j, val in enumerate(fila):
            s = frac_str(val)
            if (i,j) in pivotes:
                s = f"[{s}]"
            fila_str.append(s)
        texto.append("   ".join(fila_str))
    return "\n".join(texto)

# --------- GAUSS ESCALONADO (triangular superior) ----------
def gauss_escalonado(M):
    n = len(M)
    m = len(M[0])
    A = [fila[:] for fila in M]
    pasos = ["Matriz inicial:\n" + format_matrix(A)]
    pivotes = []

    fila = 0
    for col in range(m-1):
        if fila >= n: break
        # Buscar pivote
        piv = None
        for i in range(fila, n):
            if A[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != fila:
            A[fila], A[piv] = A[piv], A[fila]
            pasos.append(f"↔ Intercambio F{fila+1} ↔ F{piv+1}:\n" + format_matrix(A, pivotes))
        pivotes.append((fila,col))
        # Eliminar debajo
        for i in range(fila+1, n):
            factor = A[i][col] / A[fila][col]
            if factor != 0:
                A[i] = [A[i][j] - factor*A[fila][j] for j in range(m)]
                pasos.append(f"F{i+1} → F{i+1} - ({frac_str(factor)})·F{fila+1}:\n" + format_matrix(A, pivotes))
        fila += 1

    return pasos, A, pivotes

# --------- GAUSS-JORDAN (RREF) ----------
def gauss_jordan(M):
    n = len(M)
    m = len(M[0])
    A = [fila[:] for fila in M]
    pasos = ["Matriz inicial:\n" + format_matrix(A)]
    pivotes = []
    r = 0
    for c in range(m-1):
        if r >= n: break
        piv = None
        for i in range(r, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[r], A[piv] = A[piv], A[r]
            pasos.append(f"↔ Intercambio F{r+1} ↔ F{piv+1}:\n" + format_matrix(A, pivotes))
        k = A[r][c]
        if k != 1:
            A[r] = [x / k for x in A[r]]
            pasos.append(f"F{r+1} → (1/{frac_str(k)})·F{r+1}:\n" + format_matrix(A, pivotes))
        for i in range(n):
            if i == r: continue
            factor = A[i][c]
            if factor != 0:
                A[i] = [A[i][j] - factor*A[r][j] for j in range(m)]
                pasos.append(f"F{i+1} → F{i+1} - ({frac_str(factor)})·F{r+1}:\n" + format_matrix(A, pivotes))
        pivotes.append((r,c))
        r += 1
    return pasos, A, pivotes

# --------- Resolver sistema y solución general ----------
def resolver_sistema(M):
    pasos, R, pivotes = gauss_jordan(M)
    texto = "\n\n".join(pasos)
    texto += "\n\n✅ Matriz final (RREF):\n" + format_matrix(R, pivotes)

    n = len(R)
    m = len(R[0])
    basic_vars = []
    pivot_cols = []

    for i in range(n):
        for j in range(m-1):
            if R[i][j] != 0:
                pivot_cols.append(j)
                basic_vars.append(f"x{j+1}")
                break

    free_vars = [f"x{j+1}" for j in range(m-1) if j not in pivot_cols]

    texto += f"\n\nVariables básicas: {', '.join(basic_vars) if basic_vars else 'Ninguna'}"
    texto += f"\nVariables libres: {', '.join(free_vars) if free_vars else 'Ninguna'}"

    # Solución general parametrizada
    if free_vars:
        solution = [0]*(m-1)
        param_dict = {f"x{j+1}": f"t{idx+1}" for idx,j in enumerate([j for j in range(m-1) if j not in pivot_cols])}
        for i in range(n-1,-1,-1):
            row = R[i]
            pivot_col = next((j for j,v in enumerate(row[:-1]) if v != 0), None)
            if pivot_col is not None:
                val = row[-1]
                for j in range(pivot_col+1, m-1):
                    if row[j] != 0 and f"x{j+1}" in param_dict:
                        val -= row[j]*Fraction(1)  # placeholder simbólico
                solution[pivot_col] = val

        texto += "\n\nSolución general (parametrizada):"
        for j in range(m-1):
            xj = f"x{j+1}"
            if xj in param_dict:
                texto += f"\n{xj} = {param_dict[xj]}"
            else:
                fila_piv = next((i for i in range(n) if R[i][j]==1), None)
                if fila_piv is not None:
                    texto += f"\n{xj} = {frac_str(R[fila_piv][-1])}"
                else:
                    texto += f"\n{xj} = 0"
    else:
        texto += "\n\n✅ Sistema consistente con única solución:"
        for i in range(len(pivot_cols)):
            x = f"x{i+1}"  # ← corregido, sin walrus
            texto += f"\n{x} = {frac_str(R[i][-1])}"

    return texto

# --------- INTERFAZ WEB ---------
st.set_page_config(page_title="Calculadora de Álgebra Lineal", page_icon="🧮", layout="wide")

def set_background(png_file):
    dir_path = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(dir_path, png_file)
    with open(file_path, "rb") as f:
        data = f.read()
    b64 = base64.b64encode(data).decode()
    css = f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{b64}");
        background-size: contain;
        background-repeat: no-repeat;
        background-position: center;
        background-attachment: fixed;
        background-color: #ffffff;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

set_background("fondo.png")  # coloca tu imagen en la misma carpeta

# --- Estilos personalizados ---
st.markdown("""
<style>
input { color: black !important; background-color: rgba(255,255,255,0.9) !important; border: 1px solid #333; border-radius: 8px; padding: 8px !important; font-size: 16px !important; text-align: center;}
label, .stMarkdown, .stTextInput label { color: black !important; font-weight: bold;}
.stApp { color: black !important; }
</style>
""", unsafe_allow_html=True)

st.title("🧮 Calculadora de Álgebra Lineal")
st.write("Con operaciones de **Gauss Escalonado**, **Gauss-Jordan (RREF)** y solución general parametrizada.")

col1, col2 = st.columns(2)
with col1:
    filas = st.number_input("Número de filas", min_value=1, max_value=10, value=3)
with col2:
    columnas = st.number_input("Número de columnas", min_value=1, max_value=10, value=3)

st.subheader("Introduce la matriz")
inputs = []
for i in range(filas):
    cols = st.columns(columnas)
    fila = []
    for j in range(columnas):
        val = cols[j].text_input(label="", value="0", key=f"cell_{i}_{j}", placeholder=f"{i+1},{j+1}")
        try:
            fila.append(Fraction(val))
        except:
            fila.append(Fraction(0))
    inputs.append(fila)

st.subheader("Operaciones disponibles")
b1, b2, b3, b4 = st.columns(4)

if b1.button("📋 Mostrar Matriz"):
    st.code(format_matrix(inputs), language="text")

if b2.button("📐 Gauss Escalonado"):
    pasos, U, pivotes = gauss_escalonado(inputs)
    for paso in pasos:
        st.code(paso, language="text")
    st.success("✅ Matriz escalonada (triangular superior):")
    st.code(format_matrix(U, pivotes), language="text")

if b3.button("⚡ Gauss-Jordan"):
    pasos, R, pivotes = gauss_jordan(inputs)
    for paso in pasos:
        st.code(paso, language="text")
    st.success("✅ Matriz final (RREF):")
    st.code(format_matrix(R, pivotes), language="text")

if b4.button("📝 Ver Resultado Final"):
    resultado = resolver_sistema(inputs)
    st.code(resultado, language="text")







