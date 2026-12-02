! ===== C互換API層 (Python 担当が書く) =====
! core の手続きを 1対1 で bind(C) に変換するだけ。整理はしない。
! 規約:
!   - 派生型はハンドル (void*) として渡す: create/destroy で寿命管理
!   - 配列は 長さ + 先頭アドレス (コピーしない)
!   - optional 引数はポインタで受ける。C の NULL / Python の None が「省略」になり、
!     core の optional 引数にそのまま渡せる (Fortran 2018)
!   - 戻り値は int のステータス (0 = 正常)。error stop は使わない
module capi_chain
  use iso_c_binding
  use chain_mod, only: chain_t, init_chain, set_positions, run, energy
  implicit none
  private

  integer(c_int), parameter :: OK = 0
  integer(c_int), parameter :: ERR_NULL = -1
  integer(c_int), parameter :: ERR_SIZE = -2

contains

  ! ハンドルから chain_t を取り出す。NULL なら ERR_NULL。
  ! n を渡すと配列長も確認し、合わなければ ERR_SIZE
  integer(c_int) function deref(h, c, n) result(stat)
    type(c_ptr), intent(in) :: h
    type(chain_t), pointer, intent(out) :: c
    integer(c_int), intent(in), optional :: n
    stat = ERR_NULL
    if (.not. c_associated(h)) return
    call c_f_pointer(h, c)
    stat = ERR_SIZE
    if (present(n)) then
      if (n /= c%n) return
    end if
    stat = OK
  end function deref

  ! k, dt は NULL ならデフォルト値。n < 2 なら NULL を返す
  function chain_create(n, k, dt) result(h) bind(C, name="fortlib_chain_create")
    integer(c_int), value :: n
    real(c_double), intent(in), optional :: k
    real(c_double), intent(in), optional :: dt
    type(c_ptr) :: h
    type(chain_t), pointer :: c
    h = c_null_ptr
    if (n < 2) return
    allocate(c)
    call init_chain(c, int(n), k=k, dt=dt)   ! 省略されたものは省略のまま渡る
    h = c_loc(c)
  end function chain_create

  subroutine chain_destroy(h) bind(C, name="fortlib_chain_destroy")
    type(c_ptr), value :: h
    type(chain_t), pointer :: c
    if (deref(h, c) /= OK) return
    deallocate(c)    ! allocatable 成分も自動で解放される
  end subroutine chain_destroy

  function chain_size(h) result(n) bind(C, name="fortlib_chain_size")
    type(c_ptr), value :: h
    integer(c_int) :: n
    type(chain_t), pointer :: c
    n = -1
    if (deref(h, c) /= OK) return
    n = c%n
  end function chain_size

  function chain_set_positions(h, n, x) result(stat) bind(C, name="fortlib_chain_set_positions")
    type(c_ptr), value :: h
    integer(c_int), value :: n
    real(c_double), intent(in) :: x(n)
    integer(c_int) :: stat
    type(chain_t), pointer :: c
    stat = deref(h, c, n)
    if (stat /= OK) return
    call set_positions(c, x)       ! 明示形状 x(n) → 形状引継ぎ x(:) はコピーなしで渡る
  end function chain_set_positions

  ! 内部配列を呼び出し側のバッファへコピー (Python 側の numpy 配列に書き込む)
  function chain_get_state(h, n, x, v) result(stat) bind(C, name="fortlib_chain_get_state")
    type(c_ptr), value :: h
    integer(c_int), value :: n
    real(c_double), intent(out) :: x(n)
    real(c_double), intent(out) :: v(n)
    integer(c_int) :: stat
    type(chain_t), pointer :: c
    stat = deref(h, c, n)
    if (stat /= OK) return
    x = c%x
    v = c%v
  end function chain_get_state

  ! core の ierr (1, 2) はそのまま正の値として返す
  function chain_run(h, nsteps) result(stat) bind(C, name="fortlib_chain_run")
    type(c_ptr), value :: h
    integer(c_int), value :: nsteps
    integer(c_int) :: stat
    type(chain_t), pointer :: c
    integer :: ierr
    stat = deref(h, c)
    if (stat /= OK) return
    call run(c, int(nsteps), ierr)
    stat = ierr
  end function chain_run

  function chain_energy(h, e) result(stat) bind(C, name="fortlib_chain_energy")
    type(c_ptr), value :: h
    real(c_double), intent(out) :: e
    integer(c_int) :: stat
    type(chain_t), pointer :: c
    stat = deref(h, c)
    if (stat /= OK) return
    e = energy(c)
  end function chain_energy

end module capi_chain
