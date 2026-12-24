SCEGLI = """#version 310 es
precision highp float;
precision highp int;
layout(local_size_x = 64) in;
layout(std430, binding = 0) buffer B0 { float IO[]; };
layout(std430, binding = 1) buffer B1 { float L[]; };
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
    float x = IO[i], limite = kl(x, x + sign(0.5 - x) * k), a = 0.0, b = x, c = x, d = 1.0, v[8];
    for (int q = 0; q < 24; q++) {
        float m = (a + b) / 2.0;
        if (kl(x, m) <= limite) b = m; else a = m;
        m = (c + d) / 2.0;
        if (kl(x, m) <= limite) c = m; else d = m;
    }
    for (int q = 0; q < 8; q++) {
        int j = vicino(i, q);
        v[q] = j < 0 ? 0.0 : log(IO[j] / (1.0 - IO[j]));
    }
    float pena = 2.0, gm = 0.0, em = 0.0, km = 0.0;
    for (int t = 0; t < int(n); t++) {
        float z = 0.0;
        for (int q = 0; q < 8; q++) z += L[8 * t + q] * v[q];
        float g = 1.0 / (1.0 + exp(-clamp(z, -80.0, 80.0))), e = clamp(g, b, c) - g;
        if (abs(e) < pena) { pena = abs(e); gm = g; em = e; km = float(t); }
    }
    IO[N + i] = gm; IO[2 * N + i] = km; IO[3 * N + i] = em;
}"""
