/* Per-pixel work for the compositor.  gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC fx.c -o fx.so -lm */
#include <math.h>
#include <stdint.h>
#include <string.h>
static inline uint32_t hsh(int32_t x, int32_t y, uint32_t s) { uint32_t h = s * 2654435761u + 374761393u * (uint32_t)x + 668265263u * (uint32_t)y; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2246822519u; h ^= h >> 13; return h; }
static inline float val(int32_t x, int32_t y, uint32_t s) { return (hsh(x, y, s) & 0xffffff) * (2.0f / 16777215.0f) - 1.0f; }
static inline void bs(float f, float *w) { float g = 1 - f; w[0] = g * g * g / 6; w[1] = (3 * f * f * f - 6 * f * f + 4) / 6; w[2] = (3 * g * g * g - 6 * g * g + 4) / 6; w[3] = f * f * f / 6; }
/* smooth noise of unit variance at the points (x, y), features of cx by cy, `oct` octaves; the same everywhere at every scale */
void fbm(const float *x, const float *y, float *o, long n, float cx, float cy, int oct, float gain, uint32_t seed) {
  float nrm = 0, a = 1; for (int k = 0; k < oct; k++) { nrm += a * a; a *= gain; } nrm = 1.0f / (0.2768f * sqrtf(nrm));
#pragma omp parallel for schedule(static)
  for (long i = 0; i < n; i++) { float r = 0, am = 1, fx = 1 / cx, fy = 1 / cy; for (int k = 0; k < oct; k++) { float X = x[i] * fx + 7.31f * k, Y = y[i] * fy + 3.77f * k; int32_t ix = (int32_t)floorf(X), iy = (int32_t)floorf(Y); float wx[4], wy[4]; bs(X - ix, wx); bs(Y - iy, wy); float v = 0;
      for (int b = 0; b < 4; b++) { float q = 0; for (int c = 0; c < 4; c++) q += wx[c] * val(ix + c - 1, iy + b - 1, seed + 1013u * k); v += wy[b] * q; } r += am * v; am *= gain; fx *= 2; fy *= 2; } o[i] = r * nrm; } }
/* out = sum of w[i] * layer[i], every layer h*w*3, with its own colour */
void mixn(float *o, const float **L, const float *w, int m, long n) {
#pragma omp parallel for schedule(static)
  for (long b = 0; b < n; b += 4096) { long e = b + 4096 < n ? b + 4096 : n; for (long i = b * 3; i < e * 3; i++) o[i] = 0; for (int k = 0; k < m; k++) { const float *l = L[k], r = w[3 * k], g = w[3 * k + 1], u = w[3 * k + 2]; if (r == 0 && g == 0 && u == 0) continue; for (long i = b; i < e; i++) { o[3 * i] += l[3 * i] * r; o[3 * i + 1] += l[3 * i + 1] * g; o[3 * i + 2] += l[3 * i + 2] * u; } } } }
/* o += sky * (1 - alpha) */
void under(float *o, const float *al, const float *sky, long n) {
#pragma omp parallel for schedule(static)
  for (long i = 0; i < n; i++) { float t = 1 - al[i]; if (t <= 0) continue; for (int c = 0; c < 3; c++) o[3 * i + c] += sky[3 * i + c] * t; } }
/* linear light to picture: exposure, film curve (AgX fit), contrast, saturation, colour balance of shadows and lights; writes BGR 8 bit with a fixed fine dither */
void film(const float *in, uint8_t *o, long w, long h, float ev, float con, float sat, const float *lift, const float *gain) {
  static const float A[3][3] = {{0.842479062253094f, 0.0784335999999992f, 0.0792237451477643f}, {0.0423282422610123f, 0.878468636469772f, 0.0791661274605434f}, {0.0423756549057051f, 0.0784336f, 0.879142973793104f}};
  static const float B[3][3] = {{1.19687900512017f, -0.0980208811401368f, -0.0990297440797205f}, {-0.0528968517574562f, 1.15190312990417f, -0.0989611768448433f}, {-0.0529716355144438f, -0.0980434501171241f, 1.15107367264116f}};
  float k = exp2f(ev);
#pragma omp parallel for schedule(static)
  for (long y = 0; y < h; y++) for (long x = 0; x < w; x++) { long i = y * w + x; float v[3], t[3]; for (int c = 0; c < 3; c++) v[c] = fmaxf(in[3 * i + c] * k, 0);
      for (int r = 0; r < 3; r++) { float q = A[r][0] * v[0] + A[r][1] * v[1] + A[r][2] * v[2]; q = (log2f(fmaxf(q, 1e-10f)) + 12.47393f) / 16.5f; q = fminf(fmaxf(q, 0), 1); float q2 = q * q, q4 = q2 * q2; t[r] = 15.5f * q4 * q2 - 40.14f * q4 * q + 31.96f * q4 - 6.868f * q2 * q + 0.4298f * q2 + 0.1191f * q - 0.00232f; t[r] = powf(fmaxf(t[r], 0), con); }
      float l = 0.2126f * t[0] + 0.7152f * t[1] + 0.0722f * t[2]; for (int c = 0; c < 3; c++) t[c] = l + sat * (t[c] - l);
      uint32_t hd = hsh((int)x, (int)y, 5u); float di = ((hd & 0xffff) / 65535.0f - 0.5f) * 0.9f;
      for (int r = 0; r < 3; r++) { float q = B[r][0] * t[0] + B[r][1] * t[1] + B[r][2] * t[2]; q = lift[r] + q * (gain[r] - lift[r]); q = q * 255 + di; o[3 * i + 2 - r] = (uint8_t)(q < 0 ? 0 : (q > 255 ? 255 : q + 0.5f)); } } }
