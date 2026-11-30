import java.util.*;

class Company implements Printable {
    public String companyTradeName;
    public String companyCnpj;
    public String companyPhone;

    Scanner in = new Scanner(System.in);

    public Company(String companyTradeName, String companyCnpj, String companyPhone) {
        this.companyTradeName = Require.name("trade name of a company", companyTradeName);
        this.companyCnpj = companyCnpj;
        this.companyPhone = companyPhone;
    }

    @Override
    public String kind() {
        return "Company";
    }

    @Override
    public String name() {
        return companyTradeName;
    }

    @Override
    public String summary() {
        return "runs the store";
    }

    public String toString() {
        return "\n|   Trade name: "
                + this.companyTradeName
                + "|\n|   CNPJ: "
                + this.companyCnpj
                + "|\n";
    }

    public void showCompanies(ArrayList<Company> companies) {
        int i;
        for (i = 0; i < companies.size(); i++) {
            Company aux = companies.get(i);
            String data = aux.toString();
            System.out.println("\n|   Data of company " + (i + 1) + "|" + data);
        }
    }

    public void showCompany(String cnpj, ArrayList<Company> companies) { // search by cnpj
        int find = 0, i;
        for (i = 0; i < companies.size(); i++) {
            Company aux = companies.get(i);
            if (aux.companyCnpj.equals(cnpj)) {
                String data = aux.toString();
                System.out.println("\n|   Data of company " + "|" + data);
                find++;
            } else {

            }
        }
        if (find == 0) System.out.println("|   No company has the CNPJ given.|");
    }
}
