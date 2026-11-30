! The binomial calculator in Fortran. It asks for n, x, p and a condition, as binomial_distribution.c does,
! checks them in the same way and prints the same lines, colours included, so that both programs give the same
! output for the same input.
program binomial_distribution
    use, intrinsic :: iso_fortran_env, only: int64
    use, intrinsic :: ieee_arithmetic, only: ieee_is_nan
    implicit none
    integer, parameter :: qp = 16
    character(len=*), parameter :: reset = achar(27)//'[0m', bold = achar(27)//'[1m'
    character(len=*), parameter :: red = achar(27)//'[31m', green = achar(27)//'[32m'
    character(len=*), parameter :: blue = achar(27)//'[34m'
    character(len=*), parameter :: rule = '-------------------------'
    real(qp) :: n, x, p, q
    real(qp) :: bin_dis, bin_dis_cumulative_le, bin_dis_cumulative_lt
    real(qp) :: bin_dis_cumulative_ge, bin_dis_cumulative_gt
    integer :: condition, ios
    integer(int64) :: i

    bin_dis = 0
    bin_dis_cumulative_le = 0
    bin_dis_cumulative_lt = 0
    bin_dis_cumulative_ge = 0
    bin_dis_cumulative_gt = 0

    write (*, '(a)') bold//green//'Please enter the values:'
    write (*, '(a)', advance='no') blue//'{n} Number of trials (e.g. 10) -> '//reset
    read (*, *, iostat=ios) n
    if (rejected(ios, n, 1.0_qp, 20.0_qp, .true.)) then
        call fail('The {n} Number of trials must be a whole number from 1 to 20, because a larger value '// &
                  'exceeds the limit of long long int')
    end if
    write (*, '(a)', advance='no') bold//blue//'{x} Number of successes desired (e.g. 5) -> '//reset
    read (*, *, iostat=ios) x
    if (rejected(ios, x, 0.0_qp, n, .true.)) then
        call fail('The {x} Number of successes desired must be a whole number from zero to {n}')
    end if
    write (*, '(a)', advance='no') bold//blue// &
        '{p} Probability of getting success in one trial (e.g. 0.5) -> '//reset
    read (*, *, iostat=ios) p
    if (rejected(ios, p, 0.0_qp, 1.0_qp, .false.)) then
        call fail('The {p} Probability of getting success in one trial must be in the interval [0,1]')
    end if
    q = 1 - p
    write (*, '(a)') bold//blue//'{q} Probability of getting a failure in one trial -> '//fixed(q, 6)
    write (*, '(a)') reset
    write (*, '(a)') bold//blue//"Choose a condition [0 for = | 1 for <= | 2 for >= | -1 for 'all'] (e.g. 0) "
    write (*, '(a)', advance='no') '-> '//reset
    read (*, *, iostat=ios) condition
    if (ios /= 0) then
        call fail('The condition must be 0, 1, 2 or -1')
    else if (condition < -1 .or. condition > 2) then
        call fail('The condition must be 0, 1, 2 or -1')
    end if

    if (condition == -1) then
        ! cumulative: x or fewer successes, then x or more
        do i = 0, int(x, int64)
            bin_dis = binomial(n, real(i, qp), p, q)
            bin_dis_cumulative_le = bin_dis_cumulative_le + bin_dis
            if (i /= int(x, int64)) bin_dis_cumulative_lt = bin_dis_cumulative_lt + bin_dis
        end do
        do i = int(x, int64), int(n, int64)
            bin_dis = binomial(n, real(i, qp), p, q)
            bin_dis_cumulative_ge = bin_dis_cumulative_ge + bin_dis
            if (i /= int(x, int64)) bin_dis_cumulative_gt = bin_dis_cumulative_gt + bin_dis
        end do
        bin_dis = binomial(n, x, p, q)
    end if

    if (condition == 0) then
        bin_dis = binomial(n, x, p, q)
    end if
    if (condition == 1) then
        do i = 0, int(x, int64)
            bin_dis = bin_dis + binomial(n, real(i, qp), p, q)
        end do
    end if
    if (condition == 2) then
        do i = int(x, int64), int(n, int64)
            bin_dis = bin_dis + binomial(n, real(i, qp), p, q)
        end do
    end if

    write (*, '(a)') ''
    if (condition /= -1) then
        select case (condition)
        case (1)
            call print_probability(bold//green//'P(x<=', x, bin_dis)
        case (2)
            call print_probability(bold//green//'P(x>=', x, bin_dis)
        case default
            call print_probability(bold//green//'P(x=', x, bin_dis)
        end select
    else
        call print_probability(bold//green//'P(x=', x, bin_dis)
        call print_probability('P(x<=', x, bin_dis_cumulative_le)
        call print_probability('P(x<', x, bin_dis_cumulative_lt)
        call print_probability('P(x>=', x, bin_dis_cumulative_ge)
        call print_probability('P(x>', x, bin_dis_cumulative_gt)
    end if
    write (*, '(a)') ''
    write (*, '(a)') rule
    write (*, '(a)') '- n: '//fixed(n, 6)
    write (*, '(a)') '- x: '//fixed(x, 6)
    write (*, '(a)') '- p: '//fixed(p, 6)
    write (*, '(a)') '- q: '//fixed(q, 6)
    write (*, '(a)', advance='no') reset

contains

    ! Whether a value read with status ios is rejected: unread, not a number, outside [low, high] or, when
    ! whole is set, with a fraction.
    logical function rejected(ios, value, low, high, whole)
        integer, intent(in) :: ios
        real(qp), intent(in) :: value, low, high
        logical, intent(in) :: whole
        rejected = .true.
        if (ios /= 0) return
        if (ieee_is_nan(value)) return
        if (value < low .or. value > high) return
        if (whole .and. value - aint(value) > 0) return
        rejected = .false.
    end function rejected

    ! Prints the message in red and stops with exit status 1.
    subroutine fail(message)
        character(len=*), intent(in) :: message
        write (*, '(a)') red//message//reset
        stop 1, quiet = .true.
    end subroutine fail

    ! Prints "<prefix><x>) = <probability> = <percentage>%".
    subroutine print_probability(prefix, x, probability)
        character(len=*), intent(in) :: prefix
        real(qp), intent(in) :: x, probability
        write (*, '(a)') prefix//fixed(x, 6)//') = '//fixed(probability, 6)//' = '// &
            fixed(probability*100, 2)//'%'
    end subroutine print_probability

    ! The value with the given number of decimals, as printf("%.<decimals>Lf") writes it.
    function fixed(value, decimals) result(text)
        real(qp), intent(in) :: value
        integer, intent(in) :: decimals
        character(len=:), allocatable :: text
        character(len=48) :: buffer
        character(len=16) :: edit
        write (edit, '(a, i0, a)') '(F48.', decimals, ')'
        write (buffer, edit) value
        text = trim(adjustl(buffer))
    end function fixed

    ! n! for a whole n from 0 to 20; 20! is the largest that fits in a 64-bit integer.
    recursive function factorial(n) result(fact)
        integer(int64), intent(in) :: n
        integer(int64) :: fact
        if (n <= 0) then
            fact = 1
        else
            fact = n*factorial(n - 1)
        end if
    end function factorial

    ! P(X = x) for n trials with probability of success p and of failure q.
    real(qp) function binomial(n, x, p, q)
        real(qp), intent(in) :: n, x, p, q
        integer(int64) :: whole_n, whole_x
        whole_n = int(n, int64)
        whole_x = int(x, int64)
        binomial = real(factorial(whole_n)/(factorial(whole_n - whole_x)*factorial(whole_x)), qp)* &
                   p**whole_x*q**(whole_n - whole_x)
    end function binomial

end program binomial_distribution
