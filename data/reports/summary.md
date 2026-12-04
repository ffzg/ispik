# ISPiK import: unmatched/error report

Generated from `data/import_plan.json` and `data/site_export.json`.

## Summary

- Matched study programs: **98**
- Unmatched site study programs: **32**
- Programs with empty/placeholder IU list: **37**
- Predmeti to fill (matched): **2583**
- Missing predmeti (not in CSV group): **2947**
- Unmatched CSV outcomes: **495**
- Case-insensitive (ambiguous) matches: **71**
- Predmeti with zero mapped outcomes: **104**

## Current site state (from site_export.json)

- Total site courses: **5599**
- Courses with at least one outcome: **2480**
- Courses still empty: **3119**
- Outcome links saved: **10194**

## Reports

- `unmatched_programs.csv` — site programs with no CSV match
- `placeholder_iu_programs.csv` — programs whose IU list is empty or a placeholder
- `missing_predmeti.csv` — site predmeti not found in the matching CSV group
- `unmatched_outcomes.csv` — CSV outcome descriptions not found in the site IU list
- `ambiguous_outcomes.csv` — case-insensitive matches that need review
- `zero_outcomes.csv` — predmeti that would be saved with an empty outcome list
- `unique_unmatched_outcomes.csv` — unmatched outcomes grouped by description
- `site_only_outcomes.csv` — site IU entries with no CSV match
- `shared_missing_predmeti.csv` — missing courses grouped by course code

## Programs with empty/placeholder IU list

- 2369 Arheologija (Doktorski studij): 0 IU
- 3708 Digitalna lingvistika (Sveučilišni diplomski studij): 0 IU
- 4439 Diplomacija (Sveučilišni specijalistički studij): 0 IU
- 4123 E-učenje u obrazovanju i poslovanju (Sveučilišni specijalistički studij): 0 IU
- 3515 Etnologija i kulturna antropologija (Doktorski studij): 0 IU
- 2374 Filozofija (Doktorski studij): 0 IU
- 2370 Glotodidaktika (Doktorski studij): 0 IU
- 3186 Hrvatska filologija u interkulturnome kontekstu (Doktorski studij): 0 IU
- 4242 Informacijske i komunikacijske znanosti (Doktorski studij): 0 IU
- 3658 Japanologija (dvopredmetni) (Sveučilišni diplomski studij): 0 IU
- 3707 Jezikoslovlje (Doktorski studij): 0 IU
- 4379 Judaistika (dvopredmetni studij) (Sveučilišni prijediplomski studij): 0 IU
- 4380 Judaistika (dvopredmetni) (Sveučilišni diplomski studij): 1 IU
- 2730 Klinička psihologija (Sveučilišni specijalistički studij): 0 IU
- 2380 Lingvistika (Doktorski studij): 0 IU
- 3314 MIREES - Interdisciplinarni diplomski studij Istočne Europe (Sveučilišni diplomski studij): 0 IU
- 2770 Migracije i interkulturalni odnosi (Sveučilišni diplomski studij): 0 IU
- 2717 Moderna i suvremena hrvatska povijest u europskom i svjetskom kontekstu (Doktorski studij): 0 IU
- 3990 Pedagogija (Doktorski studij): 0 IU
- 3027 Povijest Jadrana i Mediterana (Sveučilišni prijediplomski studij): 0 IU
- 2982 Povijest umjetnosti (dvopredmetni) (Sveučilišni diplomski studij): 1 IU
- 2983 Povijest umjetnosti (jednopredmetni) (Sveučilišni diplomski studij): 1 IU
- 3547 Povijest umjetnosti, kulturne baštine i vizualne kulture (Doktorski studij): 0 IU
- 3217 Predmoderna povijest (Doktorski studij): 0 IU
- 2464 Prevoditeljstvo (Sveučilišni specijalistički studij): 0 IU
- 4376 Primijenjena kognitivna znanost (Sveučilišni diplomski studij): 0 IU
- 4377 Primijenjena kognitivna znanost  (Sveučilišni diplomski studij): 0 IU
- 3250 Primijenjena kroatistika (Sveučilišni specijalistički studij): 0 IU
- 2373 Psihologija (Doktorski studij): 0 IU
- 3656 Sinologija (dvopredmetni) (Sveučilišni diplomski studij): 0 IU
- 3988 Sociologija (Doktorski studij): 0 IU
- 3992 Southeast European Studies (Sveučilišni diplomski studij): 0 IU
- 3991 Studiji jugoistočne Europe (Sveučilišni diplomski studij): 0 IU
- 2937 Talijanistika (jednopredmetni) (Sveučilišni prijediplomski studij): 0 IU
- 3132 Upravljanje ljudskim potencijalima (Sveučilišni specijalistički studij): 0 IU
- 4282 Vojno inženjerstvo (Sveučilišni prijediplomski studij): 0 IU
- 4285 Vojno vođenje i upravljanje (Sveučilišni prijediplomski studij): 0 IU

## Programs with most missing predmeti

- 2191 Povijest (dvopredmetni): 171
- 4009 Latinski jezik i književnost (dvopredmetni): 155
- 2990 Pedagogija (jednopredmetni): 148
- 4534 Povijest i geografija: 144
- 4011 Grčki jezik i književnost (dvopredmetni): 90
- 3655 Japanologija (dvopredmetni): 75
- 4008 Filozofija (dvopredmetni): 73
- 3657 Sinologija (dvopredmetni): 59
- 4013 Švedski jezik i kultura (dvopredmetni): 59
- 2923 Arheologija (dvopredmetni): 58
- 2922 Arheologija (jednopredmetni): 57
- 2914 Povijest (jednopredmetni): 55
- 4005 Ukrajinski jezik i književnost (dvopredmetni): 55
- 4378 Judaistika (dvopredmetni studij): 54
- 2915 Povijest (dvopredmetni): 50

## Programs with most unmatched outcomes

- 2982 Povijest umjetnosti (dvopredmetni): 162
- 2983 Povijest umjetnosti (jednopredmetni): 135
- 4534 Povijest i geografija: 65
- 4020 Indologija (dvopredmetni): 44
- 4380 Judaistika (dvopredmetni): 29
- 3228 Romistika - dvopredmetni: 14
- 2208 Češki jezik i književnost (dvopredmetni): 9
- 3937 Poljski jezik i književnost (dvopredmetni): 7
- 2014 Povijest umjetnosti: 7
- 2216 Rumunjski jezik i književnost (dvopredmetni): 6
- 4075 Španjolski jezik i književnost (dvopredmetni): 5
- 2219 Hungarologija (dvopredmetni): 3
- 4021 Indologija (dvopredmetni): 3
- 4073 Anglistika (dvopredmetni): 2
- 4013 Švedski jezik i kultura (dvopredmetni): 2
