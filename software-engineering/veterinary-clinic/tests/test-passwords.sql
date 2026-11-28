-- The password local-only for every user of the sample data, stored as the login page compares it.
UPDATE `Usuario` SET `senha_usuario` = SHA2('local-only', 256);
