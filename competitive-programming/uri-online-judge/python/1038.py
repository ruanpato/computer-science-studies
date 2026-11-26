code, quantity = input().split()
if code == "1":
    print("Total: R$ {:.2f}".format(int(quantity) * 4.00))
elif code == "2":
    print("Total: R$ {:.2f}".format(int(quantity) * 4.50))
elif code == "3":
    print("Total: R$ {:.2f}".format(int(quantity) * 5.00))
elif code == "4":
    print("Total: R$ {:.2f}".format(int(quantity) * 2.00))
elif code == "5":
    print("Total: R$ {:.2f}".format(int(quantity) * 1.50))
