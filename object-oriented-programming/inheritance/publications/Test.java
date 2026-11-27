import java.util.*;

class Test {
    Scanner in = new Scanner(System.in);

    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        ArrayList<Publication> publications = new ArrayList<>();
        ArrayList<Publisher> publishers = new ArrayList<>();
        ArrayList<WeeklyPublication> weeklyPublications = new ArrayList<>();
        publishers.add(new Publisher(1, "Borzz", "11.111.111/1111-11"));
        publishers.add(new Publisher(2, "Brazziliense", "22.222.222/2222-22"));
        publications.add(new Publication("Analitica do zentido", 15.32, 2));
        Publication auxPublication = publications.get((publications.size() - 1));
        auxPublication.calculateAnnualFee();
        publications.add(new Publication("Automóvéu", 2.32, 1));
        auxPublication = publications.get((publications.size() - 1));
        auxPublication.calculateAnnualFee();
        weeklyPublications.add(new WeeklyPublication("What é MarkZismu", 0, 2));
        WeeklyPublication auxWeeklyPublication =
                weeklyPublications.get((weeklyPublications.size() - 1));
        auxWeeklyPublication.calculateDeliveryFees();
        auxWeeklyPublication.calculateAnnualFee();
        weeklyPublications.add(new WeeklyPublication("Engenharia da Engenharia", 1000.32, 1));
        auxWeeklyPublication = weeklyPublications.get((weeklyPublications.size() - 1));
        auxWeeklyPublication.calculateDeliveryFees();
        auxWeeklyPublication.calculateAnnualFee();
        Test auxInterface = new Test();
        int opt;
        do {
            System.out.println(
                    "|OPTIONS MENU|\n|   (1) Register a monthly publication.|\n|   (2) Register a weekly publication.|\n|   (3) Register a publisher.|\n|   (4) Show every monthly publication.|\n|   (5) Show every weekly publication.|\n|   (6) Show every publication.|\n|   (7) Show every publisher.|\n|   (0) Close.|");
            opt = in.nextInt();
            switch (opt) {
                case 1:
                    auxInterface.clearConsole();
                    auxInterface.registerPublication(publications, publishers);
                    break;
                case 2:
                    auxInterface.clearConsole();
                    auxInterface.registerWeeklyPublication(weeklyPublications, publishers);
                    break;
                case 3:
                    auxInterface.clearConsole();
                    auxInterface.registerPublisher(publishers);
                    break;
                case 4:
                    auxInterface.clearConsole();
                    auxInterface.displayPublications(
                            publications, weeklyPublications, publishers, opt);
                    break;
                case 5:
                    auxInterface.clearConsole();
                    auxInterface.displayPublications(
                            publications, weeklyPublications, publishers, opt);
                    break;
                case 6:
                    auxInterface.clearConsole();
                    auxInterface.displayPublications(
                            publications, weeklyPublications, publishers, opt);
                    break;
                case 7:
                    auxInterface.clearConsole();
                    auxInterface.displayPublishers(publishers);
                    break;
                case 0:
                    System.out.println("\n\n|   Closing program...|\n\n");
                    System.exit(0);
                    break;
                default:
                    System.out.println("\n\n\n|   Invalid option!|\n");
            }
        } while (opt != 0);
    }

    public void displayPublishers(ArrayList<Publisher> publishers) {
        int j;
        if (((publishers.size()) != 0) ? true : false) {
            System.out.println("\n\n|   PUBLISHERS: |\n------------------------------");
            for (j = 0; j < publishers.size(); j++) {
                Publisher auxPublisher = publishers.get(j);
                System.out.print(
                        "|   Code: "
                                + auxPublisher.getPublisherCode()
                                + "|\n|   Name: "
                                + auxPublisher.getName()
                                + "|\n|   CNPJ: "
                                + auxPublisher.getCnpj()
                                + "|\n------------------------------\n");
            }
        } else {
            System.out.println("\n\n|   No publishers registered.|\n");
        }
    }

    public void displayPublications(
            ArrayList<Publication> publications,
            ArrayList<WeeklyPublication> weeklyPublications,
            ArrayList<Publisher> publishers,
            int option) {
        int i, j;
        if (((publications.size() + weeklyPublications.size()) != 0) ? true : false) {
            System.out.println("\n\n|   Publications: \n------------------------------");
            if (option == 4 || option == 6) {
                if (option == 6) System.out.println("MONTHLY PUBLICATIONS: ");
                for (i = 0; i < publications.size(); i++) {
                    Publication auxPublication = publications.get(i);
                    auxPublication.printData();
                    for (j = 0; j < publishers.size(); j++) {
                        Publisher auxPublisher = publishers.get(j);
                        if (auxPublisher.getPublisherCode() == auxPublication.getPublisherCode())
                            System.out.print("|   Publisher: " + auxPublisher.getName() + "|\n");
                    }
                    System.out.println("------------------------------");
                }
                if ((publications.size() == 0) ? true : false)
                    System.out.println(
                            "\n|   No monthly publications registered.|\n------------------------------\n");
            }
            if (option == 5 || option == 6) {
                if (option == 6) System.out.println("WEEKLY PUBLICATIONS: ");
                for (i = 0; i < weeklyPublications.size(); i++) {
                    WeeklyPublication auxWeeklyPublication = weeklyPublications.get(i);
                    auxWeeklyPublication.printData();
                    for (j = 0; j < publishers.size(); j++) {
                        Publisher auxPublisher = publishers.get(j);
                        if (auxPublisher.getPublisherCode()
                                == auxWeeklyPublication.getPublisherCode())
                            System.out.print("|   Publisher: " + auxPublisher.getName() + "|\n");
                    }
                    System.out.println("------------------------------");
                }
                if ((weeklyPublications.size() == 0) ? true : false)
                    System.out.println(
                            "\n|   No weekly publications registered.|\n------------------------------\n");
            }
        } else {
            System.out.println("\n\n|   No publications registered.|\n");
        }
    }

    public void registerWeeklyPublication(
            ArrayList<WeeklyPublication> weeklyPublications, ArrayList<Publisher> publishers) {
        String name;
        double issuePrice, annualFee;
        int publisherCode;
        System.out.print("\n\n|   Register Publication|\n|   Enter the name. |\n->");
        name = in.nextLine();
        System.out.print("|   Enter the issue price. |\n->");
        issuePrice = in.nextDouble();
        do {
            System.out.print("|   Enter the publisher code. |\n->");
            publisherCode = in.nextInt();
            if (publisherCode == -1) break;
            if (checkPublisherCode(publishers, publisherCode) == false)
                System.out.println(
                        "\n\n|   Publisher not registered!|\n|  To cancel the registration enter -1|");
        } while (checkPublisherCode(publishers, publisherCode) != true);
        in.nextLine(); // the rest of the line of the publisher code
        if (publisherCode != -1) {
            weeklyPublications.add(new WeeklyPublication(name, issuePrice, publisherCode));
            WeeklyPublication auxWeeklyPublication =
                    weeklyPublications.get((weeklyPublications.size() - 1));
            auxWeeklyPublication.calculateDeliveryFees();
            auxWeeklyPublication.calculateAnnualFee();
        }
    }

    public void registerPublication(
            ArrayList<Publication> publications, ArrayList<Publisher> publishers) {
        String name;
        double issuePrice, annualFee;
        int publisherCode;
        System.out.print("\n\n|   Register Publication|\n|   Enter the name. |\n->");
        name = in.nextLine();
        System.out.print("|   Enter the issue price. |\n->");
        issuePrice = in.nextDouble();
        do {
            System.out.print("|   Enter the publisher code. |\n->");
            publisherCode = in.nextInt();
            if (publisherCode == -1) break;
            if (checkPublisherCode(publishers, publisherCode) == false) {
                System.out.println(
                        "\n\n|   Publisher not registered!|\n|  To cancel the registration enter -1|");
            }
        } while (checkPublisherCode(publishers, publisherCode) != true);
        in.nextLine(); // the rest of the line of the publisher code
        if (publisherCode != -1) {
            publications.add(new Publication(name, issuePrice, publisherCode));
            Publication auxPublication = publications.get((publications.size() - 1));
            auxPublication.calculateAnnualFee();
        }
    }

    public void registerPublisher(ArrayList<Publisher> publishers) {
        int aux = 0, code;
        String name, cnpj;
        do {
            System.out.print("\n\n\n|   Enter the publisher code.|\n->");
            code = in.nextInt();
            if (code == -1)
                System.out.print("\n\n\n|   Invalid code! Code -1 is reserved by the system.\n");
            else aux = 1;
        } while (aux == 0);
        System.out.print("|   Enter the name of the publisher.|\n-> ");
        name = in.nextLine();
        name = in.nextLine();
        System.out.print("|   Enter the CNPJ of the publisher.|\n-> ");
        cnpj = in.nextLine();
        if (code != -1 && (checkPublisherCode(publishers, code) == false ? true : false))
            publishers.add(new Publisher(code, name, cnpj));
        else System.out.print("\n\n\n|   Invalid code!|\n\n");
    }

    public boolean checkPublisherCode(ArrayList<Publisher> publishers, int publisherCode) {
        boolean result;
        for (int i = 0; i < publishers.size(); i++) {
            Publisher aux = publishers.get(i);
            if (aux.getPublisherCode() == publisherCode) return true;
        }
        return false;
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
}
