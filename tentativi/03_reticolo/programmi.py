TESTA = """#version 310 es
precision highp float;
precision highp int;
layout(local_size_x = 64) in;
layout(std430, binding = 0) buffer B0 { float IO[]; };
layout(std430, binding = 1) buffer B1 { float P[]; };
layout(std430, binding = 2) buffer B2 { float U[]; };
layout(std430, binding = 3) buffer B3 { float L[]; };
const int W = %d, H = %d, N = %d;
uniform uint n;
uniform float k;
int vicino(int i, int c) {
    int dy = c < 3 ? -1 : (c < 5 ? 0 : 1), dx = c < 3 ? c - 1 : (c < 5 ? 2 * c - 7 : c - 6);
    int y = i / W + dy, x = i %% W + dx;
    return (y < 0 || y >= H || x < 0 || x >= W) ? -1 : y * W + x;
}
float kl(float x, float t) {
    t = clamp(t, 1e-30, 0.99999994);
    return x * log(x / t) + (1.0 - x) * log((1.0 - x) / (1.0 - t));
}
void main() {
    int i = int(gl_GlobalInvocationID.x);
    if (i >= N) return;
"""

BANDA = """
    float x = IO[i], limite = kl(x, x + sign(0.5 - x) * k), a = 0.0, b = x, c = x, d = 1.0;
    for (int q = 0; q < 24; q++) {
        float m = (a + b) / 2.0;
        if (kl(x, m) <= limite) b = m; else a = m;
        m = (c + d) / 2.0;
        if (kl(x, m) <= limite) c = m; else d = m;
    }
    P[i] = x; P[2 * N + i] = b; P[3 * N + i] = c;
}"""

GENERA = """
    float z = 0.0, S = 0.0;
    for (int c = 0; c < 8; c++) {
        int j = vicino(i, c);
        float w = L[c * N + i];
        S += abs(w);
        if (j >= 0) z += w * U[j];
    }
    float g = 1.0 / (1.0 + exp(-clamp(z, -80.0, 80.0))), t = clamp(g, P[2 * N + i], P[3 * N + i]);
    IO[N + i] = g; P[4 * N + i] = t - g; P[5 * N + i] = S;
    P[6 * N + i] = t == g ? 0.0 : (z - log(t / (1.0 - t))) * t * (1.0 - t) / (t - P[i]);
}"""

STATO = """
    float a = 0.0, r = 1e-30;
    for (int c = 0; c < 8; c++) {
        int p = vicino(i, 7 - c);
        if (p < 0) continue;
        float w = L[c * N + p];
        a += P[4 * N + p] * w;
        r += abs(w) * P[5 * N + p] / 4.0;
    }
    U[i] += a / r;
}"""

IMPARA = """
    float v[8], s = 1e-30;
    for (int c = 0; c < 8; c++) {
        int j = vicino(i, c);
        v[c] = j < 0 ? 0.0 : U[j];
        s += abs(v[c]);
    }
    for (int c = 0; c < 8; c++) L[c * N + i] += 4.0 * P[4 * N + i] * sign(v[c]) / s;
}"""

SCALA = """
    U[i] *= k;
    for (int c = 0; c < 8; c++) L[c * N + i] /= k;
}"""
