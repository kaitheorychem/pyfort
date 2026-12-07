/* 他言語からの利用例: C から直接 fortlib を呼ぶ
 * 事前にリポジトリ直下で `uv run build_fortran.py` を実行しておく。このディレクトリで:
 *   gcc use_chain.c -I../../capi/include -L../../capi/.local/lib -lfortlib \
 *       -Wl,-rpath,$PWD/../../capi/.local/lib -lm -o use_chain && ./use_chain */
#include <math.h>
#include <stdio.h>
#include "fortlib.h"

int main(void) {
    enum { N = 100 };
    double x[N], v[N], e0, e1;
    for (int i = 0; i < N; i++) x[i] = sin(M_PI * i / (N - 1));

    double k = 2.0, dt = 1e-3;
    void *h = fortlib_chain_create(N, &k, &dt);   /* 省略するなら NULL */
    if (!h) return 1;
    fortlib_chain_set_positions(h, N, x);
    fortlib_chain_energy(h, &e0);
    int st = fortlib_chain_run(h, 10000);
    fortlib_chain_energy(h, &e1);
    fortlib_chain_get_state(h, N, x, v);
    printf("C: status=%d, energy %.7g -> %.7g, x[N/2]=%.4f\n", st, e0, e1, x[N / 2]);
    printf("C: run(-1) -> status=%d\n", fortlib_chain_run(h, -1));
    fortlib_chain_destroy(h);
    return 0;
}
