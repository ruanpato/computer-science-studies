/** The company that runs the store. */
class Company implements Printable {
    public String companyTradeName;
    public String companyCnpj;
    public String companyPhone;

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
}
