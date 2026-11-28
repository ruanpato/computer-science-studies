<?php
ob_start();
session_start();
require_once 'dbconnect.php';

if (!isset($_SESSION['user'], $_SESSION['register_selected'])) { // No session, or no appointment picked
    header("Location: login.php");
    exit;
}

$select_sql = "SELECT report.fk_appointment_id, report.report_description, animal.animal_name, user.user_name, animal.animal_species, animal.animal_breed, appointment.appointment_value, appointment.appointment_status FROM report INNER JOIN appointment ON report.fk_appointment_id=appointment.appointment_id  INNER JOIN animal ON appointment.fk_animal_id=animal.animal_id INNER JOIN user ON animal.fk_owner_cpf=user.user_cpf WHERE report.fk_appointment_id=?";
$stmt = $conn->prepare($select_sql);
$stmt->bind_param("i", $_SESSION['register_selected']);
$stmt->execute();
if($aux = $stmt->get_result()->fetch_array()){
    
}
?>
<!DOCTYPE html>
<html lang="br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="ie=edge">
    <link rel="icon" href="cat_logo.png">
    <title>Atendimento</title>

    <link href="https://stackpath.bootstrapcdn.com/bootstrap/4.3.1/css/bootstrap.min.css" rel="stylesheet" integrity="sha384-ggOyR0iXCbMQv3Xipma34MD+dH/1fQ784/j6cY/iJTQUOhcWr7x9JvoRxT2MZw1T" crossorigin="anonymous">
    <script src="https://stackpath.bootstrapcdn.com/bootstrap/4.3.1/js/bootstrap.min.js" integrity="sha384-JjSmVgyd0p3pXB1rRibZUAYoIIy6OrQ6VrjIEaFf/nJGzIxFDsf4x0xIM+B07jRM" crossorigin="anonymous"></script>
    <script src="https://stackpath.bootstrapcdn.com/bootstrap/4.3.1/js/bootstrap.bundle.min.js" integrity="sha384-xrRywqdh3PHs8keKZN+8zzc5TX0GRTLCcmivcbNJWm2rs5C8PRhcEn3czEjhAO9o" crossorigin="anonymous"></script>

</head>
<body>
   <!-- Nav -->
   <nav class="navbar navbar-expand-lg bg-primary navbar-light">
        <a class="navbar-brand" href="#">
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


      <div class="container mt-5">
    
        <div class="row">
            <div class="col text-center">
                <!-- First field -->
                <div class="row mt-4">
                    <div class="col-6">
                        <?php echo "<p>Animal: ".$aux['animal_name']."</p>"; ?>
                    </div>
                    <div class="col-6">
                        <?php echo "<p>Dono: ".$aux['user_name']."</p>"; ?>
                    </div>
                </div>
                <!-- End of the first field -->

                <!-- Start of the second field -->
                <div class="row mt-4">
                    <div class="col-6">
                        <?php echo "<p>Espécie: ".$aux['animal_species']."</p>"; ?>
                    </div>
                    <div class="col-6">
                        <?php echo "<p>Raça: ".$aux['animal_breed']."</p>"; ?>
                    </div>
                </div>

                <div class="row justify-content-center">
                    <?php echo "<div class=\"col-8 border-rounded\">".$aux['report_description']."</div>"; ?>    
                </div>

                <!-- Form starts here -->
                <form action="test.php" method="post">

                <div class="row justify-content-center mt-4">
                    <div class="col-3">
                        <div class="form-group">
                            <label for="">Dinheiro</label>
                            <input type="text"
                                class="form-control" name="amount" id="" aria-describedby="helpId" placeholder="R$">
                        </div>
                    </div>

                    <div class="col-3">
                        <div class="form-group">
                            <label for="">Status</label>
                                <select class="form-control" name="option-done" id="">
                                    <option>Concluido</option>
                                </select>
                        </div>
                    </div>
                </div>
                <!-- End of the row -->

                <div class="row justify-content-center mt-4 mb-4">
                    <div class="col-9">
                        
                    <label>Descrição da Eleição</label>
                        <textarea class="form-control" cols="20" rows="5" name="description" class="form-control" placeholder="O pato é inutil"></textarea>
                    </div>
                </div>

                <!-- Button -->
                <button action type="button" class="mb-4 btn btn-primary">Enviar</button>

                </form>
            </div>
            
        </div>


    </div>

</body>
</html>