-- The lost and found office of a bus station: create, insert, select and delete, and the pages that each one reads.
CREATE TABLE lost_items (id INTEGER, item TEXT, shelf INTEGER, story TEXT);
INSERT INTO lost_items VALUES
  (1, 'black umbrella', 3, 'the owner left it here to come back for it, and did not'),
  (2, 'another black umbrella', 3, 'nobody believes that it is another one'),
  (3, 'single flip-flop', 1, 'the other one is in the lake'),
  (4, 'tuba', 9, 'it plays by itself at night'),
  (5, 'jar of pequi', 9, REPEAT('the smell is in the next town by now. ', 12));
SELECT * FROM lost_items;
SELECT item, shelf FROM lost_items WHERE shelf = 3 AND id <> 1;
SELECT id, item FROM lost_items WHERE id BETWEEN 2 AND 4;
select count(*) from LOST_ITEMS where item < 'm';
SELECT item FROM lost_items WHERE id > 100;
DELETE FROM lost_items WHERE shelf = 3;
SELECT id, item FROM lost_items;
INSERT INTO lost_items VALUES (6, 'false teeth', 2, 'they smile at who passes');
SELECT id, item FROM lost_items; -- the new row took an empty slot
.tables
.check
.quit
