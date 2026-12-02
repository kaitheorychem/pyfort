! 例5: ctypes から直接呼ぶためのライブラリ
!   bind(C) を付けると C 互換のシンボル名・呼び出し規約になる
module fortlib
  use iso_c_binding, only: c_int, c_double
  implicit none
contains

  ! スカラー: 値渡し (value)
  function add(a, b) result(c) bind(C, name='add')
    real(c_double), value :: a, b
    real(c_double) :: c
    c = a + b
  end function add

  ! 配列: 長さ n と先頭ポインタを受け取る (x は numpy 配列のメモリをそのまま参照)
  function dot(n, x, y) result(s) bind(C, name='dot')
    integer(c_int), value :: n
    real(c_double), intent(in) :: x(n), y(n)
    real(c_double) :: s
    s = sum(x*y)
  end function dot

  ! 配列を書き換えて返す (in-place)
  subroutine scale_inplace(n, x, factor) bind(C, name='scale_inplace')
    integer(c_int), value :: n
    real(c_double), intent(inout) :: x(n)
    real(c_double), value :: factor
    x = x * factor
  end subroutine scale_inplace

  ! 2次元配列: 行列積 C = A B (Fortranは列優先なので numpy 側は order='F' で渡す)
  subroutine matmul_c(m, k, n, a, b, c) bind(C, name='matmul_c')
    integer(c_int), value :: m, k, n
    real(c_double), intent(in)  :: a(m, k), b(k, n)
    real(c_double), intent(out) :: c(m, n)
    c = matmul(a, b)
  end subroutine matmul_c

end module fortlib
