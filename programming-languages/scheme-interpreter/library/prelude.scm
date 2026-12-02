; The part of the library that is written in Scheme. It is loaded before every program, so a program can use
; these procedures or define its own with the same names.

; Pairs inside pairs

(define (caar pair) (car (car pair)))
(define (cadr pair) (car (cdr pair)))
(define (cdar pair) (cdr (car pair)))
(define (cddr pair) (cdr (cdr pair)))
(define (caddr pair) (car (cddr pair)))
(define (cdddr pair) (cdr (cddr pair)))

; Numbers

(define (zero? n) (= n 0))
(define (positive? n) (> n 0))
(define (negative? n) (< n 0))
(define (even? n) (= (remainder n 2) 0))
(define (odd? n) (not (even? n)))
(define (square n) (* n n))
(define (exact-integer? n) (and (integer? n) (exact? n)))

; Gives the list back, or stops with the name of the procedure that needed one.
(define (checked name items)
  (if (list? items)
      items
      (error (string-append name ": expected a list, got") items)))

; Procedures that take or give procedures

(define (identity value) value)

(define (compose . procedures)
  (define (pair f g)
    (lambda arguments (f (apply g arguments))))
  (fold-right pair identity procedures))

; From the first element to the last. The recursive call is the last thing that the procedure does, so a
; long list needs no more stack than a short one.
(define (fold-left combine start items)
  (define (go result items)
    (if (null? items)
        result
        (go (combine result (car items)) (cdr items))))
  (go start (checked "fold-left" items)))

; From the last element to the first: on a reversed list that is a loop too.
(define (fold-right combine start items)
  (fold-left (lambda (result item) (combine item result))
             start
             (reverse (checked "fold-right" items))))

(define (reduce combine default items)
  (if (null? (checked "reduce" items))
      default
      (fold-left (lambda (result item) (combine item result)) (car items) (cdr items))))

; With more than one list, map and for-each stop at the end of the shortest.
(define (map procedure first . others)
  (define (map-one items result)
    (if (null? items)
        (reverse result)
        (map-one (cdr items) (cons (procedure (car items)) result))))
  (define (map-many lists result)
    (if (any null? lists)
        (reverse result)
        (map-many (map cdr lists)
                  (cons (apply procedure (map car lists)) result))))
  (if (null? others)
      (map-one (checked "map" first) '())
      (map-many (map (lambda (items) (checked "map" items)) (cons first others)) '())))

(define (for-each procedure first . others)
  (define (each-many lists)
    (unless (any null? lists)
      (apply procedure (map car lists))
      (each-many (map cdr lists))))
  (each-many (map (lambda (items) (checked "for-each" items)) (cons first others))))

(define (filter keep? items)
  (fold-right (lambda (item kept) (if (keep? item) (cons item kept) kept))
              '()
              (checked "filter" items)))

; any gives the first true value, and every the last one.
(define (any test items)
  (define (go items)
    (cond ((null? items) #f)
          ((null? (cdr items)) (test (car items)))
          (else (or (test (car items)) (go (cdr items))))))
  (go (checked "any" items)))

(define (every test items)
  (define (go items)
    (cond ((null? items) #t)
          ((null? (cdr items)) (test (car items)))
          (else (and (test (car items)) (go (cdr items))))))
  (go (checked "every" items)))

; Lists

(define (list-tail items count)
  (if (= count 0)
      items
      (list-tail (cdr items) (- count 1))))

(define (list-ref items position)
  (car (list-tail items position)))

(define (last items)
  (if (null? (cdr items))
      (car items)
      (last (cdr items))))

; (iota 3) is (0 1 2), and (iota 3 10 5) is (10 15 20).
(define (iota count . options)
  (define start (if (null? options) 0 (car options)))
  (define step (if (or (null? options) (null? (cdr options))) 1 (cadr options)))
  (let loop ((index (- count 1)) (result '()))
    (if (< index 0)
        result
        (loop (- index 1) (cons (+ start (* index step)) result)))))

(define (member item items . same)
  (define same? (if (null? same) equal? (car same)))
  (let loop ((items items))
    (cond ((null? items) #f)
          ((same? item (car items)) items)
          (else (loop (cdr items))))))

; Association lists: lists of pairs of a key and what goes with it.

(define (assoc key entries . same)
  (define same? (if (null? same) equal? (car same)))
  (let loop ((entries entries))
    (cond ((null? entries) #f)
          ((same? key (caar entries)) (car entries))
          (else (loop (cdr entries))))))

(define (assq key entries) (assoc key entries eq?))
(define (assv key entries) (assoc key entries eqv?))

; Merge sort. Elements that are equal keep their order.
(define (list-sort before? items)
  (define (merge left right result)
    (cond ((null? left) (append (reverse result) right))
          ((null? right) (append (reverse result) left))
          ((before? (car right) (car left))
           (merge left (cdr right) (cons (car right) result)))
          (else (merge (cdr left) right (cons (car left) result)))))
  ; The first count elements of the list, sorted.
  (define (sort items count)
    (if (= count 1)
        (list (car items))
        (let ((half (quotient count 2)))
          (merge (sort items half)
                 (sort (list-tail items half) (- count half))
                 '()))))
  (if (null? items)
      '()
      (sort items (length (checked "list-sort" items)))))

; Text

(define (string-join strings separator)
  (if (null? strings)
      ""
      (fold-left (lambda (text item) (string-append text separator item))
                 (car strings)
                 (cdr strings))))
