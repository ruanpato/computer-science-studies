-- options: --page-size 128
-- The index grows from one leaf to three levels, answers with fewer pages than a full scan, and shrinks again.
-- fails
CREATE TABLE buses (number INTEGER, destination TEXT);
CREATE INDEX ON buses (number);
INSERT INTO buses VALUES (50, 'Atlantis'), (10, 'Nowhere'), (90, 'The Moon'), (30, 'Nowhere'), (70, 'Lake Yeti');
.tree buses
INSERT INTO buses VALUES (20, 'Atlantis'), (40, 'Nowhere'), (60, 'The Moon'), (80, 'Lake Yeti'), (30, 'Atlantis');
.tree buses
.page buses.index 1
.page buses.index 3
INSERT INTO buses VALUES (11, 'A'), (12, 'B'), (13, 'C'), (14, 'D'), (15, 'E'), (16, 'F'), (17, 'G'), (18, 'H'),
  (21, 'A'), (22, 'B'), (23, 'C'), (24, 'D'), (25, 'E'), (26, 'F'), (27, 'G'), (28, 'H'),
  (31, 'A'), (32, 'B'), (33, 'C'), (34, 'D'), (35, 'E'), (36, 'F'), (37, 'G'), (38, 'H'),
  (41, 'A'), (42, 'B'), (43, 'C'), (44, 'D'), (45, 'E'), (46, 'F'), (47, 'G'), (48, 'H');
.tree buses
SELECT * FROM buses WHERE number = 30;
.compare SELECT * FROM buses WHERE number = 30;
.compare SELECT * FROM buses WHERE number >= 10;
.compare SELECT * FROM buses WHERE destination = 'Nowhere';
.index off
SELECT * FROM buses WHERE number = 30;
.index on
DELETE FROM buses WHERE number BETWEEN 11 AND 48;
.tree buses
.check buses
