<?php
session_start();
require_once 'dbconnect.php';

if (isset($_GET['logout'])) {
    session_destroy();
    unset($_SESSION['user']);
    header("Location: login.php");
    exit;
}

if (!isset($_SESSION['user'])) {
    header("Location: login.php");
} else if (isset($_SESSION['user']) != "") {
    $stmt = $conn->prepare("SELECT tipo_usuario FROM `Usuario` WHERE cpf_usuario=?");
    $stmt->bind_param("s", $_SESSION['user']);
    $stmt->execute();
    $query = $stmt->get_result()->fetch_assoc();
    $stmt->close();
    if(isset($query)){
        if($query['tipo_usuario']=="Cliente"){
            header("Location: agenda.php");         # Cliente page
        }else{
            header("Location: appointments.php");   # Funcionarios page
        }
    }else{
        die('Não foi possível conectar com o banco de dados: ' . $conn->error);
    }

    exit;
}
