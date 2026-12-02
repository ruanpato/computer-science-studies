; State without global variables. The balance of an account is a variable of the call that opened it, and the
; only ways to reach it are the procedures that the call gave back.

(define (open-account owner)
  (define crumbs 0)
  (define history '())
  (define (record! what amount)
    (set! history (cons (list what amount) history)))
  (define (deposit! amount)
    (set! crumbs (+ crumbs amount))
    (record! 'in amount)
    crumbs)
  (define (withdraw! amount)
    (if (> amount crumbs)
        'not-enough-crumbs
        (begin
          (set! crumbs (- crumbs amount))
          (record! 'out amount)
          crumbs)))
  (lambda (message . arguments)
    (case message
      ((deposit) (apply deposit! arguments))
      ((withdraw) (apply withdraw! arguments))
      ((balance) crumbs)
      ((statement) (cons owner (reverse history)))
      (else (error "the teller does not understand" message)))))

(define (show label value)
  (display label)
  (display ": ")
  (write value)
  (newline))

(define antonia (open-account "Antonia"))
(define antonio (open-account "Antonio"))

(show "Antonia brings 10 crumbs" (antonia 'deposit 10))
(show "Antonio brings 3" (antonio 'deposit 3))
(show "Antonia takes 4" (antonia 'withdraw 4))
(show "Antonio wants 50" (antonio 'withdraw 50))
(show "Antonia has" (antonia 'balance))
(show "Antonio has" (antonio 'balance))
(show "statement" (antonia 'statement))

; The same definitions again, for another account, are another crumbs and another history.
(define (transfer! from to amount)
  (let ((result (from 'withdraw amount)))
    (if (number? result) (to 'deposit amount) result)))

(show "transfer of 2" (transfer! antonia antonio 2))
(show "transfer of 200" (transfer! antonia antonio 200))
(show "balances" (map (lambda (account) (account 'balance)) (list antonia antonio)))
