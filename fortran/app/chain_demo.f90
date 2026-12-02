! Fortran 単体で動かすデモ: 正弦波の初期変位から時間発展させてエネルギーを表示
program chain_demo
  use chain_mod
  implicit none
  integer, parameter :: n = 100
  type(chain_t) :: c
  real(8) :: x0(n)
  integer :: i, step, ierr

  x0 = [(sin(acos(-1d0) * (i-1) / (n-1)), i = 1, n)]
  call init_chain(c, n, k=2d0, dt=1d-3)
  call set_positions(c, x0)

  print '(a8, a20)', 'step', 'energy'
  do step = 0, 10000, 2000
    if (step > 0) call run(c, 2000, ierr)
    print '(i8, es20.10)', step, energy(c)
  end do
end program chain_demo
