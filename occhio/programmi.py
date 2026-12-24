TESTA = """#version 310 es
precision highp float;
precision highp int;
layout(local_size_x = 64) in;
const int B = %d, H = %d, W = %d, C = %d, S = %d;
"""
STRATO = """layout(std430, binding = 0) readonly buffer B0 { float A[]; };
layout(std430, binding = 1) readonly buffer B1 { float P[]; };
layout(std430, binding = 2) buffer B2 { float Z[]; };
void main() {
    int i = int(gl_GlobalInvocationID.x);
    if (i >= B * H * W) return;
    int b = i / (H * W), y = (i / W) % H, x = i % W;
    float s[C];
    for (int c = 0; c < C; c++) s[c] = P[400 * C + c];
    for (int dy = 0; dy < 5; dy++) {
        int base = ((b * (H + 4) + y + dy) * (W + 4) + x) * 16;
        for (int q = 0; q < 80; q++) {
            float v = A[base + q];
            int r = (dy * 80 + q) * C;
            for (int c = 0; c < C; c++) s[c] += v * P[r + c];
        }
    }
    for (int c = 0; c < C; c++) Z[i * C + c] = max(s[c], 0.0);
}"""
VINCE = """layout(std430, binding = 0) readonly buffer B0 { float Z[]; };
layout(std430, binding = 1) buffer B1 { float V[]; };
void main() {
    int i = int(gl_GlobalInvocationID.x);
    if (i >= B * (H / S) * (W / S) * C) return;
    int c = i % C, zx = (i / C) % (W / S), zy = (i / (C * (W / S))) % (H / S), b = i / (C * (W / S) * (H / S));
    float m = -1.0, j = 0.0;
    for (int dy = 0; dy < S; dy++) for (int dx = 0; dx < S; dx++) {
        float v = Z[((b * H + zy * S + dy) * W + zx * S + dx) * C + c];
        if (v > m) { m = v; j = float(dy * S + dx); }
    }
    V[2 * i] = m; V[2 * i + 1] = j;
}"""
