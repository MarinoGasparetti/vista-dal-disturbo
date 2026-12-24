import ctypes

import numpy as np

STORAGE, COPY, READ, BARRIER, PEZZI = 0x90D2, 0x88EA, 0x0001, 0x2000, 4
DISTANZA = """#version 310 es
precision highp float;
layout(local_size_x = 64) in;
layout(std430, binding = 0) readonly buffer Q { float q[]; };
layout(std430, binding = 1) readonly buffer F { float f[]; };
layout(std430, binding = 2) writeonly buffer D { float d[]; };
uniform uint n;
uniform uint nf;
uniform uint lato;
uniform uint s;
uniform uint primo;
void main() {
    uint i = gl_GlobalInvocationID.x + gl_GlobalInvocationID.y * gl_NumWorkGroups.x * 64u;
    if (i >= n) return;
    uint larg = lato + 2u * s, a = (primo + i / nf) * larg * larg, b = (i % nf) * lato * lato;
    float best = 1e9;
    uint bi = 0u;
    for (uint dy = 0u; dy <= 2u * s; dy++) for (uint dx = 0u; dx <= 2u * s; dx++) {
        float m = 0.0;
        for (uint y = 0u; y < lato && m < best; y++) for (uint x = 0u; x < lato; x++)
            m = max(m, abs(q[a + (y + dy) * larg + x + dx] - f[b + y * lato + x]));
        if (m < best) { best = m; bi = dy * (2u * s + 1u) + dx; }
    }
    d[2u * i] = best;
    d[2u * i + 1u] = float(bi);
}
"""

class Scheda:
    def __init__(self):
        egl, gl = ctypes.CDLL("libEGL.so.1"), ctypes.CDLL("libGLESv2.so.2")
        p, n, s = ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t
        egl.eglGetPlatformDisplay.restype, egl.eglGetPlatformDisplay.argtypes = p, [n, p, p]
        egl.eglInitialize.argtypes, egl.eglChooseConfig.argtypes = [p, p, p], [p, p, p, n, p]
        egl.eglCreateContext.restype, egl.eglCreateContext.argtypes, egl.eglMakeCurrent.argtypes = p, [p] * 4, [p] * 4
        gl.glBufferData.argtypes, gl.glBufferSubData.argtypes = [ctypes.c_uint, s, p, ctypes.c_uint], [ctypes.c_uint, s, s, p]
        gl.glMapBufferRange.restype, gl.glMapBufferRange.argtypes = p, [ctypes.c_uint, s, s, ctypes.c_uint]
        gl.glGetUniformLocation.argtypes = [ctypes.c_uint, ctypes.c_char_p]
        schermo = egl.eglGetPlatformDisplay(0x31DD, None, None)
        egl.eglInitialize(schermo, None, None)
        egl.eglBindAPI(0x30A0)
        config, quanti = ctypes.c_void_p(), ctypes.c_int()
        egl.eglChooseConfig(schermo, (ctypes.c_int * 5)(0x3040, 0x0040, 0x3033, 0, 0x3038), ctypes.byref(config), 1, ctypes.byref(quanti))
        egl.eglMakeCurrent(schermo, None, None, egl.eglCreateContext(schermo, config, None, (ctypes.c_int * 5)(0x3098, 3, 0x30FB, 1, 0x3038)))
        self.gl, shader = gl, gl.glCreateShader(0x91B9)
        gl.glShaderSource(shader, 1, (ctypes.c_char_p * 1)(DISTANZA.encode()), None)
        gl.glCompileShader(shader)
        self.prog = gl.glCreateProgram()
        gl.glAttachShader(self.prog, shader)
        gl.glLinkProgram(self.prog)
        self.blocchi, self.posti = [0, 0, 0, 0], [0, 0, 0, 0]

    def metti(self, k, dati, posti):
        gl = self.gl
        if posti > self.posti[k]:
            if self.blocchi[k]:
                gl.glDeleteBuffers(1, ctypes.byref(ctypes.c_uint(self.blocchi[k])))
            nome = ctypes.c_uint()
            gl.glGenBuffers(1, ctypes.byref(nome))
            self.blocchi[k], self.posti[k] = nome.value, 2 * posti
            gl.glBindBuffer(STORAGE, nome.value)
            gl.glBufferData(STORAGE, 8 * posti, None, COPY)
        if dati is not None:
            dati = np.ascontiguousarray(dati, np.float32)
            gl.glBindBuffer(STORAGE, self.blocchi[k])
            gl.glBufferSubData(STORAGE, 0, dati.nbytes, dati.ctypes.data_as(ctypes.c_void_p))

    def distanze(self, q, forme, lato, s):
        gl, nt, nf = self.gl, len(q), len(forme)
        tagli = np.unique(np.linspace(0, nt, PEZZI + 1).astype(int))
        self.metti(0, q, q.size)
        self.metti(1, forme, forme.size)
        gl.glUseProgram(self.prog)
        for nome, v in (("nf", nf), ("lato", lato), ("s", s)): gl.glUniform1ui(gl.glGetUniformLocation(self.prog, nome.encode()), v)
        for k in range(2): gl.glBindBufferBase(STORAGE, k, self.blocchi[k])
        def lancia(c):
            n = int(tagli[c + 1] - tagli[c]) * nf
            self.metti(2 + c % 2, None, 2 * n)
            for nome, v in (("n", n), ("primo", int(tagli[c]))): gl.glUniform1ui(gl.glGetUniformLocation(self.prog, nome.encode()), v)
            gl.glBindBufferBase(STORAGE, 2, self.blocchi[2 + c % 2])
            x = min(gruppi := -(-n // 64), 65535)
            gl.glDispatchCompute(x, -(-gruppi // x), 1)
            gl.glMemoryBarrier(BARRIER)
            gl.glFlush()
        lancia(0)
        for c in range(len(tagli) - 1):
            if c + 2 < len(tagli):
                lancia(c + 1)
            a, b = int(tagli[c]), int(tagli[c + 1]); n = (b - a) * nf
            gl.glBindBuffer(STORAGE, self.blocchi[2 + c % 2])
            dove = gl.glMapBufferRange(STORAGE, 0, 8 * n, READ)
            d = np.frombuffer((ctypes.c_float * (2 * n)).from_address(dove), np.float32).reshape(b - a, nf, 2).copy()
            gl.glUnmapBuffer(STORAGE)
            yield a, b, d[..., 0], d[..., 1].astype(np.int64)
