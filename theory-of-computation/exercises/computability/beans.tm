# The jar of Café Quântico, one 1 for each bean. With an even number of beans, half of them go to the grinder; with
# an odd number n, the owner buys beans until there are (3n + 1) / 2. The machine stops when one bean is left.
#
# It counts the pairs on the second tape. For n = 2k, it takes k beans away; for n = 2k + 1, it adds k + 1.
alphabet  1
tapes     2
states    pair half odd add take home last
start     pair
accept    last

# Go over the beans, with a mark on the second tape for each pair.
pair 1 _ -> half 1 _ R S
half 1 _ -> pair 1 1 R R
pair _ _ -> take _ _ L L
half _ _ -> odd  _ _ S L

# Odd: with no pair there is one bean, and that is the end. Otherwise add one, and one more for each pair.
odd  _ _ -> last _ _ S S
odd  _ 1 -> add  1 1 R S
add  _ 1 -> add  1 _ R L
add  _ _ -> home _ _ L R

# Even: take one bean away for each pair.
take 1 1 -> take _ _ L L
take * _ -> home * _ S R

# Back to the first bean.
home 1 _ -> home 1 _ L S
home _ _ -> pair _ _ R S
