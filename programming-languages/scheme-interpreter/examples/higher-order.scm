; Procedures that take and give procedures, in a pizzeria.

; A menu entry is (name price minutes).
(define menu
  '((margherita 30 8)
    (four-cheeses 38 9)
    (five-cheeses 47 9)
    (pineapple 12 9)
    (mystery 5 1)))

(define name car)
(define price cadr)
(define minutes caddr)

(define (show label value)
  (display label)
  (display ": ")
  (write value)
  (newline))

(show "names" (map name menu))
(show "one of each costs" (fold-left + 0 (map price menu)))
(show "quick ones" (map name (filter (lambda (pizza) (< (minutes pizza) 9)) menu)))
(show "cheapest first" (map name (list-sort (lambda (a b) (< (price a) (price b))) menu)))

; A procedure that makes procedures: by gives a comparison from a way to get a number.
(define (by measure)
  (lambda (a b) (< (measure a) (measure b))))

(define (best before? items)
  (reduce (lambda (a b) (if (before? a b) a b)) #f items))

(show "fastest" (name (best (by minutes) menu)))
(show "cheapest for its time"
      (name (best (by (lambda (pizza) (/ (price pizza) (minutes pizza)))) menu)))

; A discount is a procedure from a price to a price, so discounts can be composed. The last one applies first.
(define (percent-off percent) (lambda (price) (* price (- 1 (/ percent 100)))))
(define (minus amount) (lambda (price) (max 0 (- price amount))))

(define tuesday (percent-off 50))
(define birthday (minus 10))

(show "four cheeses, coupon and then Tuesday" ((compose tuesday birthday) 38))
(show "four cheeses, Tuesday and then coupon" ((compose birthday tuesday) 38))

; The exact cost of a slice: fractions do not round.
(show "a slice of five cheeses" (/ 47 8))
(show "eight slices" (* 8 (/ 47 8)))

; A procedure with its first arguments fixed.
(define (partial procedure . first)
  (lambda rest (apply procedure (append first rest))))

(show "with the box" (map (partial + 2) (map price menu)))
