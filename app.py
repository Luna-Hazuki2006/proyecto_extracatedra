import io
import base64
import numpy as np
import sympy as sp
import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title='Simulador de Puente Colgante')
templates = Jinja2Templates(directory='templates')
app.mount("/static", StaticFiles(directory="static"), name="static")


class ParametrosPuente(BaseModel):
    distancia_torres: float = 120.0
    altura_torres: float = 160.0
    punto_x: float = 20.0
    num_tirantes: int = 12


def calcular_y_graficar(params: ParametrosPuente):
    L = params.distancia_torres
    H = params.altura_torres
    x0 = params.punto_x
    mitad_L = L / 2.0

    x0 = max(-mitad_L, min(mitad_L, x0))
    x = sp.Symbol('x', real=True)
    cuatro_p = sp.Rational(mitad_L**2) / sp.Rational(H) if mitad_L.is_integer() and H.is_integer() else (mitad_L**2) / H
    p_val = cuatro_p / 4
    y_expr = (x ** 2) / cuatro_p
    dy_dx = sp.diff(y_expr, x)
    y0_val = float(y_expr.subs(x, x0))
    integrando = sp.sqrt(1 + dy_dx ** 2)
    longitud_derecha = float(sp.Integral(integrando, (x, 0, mitad_L)).evalf())
    longitud_total = longitud_derecha * 2

    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=110)

    x_vals = np.linspace(-mitad_L, mitad_L, 300)
    f_num = sp.lambdify(x, y_expr, 'numpy')
    y_vals = f_num(x_vals)

    ax.axhline(0, color='#334155', linewidth=3, label='Calzada (y = 0)')

    ax.plot([-mitad_L, -mitad_L], [0, H * 1.05], color='#1e293b', linewidth=5)
    ax.plot([mitad_L, mitad_L], [0, H * 1.05], color='#1e293b', linewidth=5)

    if params.num_tirantes > 0:
        x_tirantes = np.linspace(-mitad_L * 0.9, mitad_L * 0.9, params.num_tirantes)
        for xt in x_tirantes:
            yt = float(f_num(xt))
            ax.plot([xt, xt], [0, yt], color='#94a3b8', linestyle='--', linewidth=1)

    ax.plot(x_vals, y_vals, color='#dc2626', linewidth=2.5, label='Cable parabólico')

    ax.scatter([0], [0], color='#0f172a', zorder=5, label='Vértice (0, 0)')
    ax.scatter([x0], [y0_val], color='#2563eb', s=70, zorder=6, label=f'Punto P({round(x0, 4)}, {round(y0_val, 4)})')
    ax.plot([x0, x0], [0, y0_val], color='#2563eb', linestyle=':', linewidth=1.8)

    ax.set_title('Modelado Parabólico del Puente Colgante', fontsize=12, fontweight='bold')
    ax.set_xlabel('Distancia horizontal x (m)')
    ax.set_ylabel('Altura y (m)')
    ax.set_xlim(-mitad_L * 1.15, mitad_L * 1.15)
    ax.set_ylim(-H * 0.1, H * 1.2)
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.legend(loc='upper right', fontsize=8.5)

    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format='png')
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')

    return {
        'ecuacion': f'y = {sp.pretty(y_expr, use_unicode=False)}'.replace('\n', ' '),
        'ecuacion_latex': f'y = {sp.latex(y_expr)}',
        'valor_p': round(float(p_val), 4),
        'y0': round(y0_val, 2),
        'longitud_derecha': round(longitud_derecha, 2),
        'longitud_total': round(longitud_total, 2),
        'imagen': f'data:image/png;base64,{img_base64}'
    }


@app.get('/', response_class=HTMLResponse)
async def home(request: Request):
    datos_iniciales = calcular_y_graficar(ParametrosPuente())
    return templates.TemplateResponse(request, 'index.html', { 'datos': datos_iniciales })


@app.post('/api/simular')
async def simular(params: ParametrosPuente):

    resultado = calcular_y_graficar(params)
    return JSONResponse(content=resultado)