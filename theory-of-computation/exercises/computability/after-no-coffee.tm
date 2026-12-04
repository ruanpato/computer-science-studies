# Exercise T7: this machine runs the armadillo of turing-machines/examples/coffee.tm on .., on the second
# tape, and if the armadillo accepts, it runs combo.tm on its own word. Written by go test . -update.
alphabet  c b m
blank     _
tapes     2
states    write1 write2 back M.walk M.awake T.coffee T.biscuit T.coin T.back T.restore T.check T.rest T.done home
start     write1
accept    T.done
write1 * * -> write2 * . S R
write2 * * -> back * . S R
back * * -> home * * S L
home * _ -> M.walk * * S R
home * * -> home * * S L
M.walk * c -> M.awake * c S S
M.walk * * -> M.walk * * S R
M.awake * * -> T.coffee * * S S
T.coffee c * -> T.biscuit X * R S
T.coffee b * -> T.check b * R S
T.coffee M * -> T.rest M * R S
T.coffee _ * -> T.done _ * S S
T.biscuit c * -> T.biscuit c * R S
T.biscuit b * -> T.coin B * R S
T.biscuit M * -> T.restore M * L S
T.biscuit _ * -> T.restore _ * L S
T.coin b * -> T.coin b * R S
T.coin M * -> T.coin M * R S
T.coin m * -> T.back M * L S
T.back B * -> T.biscuit B * R S
T.back * * -> T.back * * L S
T.restore B * -> T.restore b * L S
T.restore c * -> T.restore c * L S
T.restore X * -> T.coffee X * R S
T.check b * -> T.check b * R S
T.check M * -> T.rest M * R S
T.check _ * -> T.done _ * S S
T.rest M * -> T.rest M * R S
T.rest _ * -> T.done _ * S S
