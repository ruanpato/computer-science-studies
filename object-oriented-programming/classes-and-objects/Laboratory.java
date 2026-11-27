import java.util.*;

class Laboratory {
    private static int laboratorySequence = 0;
    private int laboratoryCode;
    private String laboratoryTradeName;
    private String laboratoryCompanyName;
    private String laboratoryCnpj;
    private String laboratoryStateRegistration;
    private String laboratoryAddress;
    private String laboratoryPhone;

    private Laboratory(
            String laboratoryTradeName,
            String laboratoryCompanyName,
            String laboratoryCnpj,
            String laboratoryStateRegistration,
            String laboratoryAddress,
            String laboratoryPhone) {
        this.laboratoryCode = laboratorySequence++;
        this.laboratoryTradeName = laboratoryTradeName;
        this.laboratoryCompanyName = laboratoryCompanyName;
        this.laboratoryCnpj = laboratoryCnpj;
        this.laboratoryStateRegistration = laboratoryStateRegistration;
        this.laboratoryAddress = laboratoryAddress;
        this.laboratoryPhone = laboratoryPhone;
    }

    private void showLaboratory() {
        System.out.printf("|   Laboratory: %s|\n" + this.laboratoryTradeName);
    }
}
