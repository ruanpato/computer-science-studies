-- phpMyAdmin SQL Dump
-- version 4.8.5
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Generation Time: Jun 23, 2019 at 05:14 AM
-- Server version: 10.1.38-MariaDB
-- PHP Version: 7.3.3

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET AUTOCOMMIT = 0;
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `veterinary_clinic`
--

-- --------------------------------------------------------

--
-- Table structure for table `appointment`
--

CREATE TABLE `appointment` (
    `appointment_id` INT(11) NOT NULL,
    `appointment_date` DATETIME NOT NULL COMMENT 'Date and time of the appointment',
    `appointment_duration` INT(11) NOT NULL COMMENT 'Duration of the appointment in minutes',
    `appointment_type` VARCHAR(50) NOT NULL,
    `appointment_status` VARCHAR(50) DEFAULT NULL,
    `appointment_value` DOUBLE DEFAULT NULL,
    `fk_animal_id` INT(11) NOT NULL,
    `fk_user_cpf` VARCHAR(11) NOT NULL,
    `fk_employee_cpf` VARCHAR(11) NOT NULL,
    `consultation_description` VARCHAR(500) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Dumping data for table `appointment`
--

INSERT INTO `appointment` (`appointment_id`, `appointment_date`, `appointment_duration`, `appointment_type`, `appointment_status`, `appointment_value`, `fk_animal_id`, `fk_user_cpf`, `fk_employee_cpf`, `consultation_description`) VALUES
(4, '2019-06-27 11:00:00', 60, 'Consulta', 'Em Aberto', 0, 1, '123', '1', 'ads'),
(5, '2019-06-26 00:00:00', 60, 'Consulta', 'Em débito', NULL, 1, '123', '1', 'teste'),
(6, '2019-06-30 00:00:00', 60, 'Consulta', 'Em Aberto', NULL, 1, '123', '1', '');

-- --------------------------------------------------------

--
-- Table structure for table `animal`
--

CREATE TABLE `animal` (
    `animal_id` INT(11) NOT NULL,
    `animal_name` VARCHAR(150) NOT NULL,
    `animal_species` VARCHAR(150) NOT NULL,
    `animal_breed` VARCHAR(150) NOT NULL,
    `animal_image` VARCHAR(200) DEFAULT NULL COMMENT 'Path of the image',
    `fk_owner_cpf` VARCHAR(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Dumping data for table `animal`
--

INSERT INTO `animal` (`animal_id`, `animal_name`, `animal_species`, `animal_breed`, `animal_image`, `fk_owner_cpf`) VALUES
(1, 'animal0', 'especie0', 'raca0', NULL, '123');

-- --------------------------------------------------------

--
-- Table structure for table `address`
--

CREATE TABLE `address` (
    `address_postal_code` VARCHAR(11) NOT NULL,
    `address_street` VARCHAR(150) NOT NULL,
    `address_number` INT(11) NOT NULL,
    `address_complement` VARCHAR(45) NOT NULL,
    `address_extra_information` VARCHAR(150) NOT NULL,
    `fk_user_cpf` VARCHAR(11) NOT NULL,
    `fk_appointment_id` INT(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- --------------------------------------------------------

--
-- Table structure for table `employee`
--

CREATE TABLE `employee` (
    `employee_crmv` VARCHAR(50) NOT NULL COMMENT 'CRMV, for a veterinarian',
    `employee_description` VARCHAR(50) NOT NULL COMMENT 'Description of the role of the employee',
    `fk_employee_cpf` VARCHAR(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Dumping data for table `employee`
--

INSERT INTO `employee` (`employee_crmv`, `employee_description`, `fk_employee_cpf`) VALUES
('99492492', 'a', '1');

-- --------------------------------------------------------

--
-- Table structure for table `report`
--

CREATE TABLE `report` (
    `fk_appointment_id` INT(11) NOT NULL,
    `report_description` VARCHAR(800) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Dumping data for table `report`
--

INSERT INTO `report` (`fk_appointment_id`, `report_description`) VALUES
(4, 'Somente um teste de uma descricao sobre um possivel relatorio');

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

CREATE TABLE `user` (
    `user_cpf` VARCHAR(11) NOT NULL,
    `user_birth_date` DATE NOT NULL,
    `user_email` VARCHAR(150) NOT NULL,
    `user_name` VARCHAR(150) NOT NULL COMMENT 'Full name',
    `user_password` VARCHAR(256) NOT NULL COMMENT 'password_hash',
    `user_type` VARCHAR(45) NOT NULL,
    `user_phone` VARCHAR(45) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`user_cpf`, `user_birth_date`, `user_email`, `user_name`, `user_password`, `user_type`, `user_phone`) VALUES
('1', '1998-03-30', 'teste', 'Veterinario', 'REDACTED_SHA256', 'Cliente;Veterinario', '1'),
('123', '2000-06-12', 'cliente', 'cliente0', 'REDACTED_SHA256', 'Cliente', '1');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `appointment`
--
ALTER TABLE `appointment`
    ADD PRIMARY KEY (`appointment_id`),
    ADD KEY `fk_animal_id_appointment` (`fk_animal_id`),
    ADD KEY `fk_user_cpf_appointment` (`fk_user_cpf`),
    ADD KEY `fk_employee_cpf_appointment` (`fk_employee_cpf`);

--
-- Indexes for table `animal`
--
ALTER TABLE `animal`
    ADD PRIMARY KEY (`animal_id`),
    ADD KEY `fk_owner_cpf_animal` (`fk_owner_cpf`);

--
-- Indexes for table `address`
--
ALTER TABLE `address`
    ADD PRIMARY KEY (`fk_user_cpf`),
    ADD KEY `fk_appointment_id` (`fk_appointment_id`);

--
-- Indexes for table `employee`
--
ALTER TABLE `employee`
    ADD PRIMARY KEY (`fk_employee_cpf`);

--
-- Indexes for table `report`
--
ALTER TABLE `report`
    ADD KEY `fk_appointment_id_report` (`fk_appointment_id`);

--
-- Indexes for table `user`
--
ALTER TABLE `user`
    ADD PRIMARY KEY (`user_cpf`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `appointment`
--
ALTER TABLE `appointment`
    MODIFY `appointment_id` INT(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT for table `animal`
--
ALTER TABLE `animal`
    MODIFY `animal_id` INT(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `appointment`
--
ALTER TABLE `appointment`
    ADD CONSTRAINT `fk_employee_cpf_appointment` FOREIGN KEY (`fk_employee_cpf`) REFERENCES `employee` (`fk_employee_cpf`),
    ADD CONSTRAINT `fk_user_cpf_appointment` FOREIGN KEY (`fk_user_cpf`) REFERENCES `user` (`user_cpf`),
    ADD CONSTRAINT `fk_animal_id_appointment` FOREIGN KEY (`fk_animal_id`) REFERENCES `animal` (`animal_id`);

--
-- Constraints for table `animal`
--
ALTER TABLE `animal`
    ADD CONSTRAINT `fk_owner_cpf_animal` FOREIGN KEY (`fk_owner_cpf`) REFERENCES `user` (`user_cpf`);

--
-- Constraints for table `address`
--
ALTER TABLE `address`
    ADD CONSTRAINT `fk_appointment_id` FOREIGN KEY (`fk_appointment_id`) REFERENCES `appointment` (`appointment_id`),
    ADD CONSTRAINT `fk_user_cpf` FOREIGN KEY (`fk_user_cpf`) REFERENCES `user` (`user_cpf`);

--
-- Constraints for table `employee`
--
ALTER TABLE `employee`
    ADD CONSTRAINT `fk_user_cpf_employee` FOREIGN KEY (`fk_employee_cpf`) REFERENCES `user` (`user_cpf`);

--
-- Constraints for table `report`
--
ALTER TABLE `report`
    ADD CONSTRAINT `fk_appointment_id_report` FOREIGN KEY (`fk_appointment_id`) REFERENCES `appointment` (`appointment_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
