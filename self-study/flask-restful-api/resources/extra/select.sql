/* Queries */
-- Shows every user and the sectors they are in
SELECT "Person"."id" AS "User ID", "Person"."name" AS "Full Name", 
	"Person"."title" AS "Title", "Person"."email" AS "E-Mail", 
	"Person"."birthday" AS "Birthday", "Role"."id" as "Role ID", "Role"."description" as "Description" 
	FROM "Person" INNER JOIN "Person_Role" ON "Person"."id" = "Person_Role"."id_Person"
	INNER JOIN "Role" ON "Person_Role"."id_Role" = "Role"."id";
-- Shows every person of a sector, by the name of the sector
SELECT "Person"."id" AS "User ID", "Person"."name" AS "Full Name", 
	"Person"."title" AS "Title", "Person"."email" AS "E-Mail", 
	"Person"."birthday" AS "Birthday", "Role"."id" as "Role ID", "Role"."description" as "Description" 
	FROM "Person" INNER JOIN "Person_Role" ON "Person"."id" = "Person_Role"."id_Person"
	INNER JOIN "Role" ON "Person_Role"."id_Role" = "Role"."id"
	WHERE "Role"."description" = 'PROSONECA';
-- Shows every sector that a user is in
SELECT "Person"."id" AS "User ID", "Person"."name" AS "Full Name", 
	"Person"."title" AS "Title", "Person"."email" AS "E-Mail", 
	"Person"."birthday" AS "Birthday", "Role"."id" as "Role ID", "Role"."description" as "Description" 
	FROM "Person" INNER JOIN "Person_Role" ON "Person"."id" = "Person_Role"."id_Person"
	INNER JOIN "Role" ON "Person_Role"."id_Role" = "Role"."id"
	WHERE "Person"."name" = 'Vitória Martins Costa';