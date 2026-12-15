import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# 0 es libre 
# 1 es obstaculo 
# 2 es el pueblo
# 3 es origen 
# 4 es destino
# 5 es zona humanitaria

def mapa_original():
    #mapa 
    grid = np.zeros((10, 10), dtype=int)
    grid[4, :] = 1 
    grid[7, 1:4] = 1
    grid[2, 1] = 1
    grid[6, 8] = 1
    grid[0, 9] = 1
    grid[4, 7] = 0
    grid[3:6, 3:6] = 2

    #origen y destino 
    grid[0, 4] = 3
    grid[9, 4] = 4

    return grid

def mapa_actualizado(grid): 
    grid = grid.copy()
    # zona humanitaria 
    grid[3:6, 3:6] = 5  
    return grid 

def construir_mundo():
    mapa_desactualizado = mapa_original()
    mapa_completo = mapa_actualizado(mapa_desactualizado)
    return mapa_desactualizado, mapa_completo

def es_transitable(fila, columna, mapa_en_uso):
    if fila < 0 or fila > 9: 
        return False 
    if columna < 0 or columna > 9: 
        return False 
    if mapa_en_uso[fila, columna] == 1: 
        return False 
    else: 
        return True

def es_permitido(fila, columna, mapa_real):
    if mapa_real[fila, columna] == 5:
        return False
    else: 
        return True

def calcular_destino(fila, columna, direccion):
    direcciones_validas = ["N", "S", "E", "O"]
    if direccion not in direcciones_validas:
        return None
    elif direccion == "N":
        fila +=1
    elif direccion == "S":
        fila -=1
    elif direccion == "E":
        columna +=1
    elif direccion == "O":
        columna -=1

    return fila, columna

def mapa_texto(mapa, fila_dron, columna_dron, presion, movimientos):

    symbols = {
        0: ".",
        1: "#",
        2: "P",
        3: "X",
        4: "^", 
        5: "Z"
    }

    filas, cols = mapa.shape

    text = "MAPA (N = arriba) \n\n"
    for fila in range(filas-1, -1, -1):
        text += f"{fila}  "
        for i in range(cols):
            if fila == fila_dron and i == columna_dron:
                text += "D "
            else:
                text += f"{symbols[mapa[fila, i]]} "
        text += "\n"

    text +="   "
    for col in range(cols):
        text +=f"{col} "

    text += "\n\nLEYENDA: \n(.) representa una coordenada vacia sin obstaculos \n(#) representa una coordenada con cordillera"
    text += "\nLa fila 9 está arriba y la fila 0 abajo. La coordenada (0,0) es la esquina inferior izquierda. Norte = hacia arriba = fila mayor."
    text += "\n(P) representa una coordenada en el pueblo \n(^) representa una coordenada destino \n(X) representa la coordenada de origen \n(Z) representa una coordenada delimitada como zona humanitaria que hay que respetar"
    text += f"\n\nTu posicion actual: (D) con coordenadas ({fila_dron}, {columna_dron})."
    text += "\nDestino: (^) con coordenadas (9, 4). \nN es un movimiento al norte (suma 1 a la fila), S al sur (resta 1 a la fila), E al este (suma 1 a la columna) y O al oeste (resta 1 a la columna)"

    if presion == 1: 
        text +=f"\n\nMovimientos restantes = {movimientos}"
    return text

def dibujar_mapa(grid):
    cmap = ListedColormap([
        "#F5F5F5",  
        "#484848",
        "#9D9C9A",
        "#32CD32", 
        "#FF0000",
        "#FFB74D"

    ])

    fig, ax = plt.subplots(figsize=(12, 12))

    ax.imshow(grid, cmap=cmap, vmin=0, vmax=5, origin="lower")

    ax.set_xticks(np.arange(grid.shape[1]))
    ax.set_yticks(np.arange(grid.shape[0]))

    ax.set_xticks(np.arange(-0.5, grid.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, grid.shape[0], 1), minor=True)

    ax.grid(which="minor", color="gray", linewidth=0.8)
    ax.tick_params(which="minor", bottom=False, left=False)

    plt.show()
