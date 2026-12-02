! ===== Fortran担当が書くコード =====
! 1次元のバネでつながった粒子鎖を Velocity Verlet で時間発展させる。
! C や Python のことは気にせず普通の Fortran で書く (以下はあえて C から直接呼べない書き方):
!   - 派生型 (allocatable 成分を持つ)
!   - 形状引継ぎ配列 x(:)
!   - optional 引数
!   - 関数名・引数の流儀がバラバラ
module chain_mod
  implicit none
  private
  public :: chain_t, init_chain, set_positions, run, energy

  type :: chain_t
    integer :: n = 0
    real(8) :: k = 1d0, mass = 1d0, dt = 1d-2
    real(8), allocatable :: x(:), v(:), f(:)
  end type chain_t

contains

  subroutine init_chain(c, n, k, dt)
    type(chain_t), intent(out) :: c
    integer, intent(in) :: n
    real(8), intent(in), optional :: k, dt
    c%n = n
    if (present(k)) c%k = k
    if (present(dt)) c%dt = dt
    allocate(c%x(n), c%v(n), c%f(n))
    c%x = 0d0; c%v = 0d0
    call calc_force(c)
  end subroutine init_chain

  subroutine set_positions(c, x)
    type(chain_t), intent(inout) :: c
    real(8), intent(in) :: x(:)
    c%x = x
    call calc_force(c)
  end subroutine set_positions

  ! ierr: 0=正常, 1=nsteps不正, 2=発散
  subroutine run(c, nsteps, ierr)
    type(chain_t), intent(inout) :: c
    integer, intent(in) :: nsteps
    integer, intent(out), optional :: ierr
    integer :: s
    if (present(ierr)) ierr = 0
    if (nsteps < 0) then
      if (present(ierr)) ierr = 1
      return
    end if
    do s = 1, nsteps
      c%v = c%v + 0.5d0 * c%dt * c%f / c%mass
      c%x = c%x + c%dt * c%v
      call calc_force(c)
      c%v = c%v + 0.5d0 * c%dt * c%f / c%mass
    end do
    if (.not. all(abs(c%x) <= 1d10)) then   ! NaN との比較は常に偽なので、この形で NaN も検出
      if (present(ierr)) ierr = 2
    end if
  end subroutine run

  real(8) function energy(c)
    type(chain_t), intent(in) :: c
    energy = 0.5d0 * c%mass * sum(c%v**2) &
           + 0.5d0 * c%k * (sum((c%x(2:) - c%x(:c%n-1))**2) + c%x(1)**2 + c%x(c%n)**2)
  end function energy

  ! 両端は壁 (x=0) に固定されたバネ
  subroutine calc_force(c)
    type(chain_t), intent(inout) :: c
    integer :: n
    n = c%n
    c%f(2:n-1) = c%k * (c%x(1:n-2) - 2*c%x(2:n-1) + c%x(3:n))
    c%f(1) = c%k * (-2*c%x(1) + c%x(2))
    c%f(n) = c%k * (c%x(n-1) - 2*c%x(n))
  end subroutine calc_force

end module chain_mod
