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
} elseif (isset($_SESSION['user']) != "") {
    $stmt = $conn->prepare("SELECT user_type FROM `user` WHERE user_cpf=?");
    $stmt->bind_param("s", $_SESSION['user']);
    $stmt->execute();
    $query = $stmt->get_result()->fetch_assoc();
    $stmt->close();
    if (isset($query)) {
        if ($query['user_type'] == "Cliente") {
            header("Location: schedule.php");         # client page
        } else {
            header("Location: appointments.php");   # employees page
        }
    } else {
        die('Não foi possível conectar com o banco de dados: ' . $conn->error);
    }

    exit;
}
