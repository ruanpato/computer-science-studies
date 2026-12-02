; The Pantry Raid, a game where a raccoon collects four snacks in a dark pantry while a sleepy dog wanders about.
; Moves come from the console, one letter each: w up, a left, s down, d right, q to give up. The dog takes a step
; in a random direction after every move. The raccoon waits outside for as many turns of a loop as the letters of
; its name add up to, so another name finds other random numbers.
.equ WIDTH 12                               ; of a row of the map, with the end of the line
.equ SNACKS 4

start:          LOAD title
                CALL print_text
read_name:      LOAD CONSOLE_IN
                JNEG end_of_input
                STORE letter
                SUB #'\n'
                JZERO night
                LOAD luck
                ADD letter
                STORE luck
                JUMP read_name

night:          CALL print_line
wait_outside:   LOAD luck
                JZERO play
                SUB #1
                STORE luck
                JUMP wait_outside

play:           CALL draw
ask:            LOAD question
                CALL print_text
read_move:      LOAD CONSOLE_IN
                JNEG end_of_input
                STORE letter
                SUB #'\n'
                JZERO read_move
                LOAD letter
                SUB #' '
                JZERO read_move
                CALL print_line
                LOAD letter
                SUB #'q'
                JZERO give_up
                LOAD letter
                SUB #'w'
                JZERO move_up
                LOAD letter
                SUB #'a'
                JZERO move_left
                LOAD letter
                SUB #'s'
                JZERO move_down
                LOAD letter
                SUB #'d'
                JZERO move_right
                LOAD unknown
                CALL print_text
                JUMP ask

move_up:        LOAD #-WIDTH
                JUMP move
move_left:      LOAD #-1
                JUMP move
move_down:      LOAD #WIDTH
                JUMP move
move_right:     LOAD #1
move:           ADD raccoon
                STORE target
                LOAD turns
                ADD #1
                STORE turns
                LOAD (target)
                SUB #'#'
                JZERO bonk
                LOAD target
                STORE raccoon
                SUB dog
                JZERO caught
                LOAD (raccoon)
                SUB #'*'
                JZERO snack
                JUMP dog_turn

bonk:           LOAD wall
                CALL print_text
                JUMP dog_turn

snack:          LOAD #'.'
                STORE (raccoon)
                LOAD crunch
                CALL print_text
                LOAD snacks_left
                SUB #1
                STORE snacks_left
                JZERO won

; The dog tries one of the four directions, and stays where it is when there is a wall.
dog_turn:       LOAD RANDOM
                AND #3
                ADD directions
                STORE target
                LOAD (target)
                ADD dog
                STORE target
                LOAD (target)
                SUB #'#'
                JZERO dog_done
                LOAD target
                STORE dog
                SUB raccoon
                JZERO caught
dog_done:       JUMP play

won:            CALL draw
                LOAD victory
                JUMP finish
caught:         CALL draw
                LOAD defeat
                JUMP finish
give_up:        LOAD retreat
                JUMP finish
end_of_input:   LOAD silence
finish:         CALL print_text
                LOAD turns
                CALL print_number
                LOAD moves
                CALL print_text
                LOAD snacks_left
                HALT

; Draws the map, with the two animals over it, and what is left to collect.
draw:           .word 0
                LOAD map
                STORE cell
draw_next:      LOAD (cell)
                JZERO draw_done
                LOAD cell
                SUB raccoon
                JZERO draw_raccoon
                LOAD cell
                SUB dog
                JZERO draw_dog
                LOAD (cell)
draw_cell:      STORE CONSOLE_OUT
                LOAD cell
                ADD #1
                STORE cell
                JUMP draw_next
draw_raccoon:   LOAD cell
                SUB dog
                JZERO draw_both
                LOAD #'R'
                JUMP draw_cell
draw_dog:       LOAD #'D'
                JUMP draw_cell
draw_both:      LOAD #'!'
                JUMP draw_cell
draw_done:      LOAD left
                CALL print_text
                LOAD snacks_left
                CALL print_number
                CALL print_line
                JUMP (draw)

letter:         .word 0
luck:           .word 0
turns:          .word 0
snacks_left:    .word SNACKS
raccoon:        .word map_text+WIDTH+1
dog:            .word map_text+WIDTH+WIDTH+WIDTH+6
target:         .word 0
cell:           .word 0
directions:     .word steps
steps:          .word -WIDTH, -1, WIDTH, 1

map:            .word map_text
title:          .word title_text
question:       .word question_text
unknown:        .word unknown_text
wall:           .word wall_text
crunch:         .word crunch_text
left:           .word left_text
victory:        .word victory_text
defeat:         .word defeat_text
retreat:        .word retreat_text
silence:        .word silence_text
moves:          .word moves_text

map_text:       .string "###########\n#...#....*#\n#.#.#.##..#\n#*#....#.##\n#...##...*#\n#.#..*.#..#\n###########\n"
title_text:     .string "THE PANTRY RAID\nName of the raccoon: "
question_text:  .string "w a s d, or q: "
unknown_text:   .string "The raccoon only knows w, a, s, d and q.\n"
wall_text:      .string "Bonk! A shelf.\n"
crunch_text:    .string "Crunch!\n"
left_text:      .string "Snacks left: "
victory_text:   .string "The pantry is empty and the raccoon is round. "
defeat_text:    .string "Woof! The dog is awake and wants a share. "
retreat_text:   .string "The raccoon leaves on tiptoe. "
silence_text:   .string "\nThe raccoon fell asleep waiting for you. "
moves_text:     .string " moves.\n"

.include "lib.asm"
