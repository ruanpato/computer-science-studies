code, quantity = input().split()
if code == "1":
    print(f"Total: R$ {int(quantity) * 4.00:.2f}")
elif code == "2":
    print(f"Total: R$ {int(quantity) * 4.50:.2f}")
elif code == "3":
    print(f"Total: R$ {int(quantity) * 5.00:.2f}")
elif code == "4":
    print(f"Total: R$ {int(quantity) * 2.00:.2f}")
elif code == "5":
    print(f"Total: R$ {int(quantity) * 1.50:.2f}")
