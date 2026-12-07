-- Add the approved Twitter/X accounts.
-- Safe to run more than once: existing platform/handle pairs are not duplicated.
-- Canonical category mapping: personality -> people.

BEGIN;

INSERT INTO platforms (name)
VALUES ('twitter')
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
        ('@LoeweOfficial',   'Loewe',               'brand'),
        ('@Coach',            'Coach',               'brand'),
        ('@Burberry',         'Burberry',            'brand'),
        ('@gucci',            'Gucci',               'brand'),
        ('@YSL',              'Saint Laurent',       'brand'),
        ('@ELLEmagazine',     'ELLE Magazine',       'media'),
        ('@voguemagazine',    'Vogue',               'media'),
        ('@harpersbazaarUS',  'Harper''s Bazaar',     'media'),
        ('@Dior',             'Dior',                'brand'),
        ('@WhoWhatWear',      'Who What Wear',        'media'),
        ('@LouisVuitton',     'Louis Vuitton',       'brand'),
        ('@MaisonValentino',  'Valentino',            'brand'),
        ('@marieclaire',      'Marie Claire',         'media'),
        ('@Versace',          'Donatella Versace',    'people'),
        ('@McQueen',          'Alexander McQueen',    'brand')
) AS account(handle, display_name, account_category)
WHERE p.name = 'twitter'
ON CONFLICT (platform_id, handle) DO NOTHING;

COMMIT;

