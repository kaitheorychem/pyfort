! 同じ計算を core 直接呼び出し / C API 経由 で実行して時間を比べる
program bench_capi
  use iso_c_binding
  use chain_mod
  use capi_chain_iface
  implicit none
  integer :: n, calls, nsteps, rep, i, ierr, st
  type(chain_t) :: c
  type(c_ptr) :: h
  real(8), allocatable :: x0(:)
  real(8) :: t0, t1, td, tc, e
  integer :: cases(3, 3)
  ! (n, 呼び出し回数, 1回あたりのステップ数)
  cases = reshape([10, 1000000, 1,  1000, 10000, 10,  1000000, 1, 100], [3, 3])

  print '(a)', '       n      calls  steps/call     direct[s]       capi[s]    ratio'
  do rep = 1, 3
    n = cases(1, rep); calls = cases(2, rep); nsteps = cases(3, rep)
    allocate(x0(n)); x0 = [(sin(0.01d0*i), i = 1, n)]

    call init_chain(c, n); call set_positions(c, x0)
    call cpu_time(t0)
    do i = 1, calls
      call run(c, nsteps, ierr)
    end do
    call cpu_time(t1); td = t1 - t0
    e = energy(c)

    h = fortlib_chain_create(n, -1d0, -1d0); st = fortlib_chain_set_positions(h, n, x0)
    call cpu_time(t0)
    do i = 1, calls
      st = fortlib_chain_run(h, nsteps)
    end do
    call cpu_time(t1); tc = t1 - t0
    call fortlib_chain_destroy(h)

    print '(i8, i11, i12, 2f14.4, f9.3)', n, calls, nsteps, td, tc, tc/td
    deallocate(x0)
  end do
  if (e /= e) print *, e   ! 最適化で消されないように
end program bench_capi
