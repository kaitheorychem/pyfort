! 例2: コマンドライン引数で受け取った数値の合計を出力
program sum_args
  implicit none
  integer :: i, n, ios
  real(8) :: x, total
  character(len=64) :: arg

  n = command_argument_count()
  total = 0d0
  do i = 1, n
    call get_command_argument(i, arg)
    read(arg, *, iostat=ios) x
    if (ios /= 0) then
      write(0, '(a)') 'error: not a number: '//trim(arg)
      error stop 2
    end if
    total = total + x
  end do
  print '(es24.16)', total
end program sum_args
