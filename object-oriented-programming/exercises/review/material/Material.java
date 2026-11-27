public class Material {
    private int code;
    private String name;
    private int stockQuantity;

    public void showMaterialData() {
        System.out.println(
                "Code: "
                        + this.code
                        + "\nName: "
                        + this.name
                        + "\nQuantity in stock: "
                        + this.stockQuantity);
    }

    public Material(String auxName, int auxCode) {
        this.name = auxName;
        this.code = auxCode;
        this.stockQuantity = 0;
    }

    public Material(int auxCode, String auxName, int auxStockQuantity) {
        this.code = auxCode;
        this.name = auxName;
        this.stockQuantity = auxStockQuantity;
    }

    public void setStockQuantity(int auxStockQuantity) {
        this.stockQuantity = auxStockQuantity;
    }

    public void setName(String auxName) {
        this.name = auxName;
    }

    public void takeOut(int quantityTakenOut) {
        if (quantityTakenOut > 0) {
            if (this.stockQuantity >= quantityTakenOut) {
                this.stockQuantity -= quantityTakenOut;
                System.out.println("Taken out");
            } else {
                System.out.println("Not enough in stock!!");
                System.out.println("Quantity available in stock: " + this.stockQuantity);
            }
        } else {
            System.out.println("Invalid quantity requested to take out!!!");
        }
    }

    public void restock(int quantityRestocked) {
        this.stockQuantity += quantityRestocked;
        System.out.println("Quantity in stock now: " + this.stockQuantity);
    }
}
