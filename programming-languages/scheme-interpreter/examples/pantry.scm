; List operations, on the pantry of a family of raccoons. The procedures of the first part are in the library
; too; here they are written again to show how they work.

(define (count-items items)
  (if (null? items)
      0
      (+ 1 (count-items (cdr items)))))

(define (join left right)
  (if (null? left)
      right
      (cons (car left) (join (cdr left) right))))

(define (backwards items)
  (define (go items result)
    (if (null? items)
        result
        (go (cdr items) (cons (car items) result))))
  (go items '()))

; Every thing in a tree of lists, from left to right.
(define (flatten tree)
  (cond ((null? tree) '())
        ((pair? tree) (append (flatten (car tree)) (flatten (cdr tree))))
        (else (list tree))))

(define (without-repeats items)
  (backwards
   (fold-left (lambda (seen item) (if (member item seen) seen (cons item seen)))
              '()
              items)))

(define (show label value)
  (display label)
  (display ": ")
  (write value)
  (newline))

(define shelves
  '((top (honey (secret cookies)))
    (middle (beans beans corn))
    (bottom (pizza-crust (older pizza-crust) beans))))

(define things (flatten (map cadr shelves)))

(show "things" things)
(show "how many" (count-items things))
(show "backwards" (backwards things))
(show "without repeats" (without-repeats things))
(show "more things" (join '(half-a-sandwich) (list (car things))))

; An association list is a list of pairs: a key, and what goes with it.

(define (add-one key table)
  (cond ((null? table) (list (cons key 1)))
        ((eq? key (caar table)) (cons (cons key (+ 1 (cdar table))) (cdr table)))
        (else (cons (car table) (add-one key (cdr table))))))

(define (tally items)
  (fold-left (lambda (table item) (add-one item table)) '() items))

(define counts (tally things))

(show "tally" counts)
(show "beans" (cdr (assq 'beans counts)))
(show "carrots" (assq 'carrots counts))
(show "most common first"
      (map car (list-sort (lambda (a b) (> (cdr a) (cdr b))) counts)))
