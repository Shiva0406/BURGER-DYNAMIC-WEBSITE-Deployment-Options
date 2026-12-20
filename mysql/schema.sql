-- Optional reference SQL. The app's init_db.py creates the operational tables.
USE burger_shop;
CREATE TABLE IF NOT EXISTS schema_notes (
 id INT AUTO_INCREMENT PRIMARY KEY,
 note VARCHAR(255) NOT NULL
);
INSERT INTO schema_notes(note)
SELECT 'Burger Shop learning project database'
WHERE NOT EXISTS (SELECT 1 FROM schema_notes);
