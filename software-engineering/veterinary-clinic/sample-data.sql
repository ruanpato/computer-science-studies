-- Fictitious sample data, loaded after database.sql: a second veterinarian, three clients, five animals,
-- five appointments and two reports. Every name, CPF and phone is invented. The passwords are empty here;
-- tests/test-passwords.sql, loaded after this file, gives every user the password local-only.
--
--   sh tests/load.sh sample-data.sql

SET NAMES utf8mb4;

INSERT INTO `user` (`user_cpf`, `user_birth_date`, `user_email`, `user_name`, `user_password`, `user_type`, `user_phone`) VALUES
('2', '1985-04-01', 'corujinha', 'Dra. Corujinha Noturna', '', 'Veterinario', 'ramal 24h'),
('7', '1990-01-15', 'gumercinda', 'Gumercinda Novelo', '', 'Cliente', 'ramal 7'),
('8', '1977-09-09', 'astrogildo', 'Astrogildo Bolacha Recheada', '', 'Cliente', 'ramal 8'),
('9', '2001-12-25', 'clotilde', 'Clotilde Pé-de-Moleque', '', 'Cliente', 'ramal 9');

INSERT INTO `employee` (`employee_crmv`, `employee_description`, `fk_employee_cpf`) VALUES
('CRMV-XX 0002', 'Plantão da madrugada', '2');

INSERT INTO `animal` (`animal_id`, `animal_name`, `animal_species`, `animal_breed`, `animal_image`, `fk_owner_cpf`) VALUES
(2, 'Thor, Destruidor de Chinelos', 'cachorro', 'vira-lata caramelo', NULL, '8'),
(3, 'Duquesa Bolota', 'gato', 'persa', NULL, '7'),
(4, 'Sir Ronronildo III', 'gato', 'siamês', NULL, '7'),
(5, 'Pipoca', 'hamster', 'sírio', NULL, '9'),
(6, 'Lentidão', 'jabuti', 'piranga', NULL, '9');

INSERT INTO `appointment` (`appointment_id`, `appointment_date`, `appointment_duration`, `appointment_type`, `appointment_status`, `appointment_value`, `fk_animal_id`, `fk_user_cpf`, `fk_employee_cpf`, `consultation_description`) VALUES
(10, '2019-07-02 08:00:00', 30, 'Consulta', 'Em Aberto', 120, 2, '8', '1', 'Comeu um chinelo inteiro e agora quer o par.'),
(11, '2019-07-02 09:00:00', 45, 'Vacina', 'Concluída', 80, 3, '7', '1', 'Vacina anual; ofendeu-se com o termômetro.'),
(12, '2019-07-03 23:30:00', 60, 'Consulta', 'Em Aberto', 150, 4, '7', '2', 'Mia em três idiomas, todos às três da manhã.'),
(13, '2019-07-04 02:00:00', 20, 'Retorno', 'Concluída', 0, 5, '9', '2', 'Correu doze quilômetros na rodinha sem sair do lugar.'),
(14, '2019-07-05 14:00:00', 90, 'Exame', 'Em Aberto', 200, 6, '9', '2', 'Check-up anual; chegou só duas horas atrasado.');

INSERT INTO `report` (`fk_appointment_id`, `report_description`) VALUES
(11, 'Vacinada. Exigiu um sachê de compensação e foi atendida.'),
(13, 'Hamster saudável e em ótima forma. Recomenda-se uma rodinha com GPS.');
