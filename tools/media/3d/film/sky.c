/* Time-lapse sky: ray-marched clouds over the roof, seen by the same camera as the scene (horizon at HOR of the frame).
   ./sky W H params.f32 out.f32 nframes   (params: 24 floats a frame; output: H*W*3 linear light)  */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define NA 128
#define NB 48
#define NP 24
static float *A1, *A2, *B1, *WM;
static inline uint32_t hh(int x, int y, int z, uint32_t s) { uint32_t h = s + 374761393u * (uint32_t)x + 668265263u * (uint32_t)y + 2147483647u * (uint32_t)z; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2246822519u; h ^= h >> 13; return h; }
static inline float hf(uint32_t h) { return (h & 0xffffff) / 16777216.0f; }
static inline int md(int a, int p) { int r = a % p; return r < 0 ? r + p : r; }
static inline float fade(float t) { return t * t * t * (t * (t * 6 - 15) + 10); }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline float remap(float v, float a, float b, float c, float d) { return c + (v - a) / (b - a) * (d - c); }
static inline float sst(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static float gr(int x, int y, int z, int p, uint32_t s, float dx, float dy, float dz) { uint32_t h = hh(md(x, p), md(y, p), md(z, p), s); float a = hf(h) * 6.2831853f, u = hf(h * 2654435761u + 77u) * 2 - 1, r = sqrtf(1 - u * u); return r * cosf(a) * dx + r * sinf(a) * dy + u * dz; }
static float perlin(float x, float y, float z, int p, uint32_t s) {
  int X = (int)floorf(x), Y = (int)floorf(y), Z = (int)floorf(z); float fx = x - X, fy = y - Y, fz = z - Z, u = fade(fx), v = fade(fy), w = fade(fz);
  float c[8]; for (int i = 0; i < 8; i++) { int a = i & 1, b = (i >> 1) & 1, d = i >> 2; c[i] = gr(X + a, Y + b, Z + d, p, s, fx - a, fy - b, fz - d); }
  return mixf(mixf(mixf(c[0], c[1], u), mixf(c[2], c[3], u), v), mixf(mixf(c[4], c[5], u), mixf(c[6], c[7], u), v), w); }
static float worley(float x, float y, float z, int p, uint32_t s) {
  int X = (int)floorf(x), Y = (int)floorf(y), Z = (int)floorf(z); float m = 9;
  for (int k = -1; k < 2; k++) for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { uint32_t h = hh(md(X + i, p), md(Y + j, p), md(Z + k, p), s);
    float qx = X + i + hf(h) - x, qy = Y + j + hf(h * 16807u + 13u) - y, qz = Z + k + hf(h * 48271u + 101u) - z, d = qx * qx + qy * qy + qz * qz; if (d < m) m = d; }
  return 1 - clampf(sqrtf(m), 0, 1); }
static void build(void) {
  A1 = malloc(sizeof(float) * NA * NA * NA); A2 = malloc(sizeof(float) * NA * NA * NA); B1 = malloc(sizeof(float) * NB * NB * NB); WM = malloc(sizeof(float) * 512 * 512);
#pragma omp parallel for schedule(dynamic)
  for (int k = 0; k < NA; k++) for (int j = 0; j < NA; j++) for (int i = 0; i < NA; i++) { float x = (float)i / NA, y = (float)j / NA, z = (float)k / NA, a = 0.5f, f = 0, t = 0; int q = 4;
    for (int o = 0; o < 5; o++) { f += a * perlin(x * q, y * q, z * q, q, 11 + o); t += a; a *= 0.55f; q *= 2; }
    float pe = clampf(f / t * 1.35f + 0.5f, 0, 1);
    float w = 0.625f * worley(x * 5, y * 5, z * 5, 5, 31) + 0.25f * worley(x * 10, y * 10, z * 10, 10, 32) + 0.125f * worley(x * 20, y * 20, z * 20, 20, 33);
    float w2 = 0.625f * worley(x * 9, y * 9, z * 9, 9, 41) + 0.25f * worley(x * 18, y * 18, z * 18, 18, 42) + 0.125f * worley(x * 36, y * 36, z * 36, 36, 43);
    A1[(k * NA + j) * NA + i] = remap(pe, 0, 1, w, 1); A2[(k * NA + j) * NA + i] = w2; }
#pragma omp parallel for schedule(dynamic)
  for (int k = 0; k < NB; k++) for (int j = 0; j < NB; j++) for (int i = 0; i < NB; i++) { float x = (float)i / NB, y = (float)j / NB, z = (float)k / NB;
    B1[(k * NB + j) * NB + i] = 0.625f * worley(x * 3, y * 3, z * 3, 3, 51) + 0.25f * worley(x * 6, y * 6, z * 6, 6, 52) + 0.125f * worley(x * 12, y * 12, z * 12, 12, 53); }
#pragma omp parallel for
  for (int j = 0; j < 512; j++) for (int i = 0; i < 512; i++) { float x = i / 512.0f, y = j / 512.0f, a = 0.5f, f = 0; int q = 4; for (int o = 0; o < 4; o++) { f += a * perlin(x * q, y * q, 0.37f, q, 61 + o); a *= 0.5f; q *= 2; } WM[j * 512 + i] = f * 1.6f; } }
static inline float s3(const float *T, int n, float x, float y, float z) { x -= floorf(x); y -= floorf(y); z -= floorf(z); x *= n; y *= n; z *= n; int X = (int)x, Y = (int)y, Z = (int)z; float fx = x - X, fy = y - Y, fz = z - Z; if (X >= n) X = 0; if (Y >= n) Y = 0; if (Z >= n) Z = 0;
  int X1 = X + 1 == n ? 0 : X + 1, Y1 = Y + 1 == n ? 0 : Y + 1, Z1 = Z + 1 == n ? 0 : Z + 1; const float *a = T + (Z * n + Y) * n, *b = T + (Z * n + Y1) * n, *c = T + (Z1 * n + Y) * n, *d = T + (Z1 * n + Y1) * n;
  return mixf(mixf(mixf(a[X], a[X1], fx), mixf(b[X], b[X1], fx), fy), mixf(mixf(c[X], c[X1], fx), mixf(d[X], d[X1], fx), fy), fz); }
static inline float s2(float x, float y) { x -= floorf(x); y -= floorf(y); x *= 512; y *= 512; int X = (int)x & 511, Y = (int)y & 511, X1 = (X + 1) & 511, Y1 = (Y + 1) & 511; float fx = x - (int)x, fy = y - (int)y; return mixf(mixf(WM[Y * 512 + X], WM[Y * 512 + X1], fx), mixf(WM[Y1 * 512 + X], WM[Y1 * 512 + X1], fx), fy); }
#define H0 1300.0f
#define H1 4300.0f
static inline float dens(float x, float y, float z, const float *P, int detail) {
  float h = (z - H0) / (H1 - H0); if (h <= 0 || h >= 1) return 0;
  float C = P[15], ty = P[17], wx = P[18], wy = P[19], ev = P[20]; x -= wx + h * 420.0f * P[21]; y -= wy + h * 900.0f * P[21];
  float cov = clampf(C + 0.34f * s2(x / 34000.0f, y / 34000.0f) * (1.15f - C), 0, 1);
  float hg = sst(0.0f, 0.10f, h) * (1 - sst(0.22f + 0.45f * ty, 0.50f + 0.50f * ty, h));
  float b = s3(A1, NA, x / 9500.0f, y / 9500.0f, (z + ev * 0.35f) / 9500.0f), w = s3(A2, NA, x / 9500.0f + 0.31f, y / 9500.0f, (z - ev * 0.2f) / 9500.0f);
  b = clampf(remap(b, -(1 - w) * 0.55f, 1, 0, 1), 0, 1) * hg; float d = remap(b, 1 - cov, 1, 0, 1); if (d <= 0) return 0; d *= cov;
  if (detail) { float q = s3(B1, NB, x / 1500.0f, y / 1500.0f, (z + ev) / 1500.0f); q = mixf(1 - q, q, clampf(h * 4, 0, 1)); d = remap(d, q * 0.34f, 1, 0, 1); }
  return d > 0 ? d : 0; }
static inline float hg_(float c, float g) { float d = 1 + g * g - 2 * g * c; return (1 - g * g) / (4 * 3.14159265f * d * sqrtf(d)); }
int main(int ac, char **av) {
  int W = atoi(av[1]), H = atoi(av[2]), N = atoi(av[5]); float FL = 63.7365f / 36.0f, HOR = ac > 6 ? atof(av[6]) : 0.56f, FH = ac > 7 ? atof(av[7]) : 1.25f; /* FH: full frame height over its width */
  float *P = malloc(sizeof(float) * NP * N), *O = malloc(sizeof(float) * W * H * 3); FILE *f = fopen(av[3], "rb"); if (fread(P, 4, NP * N, f) != (size_t)NP * N) return 1; fclose(f); build(); f = fopen(av[4], "wb");
  for (int n = 0; n < N; n++) { const float *p = P + NP * n; float sx = p[0], sy = p[1], sz = p[2];
#pragma omp parallel for schedule(dynamic, 2)
    for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) {
      float X = ((i + 0.5f) / W - 0.5f) / FL, Z = (HOR * FH - (j + 0.5f) / W) / FL, l = 1 / sqrtf(X * X + 1 + Z * Z), dx = X * l, dy = l, dz = Z * l; float *o = O + (j * W + i) * 3;
      float g = powf(clampf(dz / 0.40f, 0, 1), 0.60f), bg[3]; for (int c = 0; c < 3; c++) bg[c] = mixf(p[9 + c], p[12 + c], g);
      float T = 1, L[3] = {0, 0, 0}, dm = 0, wm = 0;
      if (dz > 0.018f) { float t0 = H0 / dz, t1 = H1 / dz; if (t1 > 62000) t1 = 62000; if (t0 < t1) { float cs = dx * sx + dy * sy + dz * sz; int NS = 84; float ds = (t1 - t0) / NS;
          uint32_t r = hh(i, j, 0, 7); float t = t0 + ds * hf(r); float ph[3]; for (int q = 0; q < 3; q++) { float a = powf(0.5f, q); ph[q] = 0.72f * hg_(cs, 0.55f * a) + 0.28f * hg_(cs, -0.18f * a); }
          for (int k = 0; k < NS && T > 0.012f; k++, t += ds) { float x = dx * t, y = dy * t, z = dz * t, d = dens(x, y, z, p, 1); if (d <= 0.004f) continue; d *= p[16];
            float tau = 0, sl = 70, u = 0; if (sz > 0.02f) for (int q = 0; q < 5; q++) { u += sl * 0.5f; tau += dens(x + sx * u, y + sy * u, z + sz * u, p, q < 2) * sl; u += sl * 0.5f; sl *= 1.75f; } tau *= p[16];
            float e = 0, a = 1, b = 1; for (int q = 0; q < 3; q++) { e += a * ph[q] * expf(-tau * b); a *= 0.62f; b *= 0.30f; }
            float h = (z - H0) / (H1 - H0), am = 0.30f + 0.70f * sst(0.0f, 0.70f, h), st = 1 - expf(-d * ds); float Tn = T * (1 - st);
            for (int c = 0; c < 3; c++) L[c] += T * st * (p[3 + c] * e * p[23] * (1 - 0.50f * expf(-d * 700.0f)) + p[6 + c] * am);
            dm += t * T * st; wm += T * st; T = Tn; } } }
      float ae = wm > 0 ? expf(-(dm / wm) / p[22]) : 1;
      for (int c = 0; c < 3; c++) o[c] = bg[c] * T + (L[c] * ae + bg[c] * (1 - ae) * (1 - T)); }
    fwrite(O, 4, W * H * 3, f); }
  fclose(f); return 0; }
