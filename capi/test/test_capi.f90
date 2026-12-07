! core を直接呼んだ結果と、C API 経由の結果が一致するか
program test_capi
  use iso_c_binding
  use chain_mod
  use capi_chain_iface
  implicit none
  integer, parameter :: n = 100
  type(chain_t) :: c
  type(c_ptr) :: h
  real(8) :: x0(n), x1(n), v1(n), e_direct, e_capi
  integer :: i, ierr

  x0 = [(sin(0.1d0*i), i = 1, n)]

  call init_chain(c, n, k=2d0)
  call set_positions(c, x0)
  call run(c, 1000, ierr)
  e_direct = energy(c)

  h = fortlib_chain_create(n, k=2d0)   ! dt は省略 (C からは NULL)
  call check(fortlib_chain_set_positions(h, n, x0) == 0, 'set_positions')
  call check(fortlib_chain_run(h, 1000) == 0, 'run')
  call check(fortlib_chain_energy(h, e_capi) == 0, 'energy')
  call check(fortlib_chain_get_state(h, n, x1, v1) == 0, 'get_state')
  call check(e_capi == e_direct, 'energy matches')       ! ビット単位で一致するはず
  call check(all(x1 == c%x), 'positions match')

  ! エラー系
  call check(fortlib_chain_run(h, -1) == 1, 'nsteps<0 -> 1')
  call check(fortlib_chain_set_positions(h, n-1, x0) == -2, 'size mismatch -> -2')
  call check(fortlib_chain_run(c_null_ptr, 1) == -1, 'null handle -> -1')
  call check(.not. c_associated(fortlib_chain_create(1)), 'n<2 -> NULL')
  call fortlib_chain_destroy(h)

  ! optional 引数: 省略すると core のデフォルト (k=1)、渡すとその値になる
  ! 全点の変位が 1 だと両端のバネだけが伸びるので energy = k
  call check(energy_of(fortlib_chain_create(5)) == 1d0, 'k omitted -> default 1')
  call check(energy_of(fortlib_chain_create(5, k=3d0)) == 3d0, 'k=3 passed')
  print '(a)', 'test_capi: all passed'
contains
  real(8) function energy_of(hh)
    type(c_ptr), intent(in) :: hh
    real(8) :: ones(5)
    integer :: st
    ones = 1d0
    st = fortlib_chain_set_positions(hh, 5, ones)
    st = fortlib_chain_energy(hh, energy_of)
    call fortlib_chain_destroy(hh)
  end function
  subroutine check(ok, msg)
    logical, intent(in) :: ok
    character(*), intent(in) :: msg
    if (.not. ok) then
      print '(2a)', 'FAILED: ', msg
      error stop 1
    end if
  end subroutine
end program test_capi
