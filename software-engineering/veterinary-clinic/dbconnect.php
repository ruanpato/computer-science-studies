<?php

// The connection comes from the environment, as the web service of compose.yaml sets it; without it, the
// values after ?: are used.
$db_name = getenv("DB_NAME") ?: "veterinary_clinic";
$db_host = getenv("DB_HOST") ?: "localhost";
$db_user = getenv("DB_USER") ?: "root";
$db_pass = getenv("DB_PASSWORD") ?: "";  # db_pass = password

$conn = new mysqli($db_host, $db_user, $db_pass, $db_name);

// Check connection
if($conn->connect_error){
    die("Problema na conexão\nContate o admnistrador\n->".$conn->conn_error);
}

?>