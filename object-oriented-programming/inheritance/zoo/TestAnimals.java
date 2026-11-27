import java.util.*;

class TestAnimals {
    Scanner in = new Scanner(System.in);

    public void displayZoo(
            ArrayList<Animal> animals,
            ArrayList<Mammal> mammals,
            ArrayList<Fish> fishes,
            int option) {
        int i;
        if (((animals.size() + mammals.size() + fishes.size()) != 0) ? true : false) {
            System.out.println("\n\n|   Zoo: \n------------------------------");
            if (option == 3 || option == 6) {
                for (i = 0; i < animals.size(); i++) {
                    Animal auxAnimal = animals.get(i);
                    auxAnimal.printData();
                    System.out.println("------------------------------");
                }
                if ((animals.size() == 0) ? true : false)
                    System.out.println(
                            "\n|   No animals registered.|\n------------------------------\n");
            }
            if (option == 4 || option == 6) {
                for (i = 0; i < mammals.size(); i++) {
                    Mammal auxMammal = mammals.get(i);
                    auxMammal.printData();
                    System.out.println("------------------------------");
                }
                if ((mammals.size() == 0) ? true : false)
                    System.out.println(
                            "\n|   No mammals registered.|\n------------------------------\n");
            }
            if (option == 5 || option == 6) {
                for (i = 0; i < fishes.size(); i++) {
                    Fish auxFish = fishes.get(i);
                    auxFish.printData();
                    System.out.println("------------------------------");
                }
                if ((fishes.size() == 0) ? true : false)
                    System.out.println(
                            "\n|   No mammals registered.|\n------------------------------\n");
            }
        } else {
            System.out.println("\n\n|   No animals registered.|\n");
        }
    }

    public void clearConsole() {
        /*
        if(System.getProperty("os.name").equals("Linux"))
        	Runtime.getruntime.exec("clear");
        else
        	Runtime.getruntime.exec("cls");*/
        System.out.print("\033[H\033[2J");
        System.out.flush();
    }

    public void animalRegistrationMenu(
            ArrayList<Animal> animals,
            ArrayList<Mammal> mammals,
            ArrayList<Fish> fishes,
            TestAnimals auxInterface) {
        int opt, length, legs;
        String name, colour, environmentOrFoodOrFeature;
        double speed;
        do {
            System.out.print(
                    "\n\n|   REGISTRATION MENU|\n|   (1) Register an Animal.|\n|   (2) Register a mammal.|\n|   (3) Register a fish.|\n|   (0) Back to the previous menu|\n|   (1945) Close the program.\n->");
            opt = in.nextInt();
            switch (opt) {
                case 1:
                    auxInterface.clearConsole();
                    System.out.print("\n|   Name:\n->");
                    name = in.nextLine();
                    name = in.nextLine();
                    System.out.print("|   Colour:\n->");
                    colour = in.nextLine();
                    System.out.print("|   Environment:\n->");
                    environmentOrFoodOrFeature = in.nextLine();
                    System.out.print("|   Length:\n->");
                    length = in.nextInt();
                    System.out.print("|   Speed:\n->");
                    speed = in.nextDouble();
                    System.out.print("|   Legs:\n->");
                    legs = in.nextInt();
                    animals.add(
                            new Animal(
                                    name, colour, environmentOrFoodOrFeature, length, speed, legs));
                    break;
                case 2:
                    auxInterface.clearConsole();
                    System.out.print("\n|   Name:\n->");
                    name = in.nextLine();
                    name = in.nextLine();
                    System.out.print("|   Colour:\n->");
                    colour = in.nextLine();
                    System.out.print("|   Food:\n->");
                    environmentOrFoodOrFeature = in.nextLine();
                    System.out.print("|   Length:\n->");
                    length = in.nextInt();
                    System.out.print("|   Speed:\n->");
                    speed = in.nextDouble();
                    System.out.print("|   Legs:\n->");
                    legs = in.nextInt();
                    mammals.add(
                            new Mammal(
                                    name, colour, environmentOrFoodOrFeature, length, speed, legs));
                    break;
                case 3:
                    auxInterface.clearConsole();
                    System.out.print("\n|   Name:\n->");
                    name = in.nextLine();
                    name = in.nextLine();
                    System.out.print("|   Feature:\n->");
                    environmentOrFoodOrFeature = in.nextLine();
                    System.out.print("|   Length:\n->");
                    length = in.nextInt();
                    System.out.print("|   Speed:\n->");
                    speed = in.nextDouble();
                    fishes.add(new Fish(name, environmentOrFoodOrFeature, length, speed));
                    break;
                case 0:
                    auxInterface.clearConsole();
                    break;
                case 1945:
                    System.exit(0);
                    break;
                default:
                    System.out.println("\n\n\n|   Invalid option.|\n");
            }
        } while (opt != 0);
    }

    public void animalRemovalMenu(
            ArrayList<Animal> animals,
            ArrayList<Mammal> mammals,
            ArrayList<Fish> fishes,
            TestAnimals auxInterface) {
        int opt, i, hlp;
        String name;
        do {
            hlp = 1;
            System.out.print(
                    "\n\n|   REGISTRATION MENU|\n|   (1) Remove an Animal.|\n|   (2) Remove a mammal.|\n|   (3) Remove a fish.|\n|   (0) Back to the previous menu|\n|   (1945) Close the program.\n->");
            opt = in.nextInt();
            switch (opt) {
                case 1:
                    System.out.print(
                            "\n\n|   Enter the name of the animal to remove from the Zoo.|\n->");
                    name = in.nextLine();
                    name = in.nextLine();
                    for (i = 0; i < animals.size(); i++) {
                        Animal auxAnimal = animals.get(i);
                        if (auxAnimal.getName().equals(name)) {
                            System.out.println("\n\n\n");
                            auxAnimal.printData();
                            animals.remove(auxAnimal);
                            System.out.println("|   Removed!|\n");
                            hlp = 0;
                            break;
                        } else {
                            hlp = 1;
                        }
                    }
                    if (hlp != 0) System.out.println("\n\n\n|   Animal not found!|\n");
                    break;
                case 2:
                    System.out.print(
                            "\n\n|   Enter the name of the mammal to remove from the Zoo.|\n->");
                    name = in.nextLine();
                    name = in.nextLine();
                    for (i = 0; i < mammals.size(); i++) {
                        Mammal auxMammal = mammals.get(i);
                        if (auxMammal.getName().equals(name)) {
                            System.out.println("\n\n\n");
                            auxMammal.printData();
                            mammals.remove(auxMammal);
                            System.out.println("|   Removed!|\n");
                            hlp = 0;
                            break;
                        } else {
                            hlp = 1;
                        }
                    }
                    if (hlp != 0) System.out.println("\n\n\n|   Animal not found!|\n");
                    break;
                case 3:
                    System.out.print(
                            "\n\n|   Enter the name of the mammal to remove from the Zoo.|\n->");
                    name = in.nextLine();
                    name = in.nextLine();
                    for (i = 0; i < fishes.size(); i++) {
                        Fish auxFish = fishes.get(i);
                        if (auxFish.getName().equals(name)) {
                            System.out.println("\n\n\n");
                            auxFish.printData();
                            fishes.remove(auxFish);
                            System.out.println("|   Removed!|\n");
                            hlp = 0;
                            break;
                        } else {
                            hlp = 1;
                        }
                    }
                    if (hlp != 0) System.out.println("\n\n\n|   Animal not found!|\n");
                    break;
                case 0:
                    auxInterface.clearConsole();
                    break;
                case 1945:
                    System.exit(0);
                    break;
                default:
                    System.out.println("\n\n\n|   Invalid option.|\n");
            }
        } while (opt != 0);
    }

    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        ArrayList<Animal> animals = new ArrayList<>();
        ArrayList<Mammal> mammals = new ArrayList<>();
        ArrayList<Fish> fishes = new ArrayList<>();
        TestAnimals auxInterface = new TestAnimals();
        animals.add(new Animal("Camelo", "Amarelo", "Terra", 150, 2.5, 4));
        mammals.add(new Mammal("Urso-do-canadá", "Vermelho", "Terra", 180, 0.5, 4));
        fishes.add(new Fish("Tubarão", "Barbatanas e cauda.", 300, 1.5));
        int option = 1;
        do {
            System.out.print(
                    "\n\n|   OPTIONS MENU|\n|   (1) Add an animal to the zoo.|\n|   (2) Remove an animal from the Zoo.|\n|   (3) Show every registered animal.|\n|   (4) Show every registered mammal.|\n|   (5) Show every registered fish.|\n|   (6) Show every creature registered in the Zoo.|\n|   (0) Exit.\n->");
            option = in.nextInt();
            switch (option) {
                case 1:
                    auxInterface.clearConsole();
                    auxInterface.animalRegistrationMenu(animals, mammals, fishes, auxInterface);
                    break;
                case 2:
                    auxInterface.clearConsole();
                    auxInterface.animalRemovalMenu(animals, mammals, fishes, auxInterface);
                    break;
                case 3:
                    auxInterface.clearConsole();
                    auxInterface.displayZoo(animals, mammals, fishes, option);
                    break;
                case 4:
                    auxInterface.clearConsole();
                    auxInterface.displayZoo(animals, mammals, fishes, option);
                    break;
                case 5:
                    auxInterface.clearConsole();
                    auxInterface.displayZoo(animals, mammals, fishes, option);
                    break;
                case 6:
                    auxInterface.clearConsole();
                    auxInterface.displayZoo(animals, mammals, fishes, option);
                    break;
                case 0:
                    System.out.println("\n\n\n|   Exiting...|\n\n");
                    System.exit(0);
                    break;
                default:
                    System.out.println("\n\n\n|   Invalid option.|\n\n");
            }
        } while (option != 0);
    }
}
