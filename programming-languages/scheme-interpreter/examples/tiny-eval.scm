; An evaluator inside the evaluator: numbers, names, quote, if, lambda and calls, for programs written as data.
; An environment is an association list here, so a closure is a list of three things that can be looked at.

(define (evaluate expression environment)
  (cond ((symbol? expression) (lookup expression environment))
        ((not (pair? expression)) expression)
        ((eq? (car expression) 'quote) (cadr expression))
        ((eq? (car expression) 'if)
         (if (evaluate (cadr expression) environment)
             (evaluate (caddr expression) environment)
             (evaluate (cadr (cddr expression)) environment)))
        ((eq? (car expression) 'lambda)
         (list 'closure (cdr expression) environment))
        (else
         (let ((values (map (lambda (part) (evaluate part environment)) expression)))
           (call (car values) (cdr values))))))

(define (lookup name environment)
  (let ((entry (assq name environment)))
    (if entry (cdr entry) (error "the tiny evaluator does not know" name))))

; The body runs in the environment of the closure, and not in the one of the call.
(define (call procedure arguments)
  (if (procedure? procedure)
      (apply procedure arguments)
      (let ((parameters (car (cadr procedure)))
            (body (cadr (cadr procedure)))
            (environment (caddr procedure)))
        (evaluate body (append (map cons parameters arguments) environment)))))

(define start
  (list (cons '+ +) (cons '- -) (cons '* *) (cons '= =)))

(define (try expression)
  (write expression)
  (newline)
  (display "  => ")
  (write (evaluate expression start))
  (newline))

(try '(+ 1 (* 2 3)))
(try '(((lambda (x) (lambda (y) (- x y))) 10) 3))
(try '((lambda (x) (if (= x 0) 'zero 'potato)) 7))

; There is no define, but a procedure can get itself as an argument.
(try '((lambda (f) (f f 10))
       (lambda (f n) (if (= n 0) 1 (* n (f f (- n 1)))))))

; What a closure is made of, with an environment of one name.
(write (evaluate '(lambda (x) (+ x y)) (list (cons 'y 41))))
(newline)
