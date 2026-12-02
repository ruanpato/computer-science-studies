; How many ways are there to put n potatoes in line for the photo? n! of them: n choices for the first place,
; and then the lines of the other n - 1.

(define (factorial n)
  (if (= n 0)
      1
      (* n (factorial (- n 1)))))

; The same product as a loop: the result so far goes along, and the recursive call is the last thing to do.
(define (factorial-loop n)
  (define (go n result)
    (if (= n 0)
        result
        (go (- n 1) (* n result))))
  (go n 1))

(define (pad-left text width)
  (if (< (string-length text) width)
      (pad-left (string-append " " text) width)
      text))

(define (show-row n)
  (display (pad-left (number->string n) 4))
  (display "  ")
  (display (factorial n))
  (newline))

(display "potatoes  photos")
(newline)
(for-each show-row '(0 1 2 3 5 10 20 30))
(newline)

(display "The loop agrees up to 100: ")
(display (every (lambda (n) (= (factorial n) (factorial-loop n))) (iota 101)))
(newline)

(display "Digits of 1000!: ")
(display (string-length (number->string (factorial-loop 1000))))
(newline)
