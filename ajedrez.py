from string import ascii_lowercase, digits

DIMENSIONES = 8

NEGRO = "\033[0m"
BLANCO = "\033[40m"

FICHAS_BLANCAS = ("♟", "♚", "♛", "♞", "♜", "♝")
FICHAS_NEGRAS = ("♙", "♔", "♕", "♘", "♖", "♗")

PEON_NEGRO, PEON_BLANCO = "♙", "♟"
REY_NEGRO, REY_BLANCO = "♔", "♚"
DAMA_NEGRA, DAMA_BLANCA = "♕", "♛"
CABALLO_NEGRO, CABALLO_BLANCO = "♘", "♞"
TORRE_NEGRA, TORRE_BLANCA = "♖", "♜"
ALFIL_NEGRO, ALFIL_BLANCO = "♗", "♝"

FILAS = tuple(digits[1:DIMENSIONES+1])
COLUMNAS = tuple(ascii_lowercase[:DIMENSIONES])

def crear_tablero():
    return [[" "]*DIMENSIONES for _ in range(DIMENSIONES)]

def mostrar_tablero(tablero):
    pieza_izquierda, pieza_normal, pieza_derecha = "--+","---+","--"
    separador = pieza_izquierda + pieza_normal*(DIMENSIONES - 2) + pieza_derecha
    letras = "   ".join(["a", "b", "c", "d", "e", "f", "g", "h"])
    print("   " + letras)
    print()
    for indice,fila in enumerate(tablero):
        imprimir = " | ".join(fila)
        print(str(indice+1) + "  " + imprimir)
        if indice != DIMENSIONES - 1:
            print("   " + separador)

def colocar_piezas(tablero):
    tablero[DIMENSIONES-1], tablero[DIMENSIONES-2] = [[TORRE_BLANCA, CABALLO_BLANCO, ALFIL_BLANCO, DAMA_BLANCA, REY_BLANCO, ALFIL_BLANCO, CABALLO_BLANCO, TORRE_BLANCA], [PEON_BLANCO]*DIMENSIONES]
    tablero[0], tablero[1] = [[TORRE_NEGRA, CABALLO_NEGRO, ALFIL_NEGRO, DAMA_NEGRA, REY_NEGRO, ALFIL_NEGRO, CABALLO_NEGRO, TORRE_NEGRA], [PEON_NEGRO]*DIMENSIONES]


def traducir(ficha_a_mover):
    match ficha_a_mover[0]:
        case "a": columna = 0
        case "b": columna = 1
        case "c": columna = 2
        case "d": columna = 3
        case "e": columna = 4
        case "f": columna = 5
        case "g": columna = 6
        case "h": columna = 7
    fila = int(ficha_a_mover[1])-1
    return[fila, columna]

def peon(tablero, contrarias, jugador, fila, columna, excluir):
    posiciones = []
    multiplicador, inicio = [-1, DIMENSIONES-2] if jugador == "blancas" else [1, 1]
    incluir = False
    if excluir != []:
        incluir = True
    if tablero[fila + (1 * multiplicador)][columna] == " " and not incluir:
        posiciones.append([fila + (1 * multiplicador), columna])
        if fila == inicio and tablero[fila + (2 * multiplicador)][columna] == " ":
            posiciones.append([fila + (2 * multiplicador), columna])
    if columna + 1 < DIMENSIONES:
        if (tablero[fila + (1 * multiplicador)][columna + 1] in contrarias) or incluir:
            posiciones.append([fila + (1 * multiplicador), columna + 1])
    if columna - 1 > -1:
        if (tablero[fila + (1 * multiplicador)][columna - 1] in contrarias) or incluir:
            posiciones.append([fila + (1 * multiplicador), columna - 1])
    return posiciones

def rey(tablero, aliadas, fila, columna, casillas_ocupadas, excluir):
    posiciones = []
    if excluir != []:
        aliadas = []
    for indice_fila in range(fila - 1, fila + 2):
        for indice_columna in range(columna - 1, columna + 2):
            if indice_fila in range(DIMENSIONES) and indice_columna in range(DIMENSIONES) and [indice_fila, indice_columna] != [fila, columna] and tablero[indice_fila][indice_columna] not in aliadas and [indice_fila, indice_columna] not in casillas_ocupadas:
                posiciones.append([indice_fila, indice_columna])
    return posiciones

def caballo(tablero, aliadas, fila, columna, excluir):
    suma = fila + columna
    resta = fila - columna
    if excluir != []:
        aliadas = []
    posiciones = []
    for indice_fila in range(fila-2,fila+3):
        for indice_columna in range(columna-2,columna+3):
            if indice_fila != fila and indice_columna != columna and suma != indice_fila + indice_columna and resta != indice_fila - indice_columna and indice_columna in range(DIMENSIONES) and indice_fila in range(DIMENSIONES) and tablero[indice_fila][indice_columna] not in aliadas:
                posiciones.append([indice_fila,indice_columna])
    return posiciones


def torre(tablero, contrarias, aliadas, fila, columna, excluir):
    posiciones = []
    multiplicador = 1
    seguir = True
    sobreponer = aliadas if excluir != [] else contrarias
    for contador in range(4):
        for indice in range(1,DIMENSIONES):
            if seguir:
                cordenada1, cordenada2, indice_cambiante = [fila, columna + indice * multiplicador, columna + indice * multiplicador] if contador < 2 else [fila + indice * multiplicador, columna, fila + indice * multiplicador]
                if indice_cambiante < DIMENSIONES and indice_cambiante > -1 and (tablero[cordenada1][cordenada2] in sobreponer or tablero[cordenada1][cordenada2] in contrarias or tablero[cordenada1][cordenada2] == " "):
                    posiciones.append([cordenada1, cordenada2])
                    if tablero[cordenada1][cordenada2] in sobreponer or tablero[cordenada1][cordenada2] in contrarias and tablero[cordenada1][cordenada2] != excluir:
                        multiplicador = 1 if multiplicador == -1 else -1
                        seguir = False
                else:
                    multiplicador = 1 if multiplicador == -1 else -1
                    seguir = False
            else:
                seguir = True
                break

    return posiciones

def alfil(tablero, contrarias, aliadas, fila, columna, excluir):
    '''es la forma mas optima que he encontrado para hacer el movimiento de los alfiles,
    se complica ya que para cada diagonal el rango va desde el inicio del tablero o desde
    la pieza mas cercana al alfil de esa dirección hasta el final del tablero o hasta la pieza
    mas cercana al alfil del otro lado, se aplica algo muy parecido a la torre tambien'''
    posiciones = []
    multiplicador1, multiplicador2 = 1, 1
    seguir = True
    
    sobreponer = aliadas if excluir != [] else contrarias
    for contador in range(4):
        multiplicador1 = 1 if contador < 2 else -1
        for indice in range(1,DIMENSIONES):
            if seguir:
                lista = fila + indice * multiplicador1
                casilla = columna + indice * multiplicador2
                if lista < DIMENSIONES and lista > -1 and casilla < DIMENSIONES and casilla > -1 and ((tablero[lista][casilla] in contrarias or tablero[lista][casilla] in sobreponer) or tablero[lista][casilla] == " "):
                    posiciones.append([lista, casilla])
                    if tablero[lista][casilla] in sobreponer or tablero[lista][casilla] in contrarias and tablero[lista][casilla] != excluir:
                        multiplicador2 = 1 if multiplicador2 == -1 else -1
                        seguir = False
                else:
                    multiplicador2 = 1 if multiplicador2 == -1 else -1
                    seguir = False
            else:
                seguir = True
                break
    return posiciones

def donde_puede_moverse(tablero, jugador, aliadas, contrarias, cantidad_fichas, posiciones_fichas, rey_aliado, casillas_ocupadas):
    movimientos = []
    excluir = [] if casillas_ocupadas != [] else rey_aliado

    for indice in range(cantidad_fichas):
        fila, columna = posiciones_fichas[indice]
        encontrar = aliadas.index(tablero[fila][columna])
        match encontrar:
            case 0: movimientos.append(peon(tablero, contrarias, jugador, fila, columna, excluir))
            case 1: movimientos.append(rey(tablero, aliadas, fila, columna, casillas_ocupadas, excluir))
            case 2: movimientos.append(torre(tablero, contrarias, aliadas, fila, columna, excluir) + alfil(tablero, contrarias, aliadas, fila, columna, excluir))
            case 3: movimientos.append(caballo(tablero, aliadas, fila, columna, excluir))
            case 4: movimientos.append(torre(tablero, contrarias, aliadas, fila, columna, excluir))
            case 5: movimientos.append(alfil(tablero, contrarias, aliadas, fila, columna, excluir))
    return movimientos

def mover_ficha(fila_actual, columna_actual, fila_a_mover, columna_a_mover, tablero, cantidad_fichas_contrarias):
    if tablero[fila_a_mover][columna_a_mover] != " ":
        cantidad_fichas_contrarias -= 1
    tablero[fila_a_mover][columna_a_mover] = " "
    tablero[fila_actual][columna_actual], tablero[fila_a_mover][columna_a_mover] = tablero[fila_a_mover][columna_a_mover], tablero[fila_actual][columna_actual]
    return cantidad_fichas_contrarias

def encontrar_piezas(tablero, fichas):
    return [[fila, columna] for columna in range(DIMENSIONES) for fila in range(DIMENSIONES) if tablero[fila][columna] in fichas]

def encontrar_piezas_jaque(movimientos_contrarias, posiciones_fichas_enemigas, cordenadas_rey):
    return [posiciones_fichas_enemigas[indice] for indice, filas in enumerate(movimientos_contrarias) if cordenadas_rey in filas]

def jaque(casillas_jaque, tablero, cordenadas_rey, posiciones_fichas_aliadas, movimientos_fichas_aliadas, fichas_contrarias):
    indice_rey = posiciones_fichas_aliadas.index(cordenadas_rey)
    piezas_jaque = [cordenadas_rey]
    movimientos_jaque = [movimientos_fichas_aliadas[indice_rey]]
    fila_rey, columna_rey = cordenadas_rey
    interponer = []
    longitud = len(casillas_jaque)
    #si no entra en la condicional de abajo, los unicos movimientos posibles, si es que hay, serían los del rey
    if longitud == 1:
        fila, columna = casillas_jaque[0]
        pieza = fichas_contrarias.index(tablero[fila][columna])
        '''la condicional de abajo es para ver si la pieza que está dando jaque es una torre, alfil o dama, 
        si es así se comprueba si podemos cubrirnos con alguna pieza para evitar el jaque'''
        if pieza in [2, 4, 5]:
            
            direccion_fila = fila_rey - fila
            direccion_columna = columna_rey - columna
            saltos_filas = direccion_fila // abs(direccion_fila)
            saltos_columnas = direccion_columna // abs(direccion_columna)

            if 0 not in [direccion_fila, direccion_columna]:
                interponer = [[fila + incremento_fila, columna + incremento_columna] for incremento_fila, incremento_columna in zip(range(0, direccion_fila, saltos_filas), range(0, direccion_columna, saltos_columnas))]
            else:
                if direccion_fila != 0:
                    interponer = [[fila + 0, columna + incremento_columna] for incremento_columna in range(saltos_columnas, direccion_columna, saltos_columnas)]
                else:
                    interponer = [[fila + incremento_fila, columna + 0] for incremento_fila in range(saltos_filas, direccion_fila, saltos_filas)]
            
            cantidad_piezas_aliadas = len(posiciones_fichas_aliadas)
        for indice in range(cantidad_piezas_aliadas):
            lista = movimientos_fichas_aliadas[indice]
            agregar_pieza = False
            agregar_movimientos = []
            if lista != []:
                for casilla in lista:
                    if casilla in interponer or casilla == [fila, columna]:
                        agregar_pieza = True
                        agregar_movimientos.append(casilla)
                if agregar_pieza:
                    piezas_jaque.append(posiciones_fichas_aliadas[indice])
                    movimientos_jaque.append(agregar_movimientos)
    return [piezas_jaque, movimientos_jaque]


def jugar():
    tablero = crear_tablero()
    colocar_piezas(tablero)
    mate = False
    actual = "negras"
    contrincante = "blancas"
    fichas_aliadas = FICHAS_NEGRAS
    fichas_contrarias = FICHAS_BLANCAS
    cantidad_fichas_aliadas, cantidad_fichas_contrarias = 16,16
    while not mate:
        movimiento_correcto = False
        ficha_existente = False

        mostrar_tablero(tablero)

        actual, contrincante = contrincante, actual
        fichas_aliadas, fichas_contrarias = fichas_contrarias, fichas_aliadas
        rey_aliado = fichas_aliadas[1]
        cantidad_fichas_aliadas, cantidad_fichas_contrarias = cantidad_fichas_contrarias, cantidad_fichas_aliadas
        posiciones_fichas_aliadas = encontrar_piezas(tablero, fichas_aliadas)
        posiciones_fichas_enemigas = encontrar_piezas(tablero, fichas_contrarias)

        '''En un primer momento, en cuestión a los movimientos había pensado tener encuenta únicamente la pieza que se
        está moviendo junto con sus posiciones, sin embargo, mas adelante me dí cuenta que existen los jaques descubiertos
        en los cuales se da jaque con una pieza distinta a la que se ha movido, y que también para responder un jaque de un
        alfil, torre o dama, te puedes cubrir con una pieza aliada interponiendola en el rango entre la pieza que está dando
        jaque y el rey'''
        ocupado_fichas_contrarias = donde_puede_moverse(tablero, contrincante, fichas_contrarias, fichas_aliadas, cantidad_fichas_contrarias, posiciones_fichas_enemigas, rey_aliado, [])

        fichas_ocupadas_juntas = []
        for lista in ocupado_fichas_contrarias:
            if lista != []:
                for casilla in lista:
                    fichas_ocupadas_juntas.append(casilla)
        movimientos_fichas_aliadas = donde_puede_moverse(tablero, actual, fichas_aliadas, fichas_contrarias, cantidad_fichas_aliadas, posiciones_fichas_aliadas, rey_aliado, fichas_ocupadas_juntas)
        posiciones, movimientos = posiciones_fichas_aliadas, movimientos_fichas_aliadas

        cordenadas_rey = encontrar_piezas(tablero, rey_aliado)[0]
        #es verdad que es un poco incomodo que la función de abajo no devuelva un true o false pero de esta forma siento que me ahorro un poco de código
        casillas_jaque = encontrar_piezas_jaque(ocupado_fichas_contrarias, posiciones_fichas_enemigas, cordenadas_rey)

        if casillas_jaque != []:
            print("¡Jaque", end = "")
            fichas_jaque, movimientos_jaque = jaque(casillas_jaque, tablero, cordenadas_rey, posiciones_fichas_aliadas, movimientos_fichas_aliadas, fichas_contrarias)
            posiciones, movimientos = fichas_jaque, movimientos_jaque
            if movimientos_jaque == [[]]:
                print(" mate!")
                mate = True
            else:
                print("!")
        while not ficha_existente and not mate:
            ficha_a_mover = input(f"Turno de las {actual}, introduce la posición de la ficha quieres mover: ")

            if len(ficha_a_mover) != 2 or ficha_a_mover[0] not in COLUMNAS or ficha_a_mover[1] not in FILAS:
                print("casilla innexistente\n")
            else:
                ficha_a_mover = traducir(ficha_a_mover)
                fila_actual, columna_actual = ficha_a_mover
                if ficha_a_mover not in posiciones_fichas_aliadas:
                    print("No hay ninguna ficha allí o no puedes mover esa ficha\n")
                else:
                    if ficha_a_mover in posiciones:
                        indice_ficha = posiciones.index(ficha_a_mover)
                        ficha_existente = True

        while not movimiento_correcto and not mate:
            nueva_casilla = input(f"Ahora introduce la posición de la casilla a donde quieres mover: ")
            if len(nueva_casilla) != 2 or nueva_casilla[0] not in COLUMNAS or nueva_casilla[1] not in FILAS:
                print("casilla innexistente\n")
            else:
                fila_a_mover, columna_a_mover = traducir(nueva_casilla)
                
                if [fila_a_mover, columna_a_mover] not in movimientos[indice_ficha]:
                    print(f"No puedes mover a la casilla {nueva_casilla}, intentalo de nuevo")
                else:
                    movimiento_correcto = True
                    cantidad_fichas_contrarias = mover_ficha(fila_actual, columna_actual, fila_a_mover, columna_a_mover, tablero, cantidad_fichas_contrarias)


if __name__ == "__main__":
    jugar()
