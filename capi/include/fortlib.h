/* fortlib C API (capi/src/capi_chain.f90 と対応。変更したら両方直す) */
#ifndef FORTLIB_H
#define FORTLIB_H
#ifdef __cplusplus
extern "C" {
#endif

/* ステータス: 0 = 正常, 負 = API層のエラー, 正 = core が返したエラー */
#define FORTLIB_OK        0
#define FORTLIB_ERR_NULL (-1)  /* ハンドルが NULL */
#define FORTLIB_ERR_SIZE (-2)  /* 配列長が合わない */

/* chain: 両端固定のバネ鎖。k, dt は NULL ならデフォルト値。n < 2 なら NULL を返す */
void *fortlib_chain_create(int n, const double *k, const double *dt);
void  fortlib_chain_destroy(void *h);
int   fortlib_chain_size(void *h);
int   fortlib_chain_set_positions(void *h, int n, const double *x);
int   fortlib_chain_get_state(void *h, int n, double *x, double *v);
int   fortlib_chain_run(void *h, int nsteps);  /* 1: nsteps<0, 2: 発散 */
int   fortlib_chain_energy(void *h, double *e);

#ifdef __cplusplus
}
#endif
#endif
