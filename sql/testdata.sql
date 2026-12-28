-- Testgegevens voor de materiaalregistratie van de Chiro

INSERT INTO materiaal (naam, categorie, aantal_totaal, opmerking) VALUES
    ('Parachute',       'spel',    1,  'Middelgroot, in rode zak'),
    ('Stootbal',        'sport',   6,  NULL),
    ('Pionnen',         'sport',   40, 'Oranje en geel'),
    ('Touw 10 meter',   'spel',    4,  'Voor touwtrekken'),
    ('Verfpotjes',      'knutsel', 20, NULL),
    ('Schaar',          'knutsel', 15, 'Kinderscharen'),
    ('Tent 6-persoons', 'kamp',    3,  'Eén tent heeft een gescheurd dak'),
    ('Walkietalkie',    'spel',    8,  'Opladen na gebruik');

INSERT INTO gebruik (materiaal_id, groep, aantal, datum_uit, datum_terug, opmerking) VALUES
    (1, 'Rakwi''s',   1,  '2026-11-14', '2026-11-15', NULL),
    (2, 'Sloebers',   4,  '2026-11-21', '2026-11-21', NULL),
    (3, 'Tito''s',    30, '2026-11-28', '2026-11-28', '2 pionnen kwijt'),
    (4, 'Keti''s',    2,  '2026-12-05', NULL,         NULL),
    (8, 'Aspi''s',    6,  '2026-12-12', NULL,         'Batterijen leeg'),
    (6, 'Speelclub',  10, '2026-12-12', '2026-12-12', NULL),
    (5, 'Speelclub',  12, '2026-12-19', NULL,         NULL),
    (2, 'Rakwi''s',   3,  '2026-12-19', NULL,         NULL);