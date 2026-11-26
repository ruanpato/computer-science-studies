def prime_or_one(x):
    divisors = 0
    for i in range(1, x + 1):
        if x % i == 0:
            divisors += 1
    if divisors == 2:
        return x
    return 1


product = 1
for y in range(92, 1479):
    product *= prime_or_one(y)
print(product)
