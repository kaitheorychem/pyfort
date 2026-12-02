! 例4: ファイル経由の受け渡し
!   入力ファイル(namelist) を読み、1次元熱伝導方程式を陽解法で解いて
!   結果を出力ファイル(x, T の2列テキスト)に書く
program heat1d
  implicit none
  integer :: nx = 51, nsteps = 500
  real(8) :: alpha = 1d0, length = 1d0
  character(len=256) :: infile, outfile
  integer :: i, step, u
  real(8) :: dx, dt
  real(8), allocatable :: T(:), Tn(:)
  namelist /params/ nx, nsteps, alpha, length

  if (command_argument_count() /= 2) error stop 'usage: heat1d input.nml output.dat'
  call get_command_argument(1, infile)
  call get_command_argument(2, outfile)

  open(newunit=u, file=infile, status='old', action='read')
  read(u, nml=params)
  close(u)

  dx = length / (nx - 1)
  dt = 0.4d0 * dx*dx / alpha        ! 安定条件 dt <= 0.5 dx^2/alpha
  allocate(T(nx), Tn(nx))
  ! 初期条件: sin 分布、境界は 0 固定
  do i = 1, nx
    T(i) = sin(acos(-1d0) * (i-1) * dx / length)
  end do

  do step = 1, nsteps
    Tn(2:nx-1) = T(2:nx-1) + alpha*dt/dx**2 * (T(3:nx) - 2*T(2:nx-1) + T(1:nx-2))
    Tn(1) = 0d0; Tn(nx) = 0d0
    T = Tn
  end do

  open(newunit=u, file=outfile, status='replace', action='write')
  write(u, '(a, es24.16)') '# t = ', nsteps*dt
  do i = 1, nx
    write(u, '(2es24.16)') (i-1)*dx, T(i)
  end do
  close(u)
end program heat1d
