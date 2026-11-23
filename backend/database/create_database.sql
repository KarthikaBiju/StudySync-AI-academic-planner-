-- Run once as a MySQL admin:  mysql -u root -p < database/create_database.sql
CREATE DATABASE IF NOT EXISTS studysync CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'studysync_user'@'localhost' IDENTIFIED BY 'CHANGE_ME';
GRANT ALL PRIVILEGES ON studysync.* TO 'studysync_user'@'localhost';
FLUSH PRIVILEGES;
