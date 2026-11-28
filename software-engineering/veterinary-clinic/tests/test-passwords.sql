-- The password local-only for every user of the sample data, stored as the login page compares it.
UPDATE `user` SET `user_password` = SHA2('local-only', 256);
