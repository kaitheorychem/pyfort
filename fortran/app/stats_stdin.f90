! 例3: 標準入力から 1行1数値 を読み込み、件数・平均・標準偏差を出力
program stats_stdin
  implicit none
  integer :: n, ios
  real(8) :: x, s, s2, mean, sd

  n = 0; s = 0d0; s2 = 0d0
  do
    read(*, *, iostat=ios) x
    if (ios /= 0) exit
    n = n + 1
    s = s + x
    s2 = s2 + x*x
  end do
  if (n == 0) error stop 'no input'
  mean = s / n
  sd = sqrt(max(s2/n - mean**2, 0d0))
  print '(i0, 1x, es24.16, 1x, es24.16)', n, mean, sd
end program stats_stdin
