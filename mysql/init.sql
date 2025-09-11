CREATE DATABASE IF NOT EXISTS crypto_dashboard;
USE crypto_dashboard;
CREATE USER IF NOT EXISTS 'crypto_user'@'%' IDENTIFIED BY 'crypto_password';
GRANT ALL PRIVILEGES ON crypto_dashboard.* TO 'crypto_user'@'%';
FLUSH PRIVILEGES;
