! core 単体のテスト
program test_chain
  use chain_mod
  implicit none
  integer, parameter :: n = 50
  type(chain_t) :: c
  real(8) :: x0(n), e0
  integer :: i, ierr

  x0 = [(sin(acos(-1d0) * (i-1) / (n-1)), i = 1, n)]
  call init_chain(c, n, k=2d0, dt=1d-3)
  call set_positions(c, x0)
  e0 = energy(c)
  call run(c, 10000, ierr)
  call check(ierr == 0, 'run ok')
  call check(abs(energy(c) - e0) / e0 < 1d-5, 'energy conserved')

  call run(c, -1, ierr)
  call check(ierr == 1, 'nsteps<0 -> ierr=1')

  call init_chain(c, 5, dt=10d0)
  call set_positions(c, [(1d0, i = 1, 5)])
  call run(c, 1000, ierr)          ! NaN まで行っても検出できるか
  call check(ierr == 2, 'diverge -> ierr=2')

  print '(a)', 'test_chain: all passed'
contains
  subroutine check(ok, msg)
    logical, intent(in) :: ok
    character(*), intent(in) :: msg
    if (.not. ok) then
      print '(2a)', 'FAILED: ', msg
      error stop 1
    end if
  end subroutine
end program test_chain
