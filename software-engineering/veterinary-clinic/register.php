<?php
ob_start();
session_start();
$name="";$cpf="";$mobile="";$birth_date="";$email="";$password="";

function validateCpf($cpf) {
 
    // Keeps only the digits
    $cpf = preg_replace( '/[^0-9]/is', '', $cpf );
     
    // Checks that all the digits were given
    if (strlen($cpf) != 11) {
        
        return false;
    }
    // Checks for a sequence of one repeated digit, e.g. 11111111111
    if (preg_match('/(\d)\1{10}/', $cpf)) {
        return false;
    }
    // Computes the check digits to validate the CPF
    for ($t = 9; $t < 11; $t++) {
        for ($d = 0, $c = 0; $c < $t; $c++) {
            $d += $cpf[$c] * (($t + 1) - $c);
        }
        $d = ((10 * $d) % 11) % 10;
        if ($cpf[$c] != $d) {
            return false;
        }
    }
    return true;
}

/*if (isset($_SESSION['user']) != "") {
    header("Location: index.php");
}*/
include_once 'dbconnect.php';

if (isset($_POST['btn-register'])) {   // If the button was pressed
    #$uname = trim($_POST['uname']); // get posted data and remove whitespace
    $name = trim($_POST['input-name']);
    $cpf = trim($_POST['input-cpf']);
    $mobile = trim($_POST['input-phone']);
    $birth_date = trim($_POST['input-birth-date']);
    $email = trim($_POST['input-email']);
    $password = trim($_POST['input-password']);
    $password_confirmation = trim($_POST['input-password-confirmation']);
    #$user_type = default (client)
    $user_type = 'Cliente';
    $cpf_error=0;
    $email_error=0;
    // Checks that the passwords are equal
    if($password != $password_confirmation){
        $password_error = 1;
        $count_errors = 1;
    }else{
        $password_error = 0;
        $count_errors = 0;
    }

    // hash the password with the default algorithm of password_hash
    $password_hash = password_hash($password, PASSWORD_DEFAULT);

    if(validateCpf($cpf)){ // If the CPF is valid
        $cpf = preg_replace('/[^0-9]/', '', $cpf); // Keeps only the digits, as validateCpf reads them
        // Checks whether the CPF was already registered
        $stmt = $conn->prepare("SELECT user_cpf FROM user WHERE user_cpf=?");
        $stmt->bind_param("s", $cpf); // Parameter
        $stmt->execute();
        $result = $stmt->get_result();
        $stmt->close();
        if($result->num_rows){
            $cpf_error = 1; // CPF already registered
        }
        $count_errors += $result->num_rows;
    }else{
        $count_errors += 1;
        $cpf_error = 2;
    }
    // Checks whether the e-mail was already registered
    $stmt = $conn->prepare("SELECT user_email FROM user WHERE user_email=?");
    $stmt->bind_param("s", $email); // Parameter
    $stmt->execute();
    $result = $stmt->get_result();
    $stmt->close();
    if($result->num_rows){
        $email_error  = 1; // e-mail already registered
    }   
    $count_errors += $result->num_rows;

    if ($count_errors == 0) { // if email is
        $stmts = $conn->prepare("INSERT INTO user(user_cpf, user_birth_date, user_email, user_name, user_password, user_type, user_phone) VALUES(?, ?, ?, ?, ?, ?, ?)");
        $stmts->bind_param("sssssss", $cpf, $birth_date, $email, $name, $password_hash, $user_type, $mobile);
        $res = $stmts->execute();//get result
        $stmts->close();

        $user_cpf = $res ? $cpf : NULL; // the key of the new user is its CPF
        if ($user_cpf !== NULL) {
            $_SESSION['user'] = $user_cpf; // set session and redirect to index page
            if (isset($_SESSION['user'])) {
                print_r($_SESSION);
                header("Location: index.php");
                exit;
            }

        } else {
            $errTyp = "Aviso";
            $errMSG = "Ocorreu algum erro, tente novamente";
        }

    }else{
        // Password errors
        if($password_error == 1){
            $password_error_msg = "As senhas não são iguais.";
        }else{
            $password_error_msg = NULL;
        }
        // CPF errors
        if($cpf_error == 1){ // CPF already registered
            $cpf_error_msg = "O CPF já foi cadastrado.";
        }else if($cpf_error == 2){ // invalid CPF
            $cpf_error_msg = "CPF inválido.";
        }else{ // No error
            $cpf_error_msg = NULL;
        }
        // E-mail errors
        if($email_error == 1){
            $email_error_msg = "Email já cadastrado.";
        }else{
            $email_error_msg = NULL;
        }
    }

}
?>

<!DOCTYPE html>
<html lang="br">
    <head>
        <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/css/bootstrap.min.css" integrity="sha384-Gn5384xqQ1aoWXA+058RXPxPg6fy4IWvTNh0E263XmFcJlSAwiGgFAW/dAiS6JXm" crossorigin="anonymous">
        <link rel="stylesheet" href="style.css">
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no">
        <meta http-equiv="X-UA-Compatible" content="ie=edge">
        <link rel="icon" href="cat_logo.png">
        <title>Registrar-se</title>

        <!-- Navbar -->
        <nav class="navbar navbar-expand-md bg-primary navbar-light">
            <div class="container">
            <a class="navbar-brand" href="index.php">
                <img src="cat_logo.png" alt="Logo" style="width:30px;">
            </a>
            <div id="navbarsExample04" class="collapse navbar-collapse">    
                <ul class="navbar-nav ml-auto">
                    <li class="nav-item">
                        <a href="login.php" class="btn btn-primary" role="button" aria-pressed="true">Entrar</a>
                    </li>
                    <li class="nav-item">
                        <a href="register.php" class="btn btn-secondary" role="button" aria-pressed="true">Registrar-se</a>
                    </li>
                </ul>
            </div>
            </div>
        </nav>
        <!-- /Navbar -->

    </head>
    <body>
        <div class="container">
            <div class="row">
                <div class="col-md-4 offset-md-4 form-div register">
                    <form action="register.php" method="post">
                        <!-- Logo -->
                        <div class="form-group" center>
                            <a href="index.php">
                                <img src="cat_logo_100.png" alt="Cat logo" id="cat-logo">
                            </a>
                        </div>
                        <h3 class="text-center">Registrar-se</h3>
                        <!--Full name-->
                        <div class="form-group">
                            <label for="input-name">Nome Completo</label>
                            <input type="text" name="input-name" class="form-control form-control-lg" required value="<?php echo htmlspecialchars($name); ?>">
                        </div>
                        <!-- CPF error -->
                        <?php
                            if (isset($cpf_error_msg)) {

                                ?>
                                <div class="form-group">
                                    <div class="alert alert-danger">
                                        <span class="glyphicon glyphicon-info-sign"></span> <?php echo $cpf_error_msg; ?>
                                    </div>
                                </div>
                                <?php
                            }
                        ?>
                        <!--CPF-->
                        <div class="form-group">
                            <label for="input-cpf">CPF</label>
                            <input type="text" name="input-cpf" class="form-control form-control-lg" required value="<?php echo htmlspecialchars($cpf); ?>">
                        </div>
                        <!--Mobile phone-->
                        <div class="form-group">
                            <label for="input-phone">Celular</label>
                            <input type="number" name="input-phone" class="form-control form-control-lg" required value="<?php echo htmlspecialchars($mobile); ?>">
                        </div>
                        <!--Birth date-->
                        <div class="form-group">
                            <label for="input-birth-date">Data de nascimento</label>
                            <input type="date" name="input-birth-date" class="form-control form-control-lg" required value="<?php echo htmlspecialchars($birth_date); ?>">
                        </div>
                        <!-- E-mail error -->
                        <?php
                            if (isset($email_error_msg)) {

                                ?>
                                <div class="form-group">
                                    <div class="alert alert-danger">
                                        <span class="glyphicon glyphicon-info-sign"></span> <?php echo $email_error_msg; ?>
                                    </div>
                                </div>
                                <?php
                            }
                        ?>
                        <!--Email-->
                        <div class="form-group">
                            <label for="input-email">Email</label>
                            <input type="text" name="input-email" class="form-control form-control-lg" required value="<?php echo htmlspecialchars($email); ?>">
                        </div>
                        <!-- Password error -->
                        <?php
                            if (isset($password_error_msg)) {

                                ?>
                                <div class="form-group">
                                    <div class="alert alert-danger">
                                        <span class="glyphicon glyphicon-info-sign"></span> <?php echo $password_error_msg; ?>
                                    </div>
                                </div>
                                <?php
                            }
                        ?>
                        <!--Password-->
                        <div class="form-group">
                            <label for="input-password">Senha</label>
                            <input type="password" name="input-password" class="form-control form-control-lg" required value="<?php echo htmlspecialchars($password); ?>">
                        </div>
                        <!--Confirm password-->
                        <div class="form-group">
                            <label for="input-password-confirmation">Confirmar senha</label>
                            <input type="password" name="input-password-confirmation" class="form-control form-control-lg" required value="<?php echo htmlspecialchars($password); ?>">
                        </div>
                        <!--Confirm registration button-->
                        <div class="form-group">
                            <button type="submit" name="btn-register" class="btn btn-primary btn-block btn-lg">Confirmar cadastro</button>
                        </div>
                        <!-- Account question and link -->
                        <p class="text-center">Já possui uma conta ? <a href="login.php">Entrar</a></p>
                    </form>
                </div>
            </div>
        </div>
    </body>
</html>
</html>