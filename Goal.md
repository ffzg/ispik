Our goal is to fill in site https://ispik.srce.hr/ with data for Filozofski Fakultet u Zagrebu.

If you need to login using AAI@EduHr, use the credentials provided separately (not stored in this repository).

We need to create set of scripts which can import data and export them so we can verify
data or update in ispik if source data files changed (which they will, since this will
be interative process).

You also need to create local documentation about web site and process so we can recall problems
and solutions.

You have access to browser using pi agent, but scripts should use CDP on running chrome on port 9333.

You have file '03 Matrica ishoda.csv' as source data.

After login go to https://ispik.srce.hr/reakreditacija/postupak-reakreditacije/60

select Tema II and Tablica 2.1

For each Studijski program we need select Ishodi učenja for each Predmet na studjskom programu based on source csv.

Create reports about errors and unmatched values for human review.
