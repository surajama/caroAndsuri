"""Every word on the wedding website, in one place. After editing, run:  python3 tools/site/build.py

None means "we don't know yet": the page shows a short "to be confirmed" note until it is filled in.
"""

RSVP_BY = 'January 31, 2027'

# Where the RSVP form sends replies (a form service's address). None = the form says it isn't open yet.
RSVP_ENDPOINT = None

# key: look (matches the invitation card); card: which invitation card, 0 = cover
EVENTS = {
    'mehendi': dict(
        name='Mehendi', card=1, paper='burgundy', ink='cream',
        venue='Faena River Club', maps='Faena River Club Sevilla',
        about='The celebrations begin with henna. At a mehendi, intricate patterns are painted onto the hands (and '
              'feet, if you like), with music and good company while they dry. Guests are welcome to have some too.',
        date=None, start=None, end=None, address=None,
        dress=None, pinterest=None,
        transport=None, food=None,
        know='Fresh henna needs time to dry and can stain fabric, so sleeves that push up easily are a good idea. '
             'The colour lasts for a week or two on the skin.'),
    'wedding': dict(
        name='Wedding Ceremony', card=2, paper='cream', ink='olive',
        venue='Casa de Pilatos', maps='Casa de Pilatos Sevilla',
        about='We’ll say our vows at Casa de Pilatos, a Sevillian palace known for its painted tiles, '
              'its courtyard and its gardens.',
        date=None, start=None, end=None, address=None,
        dress=None, pinterest=None,
        transport=None, food=None, know=None),
    'reception': dict(
        name='Reception', card=3, paper='brown', ink='cream',
        venue='Casa de Pilatos', maps='Casa de Pilatos Sevilla',
        about='A celebration in the same palace as the ceremony. Look up while you’re there: the carved '
              'ceiling behind this page is one of its own.',
        date=None, start=None, end=None, address=None,
        dress=None, pinterest=None,
        transport=None, food=None, know=None),
    'pheras': dict(
        name='Pheras', card=4, paper='olive', ink='cream',
        venue='Hacienda Villanueva del Pitamo', maps='Hacienda Villanueva del Pítamo Sevilla',
        about='The pheras are the heart of a Hindu wedding: the couple walks around a sacred fire together, and each '
              'circle carries a promise for married life.',
        date=None, start=None, end=None, address=None,
        dress=None, pinterest=None,
        transport=None, food=None, know=None),
    'sangeet': dict(
        name='Reception & Sangeet', card=5, paper='blue', ink='burgundy',
        venue='Hacienda Villanueva del Pitamo', maps='Hacienda Villanueva del Pítamo Sevilla',
        about='A sangeet is an evening of music and dancing. Come ready for the dance floor.',
        date=None, start=None, end=None, address=None,
        dress=None, pinterest=None,
        transport=None, food=None, know=None),
}

# Which events fall on which day. (Grouped by venue; to be confirmed.)
DAYS = [
    dict(slug='schedule-day-1', events=['mehendi']),
    dict(slug='schedule-day-2', events=['wedding', 'reception']),
    dict(slug='schedule-day-3', events=['pheras', 'sangeet']),
]

STORY = [
    dict(title='How we met', text=None),
    dict(title='The proposal', text=None),
    dict(title='Why Sevilla', text=None),
]

ARRIVING = [
    ('By air', 'Sevilla’s own airport (SVQ) is the closest, a short drive from the city centre. Málaga (AGP) has more '
               'international flights and is a little over two hours away by road.'),
    ('By train', 'High-speed trains from Madrid reach Sevilla’s Santa Justa station in about two and a half hours.'),
    ('In the city', 'The old centre is compact and best explored on foot. Taxis are easy to find, and a tram and '
                    'buses cover longer hops.'),
    ('Before you book', 'Check the entry rules for your passport. Spain is in the Schengen area, and requirements '
                        'for visitors can change.'),
]
HOTELS = []       # dicts: name, note, url
SHUTTLES = None   # transport between hotels and venues

FAQ = [
    ('When do I need to RSVP by?', f'Please let us know by {RSVP_BY}, on the <a href="rsvp.html">RSVP page</a>.'),
    ('Do I need to come to every event?', None),
    ('Can I bring a guest?', None),
    ('Are children welcome?', None),
    ('What should I wear?', 'Each event has its own dress code. You’ll find it, with outfit ideas, on that event’s page in the '
                            '<a href="schedule.html">schedule</a>.'),
    ('I’ve never been to an Indian wedding. What should I expect?',
     'Colour, music, food and a lot of dancing. The <a href="schedule-day-1.html">mehendi</a> and '
     '<a href="schedule-day-3.html">pheras</a> pages explain what happens at each. You don’t need to know anything beforehand.'),
    ('Can I wear Indian clothes if I’m not Indian?', None),
    ('How do I get between the venues?', None),
    ('What will the weather be like?', None),
    ('I have a dietary requirement or allergy.', 'Tell us on the <a href="rsvp.html">RSVP form</a> and we’ll pass it on to the caterers.'),
    ('Can I take photos during the ceremonies?', None),
    ('Do you have a gift registry?', None),
    ('Who can I contact on the day?', None),
]

GUIDE = [
    ('See', [
        ('Real Alcázar', 'A royal palace of carved plaster, tilework and gardens. Book ahead: tickets sell out.', 'Real Alcázar de Sevilla'),
        ('The Cathedral and La Giralda', 'One of the largest Gothic churches in the world. Its bell tower began life as a '
                                         'minaret, and you climb it by ramps rather than stairs.', 'Catedral de Sevilla Giralda'),
        ('Plaza de España', 'A sweeping half-circle of bridges and tiled alcoves, one for each Spanish province, beside '
                            'the shady Parque de María Luisa.', 'Plaza de España Sevilla'),
        ('Las Setas', 'A giant timber canopy, nicknamed “the mushrooms”, with a walkway across the top. Lovely at sunset.', 'Setas de Sevilla'),
    ]),
    ('Wander', [
        ('Santa Cruz', 'The old Jewish quarter: narrow lanes, orange trees and tiny squares.', 'Barrio Santa Cruz Sevilla'),
        ('Triana', 'Across the river, and long the home of the city’s potters and flamenco. Start at the market by the bridge.', 'Triana Sevilla'),
        ('Alameda de Hércules', 'A long, tree-lined square full of bars and terraces, liveliest at night.', 'Alameda de Hércules Sevilla'),
    ]),
    ('Taste', [
        ('Salmorejo', 'A thick, cold tomato soup topped with ham and egg.', None),
        ('Espinacas con garbanzos', 'Spinach and chickpeas with cumin, and a good vegetarian tapa.', None),
        ('Pescaíto frito', 'Small fish, lightly floured and fried.', None),
        ('Jamón ibérico', 'Cured ham, sliced paper-thin. Try it with a glass of dry sherry.', None),
    ]),
]
FAVOURITES = []   # dicts: name, note, url (Caroline and Suraj's own recommendations)
