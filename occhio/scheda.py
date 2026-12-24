import ctypes
import sys

import numpy as np

CALCOLO, MEMORIA = 0x91B9, 0x90D2


class Scheda:
    def __init__(self):
        egl, gl = ctypes.CDLL("libEGL.so.1"), ctypes.CDLL("libGLESv2.so.2")
        p, i, z, n = ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t, ctypes.c_uint
        egl.eglGetPlatformDisplay.restype = p
        egl.eglGetPlatformDisplay.argtypes = [i, p, p]
        egl.eglInitialize.argtypes = [p, p, p]
        egl.eglChooseConfig.argtypes = [p, p, p, i, p]
        egl.eglCreateContext.restype = p
        egl.eglCreateContext.argtypes = [p] * 4
        egl.eglMakeCurrent.argtypes = [p] * 4
        gl.glGetString.restype = ctypes.c_char_p
        gl.glBufferData.argtypes = [n, z, p, n]
        gl.glBufferSubData.argtypes = [n, z, z, p]
        gl.glMapBufferRange.restype = p
        gl.glMapBufferRange.argtypes = [n, z, z, n]
        gl.glGetUniformLocation.argtypes = [n, ctypes.c_char_p]
        gl.glUniform1f.argtypes = [i, ctypes.c_float]
        schermo = egl.eglGetPlatformDisplay(0x31DD, None, None)
        if not schermo or not egl.eglInitialize(schermo, None, None):
            sys.exit("la scheda non si apre senza schermo")
        egl.eglBindAPI(0x30A0)
        config, quante = p(), i()
        egl.eglChooseConfig(schermo, (i * 5)(0x3040, 0x0040, 0x3033, 0, 0x3038), ctypes.byref(config), 1, ctypes.byref(quante))
        contesto = egl.eglCreateContext(schermo, config, None, (i * 5)(0x3098, 3, 0x30FB, 1, 0x3038))
        if not contesto or not egl.eglMakeCurrent(schermo, None, None, contesto):
            sys.exit("la scheda non accetta programmi di calcolo")
        self.gl, self.nome = gl, gl.glGetString(0x1F01).decode()

    def programma(self, sorgente: str) -> tuple:
        gl, esito = self.gl, ctypes.c_int()
        ombra = gl.glCreateShader(CALCOLO)
        gl.glShaderSource(ombra, 1, (ctypes.c_char_p * 1)(sorgente.encode()), None)
        gl.glCompileShader(ombra)
        gl.glGetShaderiv(ombra, 0x8B81, ctypes.byref(esito))
        if not esito.value:
            diario = ctypes.create_string_buffer(4096)
            gl.glGetShaderInfoLog(ombra, 4096, None, diario)
            sys.exit("il programma di calcolo non si compila: " + diario.value.decode(errors="replace"))
        programma = gl.glCreateProgram()
        gl.glAttachShader(programma, ombra)
        gl.glLinkProgram(programma)
        gl.glGetProgramiv(programma, 0x8B82, ctypes.byref(esito))
        if not esito.value:
            sys.exit("il programma di calcolo non si collega")
        return programma, {}

    def blocco(self, dati: np.ndarray) -> int:
        nome = ctypes.c_uint()
        self.gl.glGenBuffers(1, ctypes.byref(nome))
        self.gl.glBindBuffer(MEMORIA, nome.value)
        self.gl.glBufferData(MEMORIA, 4 * dati.size, None, 0x88EA)
        self.dai(nome.value, dati)
        return nome.value

    def dai(self, blocco: int, dati: np.ndarray):
        dati = np.ascontiguousarray(dati, np.float32)
        self.gl.glBindBuffer(MEMORIA, blocco)
        self.gl.glBufferSubData(MEMORIA, 0, dati.nbytes, dati.ctypes.data_as(ctypes.c_void_p))

    def prendi(self, blocco: int, quanti: int, primo: int = 0) -> np.ndarray:
        self.gl.glBindBuffer(MEMORIA, blocco)
        indirizzo = self.gl.glMapBufferRange(MEMORIA, 4 * primo, 4 * quanti, 1)
        if not indirizzo:
            sys.exit("la scheda non ridà i risultati")
        trovati = np.frombuffer((ctypes.c_float * quanti).from_address(indirizzo), np.float32).copy()
        self.gl.glUnmapBuffer(MEMORIA)
        return trovati

    def gira(self, programma: tuple, blocchi: list, gruppi: int, interi: dict = {}, reali: dict = {}):
        gl, (identita, posti) = self.gl, programma
        gl.glUseProgram(identita)
        for nome, valore in [*interi.items(), *reali.items()]:
            if nome not in posti:
                posti[nome] = gl.glGetUniformLocation(identita, nome.encode())
            (gl.glUniform1ui if nome in interi else gl.glUniform1f)(posti[nome], valore)
        for attacco, blocco in enumerate(blocchi):
            gl.glBindBufferBase(MEMORIA, attacco, blocco)
        gl.glDispatchCompute(gruppi, 1, 1)
        gl.glMemoryBarrier(0x2000)
        if errore := gl.glGetError():
            sys.exit(f"la scheda ha rifiutato il calcolo: errore {errore:#x}")
