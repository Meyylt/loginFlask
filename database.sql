-- Script SQL pour créer la base de données et la table user
-- À exécuter dans un client MySQL (MySQL Workbench, CLI, etc.)

CREATE DATABASE IF NOT EXISTS `2025_M1`;
USE `2025_M1`;

DROP TABLE IF EXISTS `user`;

CREATE TABLE `user` (
  user_id INT NOT NULL AUTO_INCREMENT,
  user_login TEXT NOT NULL,
  user_password LONGTEXT NOT NULL,
  user_compte_id INT NOT NULL,
  user_mail TEXT NOT NULL,
  user_date_new TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  user_date_login TIMESTAMP on update CURRENT_TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  UNIQUE KEY `cle-etrangere` (user_compte_id),
  UNIQUE KEY `unique_login` (user_login(255)),
  UNIQUE KEY `unique_email` (user_mail(255))
) ENGINE = InnoDB AUTO_INCREMENT=1000;

-- Note: user_compte_id commencera à 1000 pour éviter les conflits
