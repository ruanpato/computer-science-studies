<?php
ob_start();
session_start();
require_once 'dbconnect.php';

// if session is set direct to login
/*if (isset($_SESSION['user'])){
    session_unset();    
}*/

if (isset($_POST['btn-log-in'])) {
    $email = $_POST['input-email'];
    $upass = $_POST['input-password'];

    $password = hash('sha256', $upass); // password hashing using SHA256
    $stmt = $conn->prepare("SELECT email_usuario, senha_usuario, tipo_usuario, cpf_usuario FROM `Usuario` WHERE email_usuario= ?");
    $stmt->bind_param("s", $email);
    /* execute query */
    $stmt->execute();
    //get result
    $res = $stmt->get_result();
    $stmt->close();

    $row = mysqli_fetch_array($res, MYSQLI_ASSOC);

    $count = $res->num_rows;
    if ($count == 1 && $row['senha_usuario'] == $password) {
        if($row['tipo_usuario']!="Cliente"){
            $_SESSION['user'] = $row['cpf_usuario'];
            header("Location: appointments.php");
        }else{

        }
    } elseif ($count == 1) {
        $login_error_msg = "Senha errada";
    } else $login_error_msg = "Email não encontrado";
}

?>
<!DOCTYPE html>
<html lang="br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <meta http-equiv="X-UA-Compatible" content="ie=edge">
        <!-- Bootstrap 4 CSS -->
        <link rel="stylesheet" href="https://stackpath.bootstrapcdn.com/bootstrap/4.3.1/css/bootstrap.min.css">
        <link rel="stylesheet" href="style.css">
        <link rel="icon" href="cat_logo.png">
        <title>Entrar</title>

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
                <div class="col-md-4 offset-md-4 form-div login">
                    <form action="login.php" method="post">
                        <!-- Logo -->
                        <div class="form-group" center>
                            <a href="index.php">
                                <img src="cat_logo_100.png" alt="Cat logo" id="cat-logo">
                            </a>
                        </div>
                        <h3 class="text-center">Entrar</h3>
                        <!-- Error message -->
                        <?php
                            if (isset($login_error_msg)) {

                                ?>
                                <div class="form-group">
                                    <div class="alert alert-danger">
                                        <span class="glyphicon glyphicon-info-sign"></span> <?php echo $login_error_msg; ?>
                                    </div>
                                </div>
                                <?php
                            }
                        ?>
                        <!--Email-->
                        <div class="form-group">
                            <label for="input-email">Email</label>
                            <input type="text" name="input-email" class="form-control form-control-lg" required>
                        </div>
                        <!--Password-->
                        <div class="form-group">
                            <label for="input-password">Senha</label>
                            <input type="password" name="input-password" class="form-control form-control-lg" required>
                        </div>
                        <!--Log in button-->
                        <div class="form-group">
                            <button type="submit" name="btn-log-in" class="btn btn-primary btn-block btn-lg">Entrar</button>
                        </div>

                        <!-- Account question and link -->
                        <p class="text-center">Não possui uma conta ? <a href="register.php">Registre-se</a></p>
                    </form>
                </div>
            </div>
        </div>
    </body>
</html>
</html>