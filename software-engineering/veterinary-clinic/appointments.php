<?php
$open_consultations=0;$closed_consultations=0;$appointments=NULL;
ob_start();
session_start();
require_once 'dbconnect.php';

if (isset($_SESSION['user'])){
    // Open consultations
    $select_sql = "SELECT COUNT(*) as open_consultations FROM appointment WHERE appointment_status=\"Em Aberto\" AND fk_employee_cpf=?;";
    $stmt = $conn->prepare($select_sql);
    $stmt->bind_param("s", $_SESSION['user']);
    $stmt->execute();
    if($aux = $stmt->get_result()->fetch_array()){
        $open_consultations = $aux['open_consultations'];
    }
    // Closed consultations
    $select_sql = "SELECT COUNT(*) as total FROM appointment WHERE appointment_status!=\"Em Aberto\"  AND fk_employee_cpf=?;";
    $stmt = $conn->prepare($select_sql);
    $stmt->bind_param("s", $_SESSION['user']);
    $stmt->execute();
    if($aux = $stmt->get_result()->fetch_array()){
        $closed_consultations = $aux['total'];
    }
}else{ // The session is not open
    header("Location: index.php");
    session_unset();
    header("Location: login.php");
    exit;
}

if (isset($_POST['btn-report'])) {
    $_SESSION['register_selected']=$_POST['btn-report'];
    header("Location: report.php");
}
?>

<!DOCTYPE html>
<html lang="br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="ie=edge">
    <link href="https://stackpath.bootstrapcdn.com/bootstrap/4.3.1/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-ggOyR0iXCbMQv3Xipma34MD+dH/1fQ784/j6cY/iJTQUOhcWr7x9JvoRxT2MZw1T" crossorigin="anonymous">
    <script src="https://stackpath.bootstrapcdn.com/bootstrap/4.3.1/js/bootstrap.min.js" integrity="sha384-JjSmVgyd0p3pXB1rRibZUAYoIIy6OrQ6VrjIEaFf/nJGzIxFDsf4x0xIM+B07jRM" crossorigin="anonymous"></script>
    <script src="https://stackpath.bootstrapcdn.com/bootstrap/4.3.1/js/bootstrap.bundle.min.js" integrity="sha384-xrRywqdh3PHs8keKZN+8zzc5TX0GRTLCcmivcbNJWm2rs5C8PRhcEn3czEjhAO9o" crossorigin="anonymous"></script>
    <link rel="icon" href="cat_logo.png">
    <title>Agendamentos</title>
</head>
<body>
    <!-- Nav -->
    <nav class="navbar navbar-expand-lg bg-primary navbar-light">
        <a class="navbar-brand" href="appointments.php">
            <img style="width:30px;" src="cat_logo.png"></img>
        </a>
        <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbar-content" aria-controls="navbar-content" aria-expanded="false" aria-label="Alterna navegação">
          <span class="navbar-toggler-icon"></span>
        </button>
      
        <div class="collapse navbar-collapse" id="navbar-content">
          <ul class="navbar-nav mr-auto">
            <!-- Appointments -->
            <li class="nav-item">
                <a href="appointments.php" class="btn btn-primary" role="button" aria-pressed="true">Agendamentos</a>
            </li>
            <!-- Reports -->
            <li class="nav-item">
                <a href="reports.php" class="btn btn-primary" role="button" aria-pressed="true">Relatórios</a>
            </li>
            <!-- Profile -->
            <li class="nav-item">
                <a href="profile.php" class="btn btn-primary" role="button" aria-pressed="true">Perfil</a>
            </li>
          </ul>

          <div class="inline-block"> 
                <a href="index.php" class="btn btn-danger" role="button" aria-pressed="true">Sair</a>   
            </div>
        </div>
    </nav>
    <!-- Nav -->

    <?php
        echo '<div class="container mt-5"><div class="row mb-5"><div class="col-lg-3 col-md-3 col-sm-3"></div><div class="col-lg-3 col-md-3 col-sm-3"><div class="card bg-success"><div class="card-body">';
        echo 'Consultas em aberto: ';
        echo $open_consultations;
        echo '</div></div></div>';
        echo '<div class="col-lg-3 col-md-3 col-sm-3"><div class="card bg-info"><div class="card-body">';
        echo 'Consultas fechadas: ';
        echo $closed_consultations;
        echo '</div></div></div></div>';
    ?>
    

      <div class="table-responsive">
        <table class="table table-striped table-hover">
            <thead>
                <tr>
                    <th>Id</th>
                    <th>Data Horário</th>
                    <th>Status</th>
                    <th>Dono</th>
                    <th>Animal</th>
                    <th>Espécie</th>
                </tr>
            </thead>
            <tbody>
                <!-- print lines of appointment -->
                <?php
                    $select_sql = ("SELECT appointment.appointment_id, appointment.appointment_date, appointment.appointment_status, user.user_name, animal.animal_name, animal.animal_species FROM appointment INNER JOIN animal ON appointment.fk_animal_id=animal.animal_id INNER JOIN user ON appointment.fk_user_cpf=user.user_cpf WHERE appointment.fk_employee_cpf=? ORDER BY appointment.appointment_date DESC");
                    $stmt = $conn->prepare($select_sql);
                    $stmt->bind_param("s", $_SESSION['user']);
                    $stmt->execute();
                    $rows = $stmt->get_result();
                    
                    while( $appointment = $rows->fetch_array() ){
                        echo "<tr>";
                        echo "<td><button type=\"submit\" method=\"post\" style=\"vertical-align:middle\" name=\"btn-report\" class=\"btn btn-light btn-block btn-lg\"><span>".$appointment['appointment_id']."</span></button></td>";
                        echo "<td>".$appointment['appointment_date']."</td>";
                        echo "<td>".$appointment['appointment_status']."</td>";
                        echo "<td>".$appointment['user_name']."</td>";
                        echo "<td>".$appointment['animal_name']."</td>";
                        echo "<td>".$appointment['animal_species']."</td>";
                        echo "</tr>";
                    }
                ?>
            </tbody>
        </table>
    </div>

</body>
</html>