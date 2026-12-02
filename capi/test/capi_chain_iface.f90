module capi_chain_iface
  use iso_c_binding
  implicit none
  interface
    function fortlib_chain_create(n, k, dt) result(h) bind(C)
      import
      integer(c_int), value :: n
      real(c_double), intent(in), optional :: k
      real(c_double), intent(in), optional :: dt
      type(c_ptr) :: h
    end function
    subroutine fortlib_chain_destroy(h) bind(C)
      import
      type(c_ptr), value :: h
    end subroutine
    function fortlib_chain_set_positions(h, n, x) result(s) bind(C)
      import
      type(c_ptr), value :: h
      integer(c_int), value :: n
      real(c_double) :: x(*)
      integer(c_int) :: s
    end function
    function fortlib_chain_get_state(h, n, x, v) result(s) bind(C)
      import
      type(c_ptr), value :: h
      integer(c_int), value :: n
      real(c_double) :: x(*), v(*)
      integer(c_int) :: s
    end function
    function fortlib_chain_run(h, nsteps) result(s) bind(C)
      import
      type(c_ptr), value :: h
      integer(c_int), value :: nsteps
      integer(c_int) :: s
    end function
    function fortlib_chain_energy(h, e) result(s) bind(C)
      import
      type(c_ptr), value :: h
      real(c_double) :: e
      integer(c_int) :: s
    end function
  end interface
end module capi_chain_iface
