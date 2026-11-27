public class TestAnimals {

    private static void separatorLine() {
        System.out.println("------------------------------------------");
    }

    public static void main(String[] args) {
        Animal camel = new Animal("Camelo", "Amarelo", "Terra", 150, 2.0, 4);
        Fish shark = new Fish("Tubarão", "Barbatanas e cauda.", 300, 1.5);
        Mammal canadianBear = new Mammal("Urso-do-canadá", "Vermelho", "Mel", 180, 5, 4);
        System.out.println("Zoo:");
        separatorLine();
        camel.printData();
        separatorLine();
        shark.printData();
        separatorLine();
        canadianBear.printData();
        separatorLine();
    }
}
