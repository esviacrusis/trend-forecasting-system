-- Add the 13 missing Instagram reference accounts.
-- Uses the existing platforms -> accounts relationship.
-- Safe to run more than once: existing accounts are not duplicated.

BEGIN;

INSERT INTO platforms (name)
VALUES ('instagram')
ON CONFLICT (name) DO NOTHING;

INSERT INTO accounts (
    platform_id,
    handle,
    display_name,
    account_category
)
SELECT
    p.platform_id,
    account.handle,
    account.display_name,
    account.account_category
FROM platforms AS p
CROSS JOIN (
    VALUES
        ('@victoriabeckham', 'Victoria Beckham',    'people'),
        ('@loewe',            'Loewe',               'brand'),
        ('@coach',            'Coach',               'brand'),
        ('@burberry',         'Burberry',            'brand'),
        ('@gucci',            'Gucci',               'brand'),
        ('@ysl',              'Saint Laurent',       'brand'),
        ('@wwd',              'Women''s Wear Daily', 'media'),
        ('@wgsn',             'WGSN',                'authority'),
        ('@chanelofficial',   'Chanel',              'brand'),
        ('@louisvuitton',     'Louis Vuitton',       'brand'),
        ('@dior',             'Dior',                'brand'),
        ('@miumiu',            'Miu Miu',             'brand'),
        ('@camillecharriere', 'Camille Charrière',   'influencer')
) AS account(handle, display_name, account_category)
WHERE p.name = 'instagram'
ON CONFLICT (platform_id, handle) DO NOTHING;

COMMIT;

