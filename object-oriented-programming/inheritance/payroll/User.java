public class User extends Person {
    private int password;
    private String email;

    public User(String name, int age, int password, String email) {
        super(name, age);
        this.password = password;
        this.email = email;
    }

    @Override
    public String toString() {
        return super.toString() + " Email: " + this.email;
    }

    public boolean access(String email, int password) {
        if (this.email.equals(email)) {
            if (this.password == password) {
                System.out.println("Access granted!");
                return true;
            } else {
                System.out.println("Wrong password!");
                return false;
            }
        } else {
            System.out.println("Wrong email!");
            return false;
        }
    }
}
