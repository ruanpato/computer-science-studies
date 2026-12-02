; n cats on a chessboard of sofas, one in each row. A cat stares along its row, its column and its diagonals, and
; two cats that see each other fight. Where can they all nap? A placement is the list of the columns, with the
; last row first.

; Whether a new cat in this column sees one of the cats already placed, the nearest row first.
(define (peaceful? column cats)
  (define (go cats distance)
    (or (null? cats)
        (and (not (= (car cats) column))
             (not (= (abs (- (car cats) column)) distance))
             (go (cdr cats) (+ distance 1)))))
  (go cats 1))

(define (placements n)
  (define columns (iota n 1))
  (define (place rows)
    (if (= rows 0)
        '(())
        (apply append
               (map (lambda (cats)
                      (map (lambda (column) (cons column cats))
                           (filter (lambda (column) (peaceful? column cats)) columns)))
                    (place (- rows 1))))))
  (place n))

(define (draw cats n)
  (for-each (lambda (cat)
              (for-each (lambda (column) (display (if (= column cat) " @" " .")))
                        (iota n 1))
              (newline))
            cats))

(for-each (lambda (n)
            (display n)
            (display " cats: ")
            (display (length (placements n)))
            (display " peaceful naps")
            (newline))
          (iota 8 1))
(newline)
(draw (car (placements 8)) 8)
