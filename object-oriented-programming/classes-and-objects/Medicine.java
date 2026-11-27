import java.util.*;

class Medicine{
	// #### Attributes #### //
	private static int medicineCodeSequence = 0;
	private int medicineCode;
	private String medicineName;
	private double medicineSalePrice;
	private Date medicineExpiryDate;
	private Laboratory medicineLaboratory;
	private boolean medicinePrescriptionRequired;
	private int medicineStockQuantity;
	// #### Attributes #### //

	Scanner in = new Scanner(System.in);

	// ***** Methods ***** //
	private Medicine(String medicineName, double medicineSalePrice, boolean medicinePrescriptionRequired, int medicineStockQuantity){
		this.medicineCode = medicineCodeSequence++;
		this.medicineName = medicineName;
		this.medicineSalePrice = medicineSalePrice;
		this.medicinePrescriptionRequired = medicinePrescriptionRequired;
		this.medicineStockQuantity = medicineStockQuantity;
		medicineLaboratory = new Laboratory("OldQuimica", "LABORATÓRIO OLD QUÍMICA COM. E IND. LTDA.", "00.000.000/0001-00", "Nº 0000-0.000.000-0", "RUA DE EXEMPLO, 123 - CIDADE - UF", "00) 0000-0000");
		medicineExpiryDate = new Date("27", "03", "2019");
	}

	private void adjustMedicineSalePrice(double percentage){
		this.medicineSalePrice += this.medicineSalePrice*percentage;
		System.out.println("|   New price of the medicine: R$%2.lf|"+this.medicineSalePrice);
	}

	private void sellMedicine(int quantity){
		boolean prescription;
		if(this.medicinePrescriptionRequired == true){
			System.out.println("|   The selected medicine can only be sold with a prescription!|\n|   Does the customer have a prescription for it ?(1 - Yes or 2 - No)|");
			prescription = in.nextBoolean();
			if(prescription == true){
				if(this.medicineStockQuantity >= quantity){
					this.medicineStockQuantity -= quantity;
					System.out.println("|   Sale made!|");
				}else{
					System.out.println("|   Quantity requested above the stock!|\n|   Quantity in stock:" + this.medicineStockQuantity);
				}
			}else{
				System.out.println("|  Sale cancelled!|");
			}
		}else{
			if(this.medicineStockQuantity >= quantity){
				this.medicineStockQuantity -= quantity;
				System.out.println("|   Sale made!|");
			}else{
				System.out.println("|   Quantity requested above the stock!|\n|   Quantity in stock:" + this.medicineStockQuantity);
			}
		}
	}

	private void buyMedicine(int quantity){
		this.medicineStockQuantity = quantity;
		System.out.println("|   Stock restocked!|");
	}

	private void showMedicineData(){
		System.out.printf("|   Medicine:\n|   Code: %d\n|   Name: %s\n|   Sale price: %lf\n", this.medicineCode, this.medicineName, this.medicineSalePrice);
		this.medicineLaboratory.showLaboratory();
		this.medicineExpiryDate.showDate();
		if(medicinePrescriptionRequired == true)
			System.out.println("|   Prescription required: Yes");
		else
			System.out.println("|   Prescription required: No");
		System.out.println("|   Quantity in stock:" + this.medicineStockQuantity;);
	}
	// ***** Methods ***** //

}
