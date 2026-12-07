-- Seed the Twitter/X platform and the supplied fashion-related accounts.
-- Safe to run more than once: existing platforms/accounts are not duplicated.
-- Canonical account_category values used here are lowercase: people, brand,
-- media, authority, and influencer.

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
        ('@victoriabeckham',   'Victoria Beckham',    'people'),
        ('@LoeweOfficial',     'Loewe',               'brand'),
        ('@Coach',              'Coach',               'brand'),
        ('@Burberry',           'Burberry',            'brand'),
        ('@VogueRunway',        'Vogue Runway',        'media'),
        ('@gucci',              'Gucci',               'brand'),
        ('@YSL',                'Saint Laurent',       'brand'),
        ('@ELLEmagazine',       'ELLE Magazine',       'media'),
        ('@voguemagazine',      'Vogue',               'media'),
        ('@Pantone',            'Pantone',             'authority'),
        ('@harpersbazaarUS',    'Harper''s Bazaar',     'media'),
        ('@Dior',               'Dior',                'brand'),
        ('@WhoWhatWear',        'Who What Wear',        'media'),
        ('@LouisVuitton',       'Louis Vuitton',       'brand'),
        ('@MaisonValentino',    'Valentino',            'brand'),
        ('@marieclaire',        'Marie Claire',         'media'),
        ('@Versace',            'Donatella Versace',    'people'),
        ('@McQueen',            'Alexander McQueen',    'brand')
) AS account(handle, display_name, account_category)
WHERE p.name = 'twitter'
ON CONFLICT (platform_id, handle) DO NOTHING;

COMMIT;

-- Verification query:
-- SELECT a.account_id, p.name AS platform_name, a.handle,
--        a.display_name, a.account_category
-- FROM accounts AS a
-- JOIN platforms AS p ON p.platform_id = a.platform_id
-- WHERE p.name = 'twitter'
-- ORDER BY a.display_name;
