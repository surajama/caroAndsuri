"""Every word on the wedding website, in one place. After editing, run:  python3 tools/site/build.py

None means "we don't know yet": that line, or that FAQ question, stays off the website until it is filled in.
Each day's venue, date, time and dress code appear once on its page, at the top, so leave them out of the descriptions.
"""

RSVP_BY = 'January 31, 2027'

# Where the RSVP form sends replies: the Google Sheet's web app address (see tools/rsvp/README.md).
# None = the form says it isn't open yet.
RSVP_ENDPOINT = None

# Plated choices for Saturday's reception: dicts with name and note (a short description, or '').
# While this is empty the form shows three stand-ins, and the build refuses to open RSVPs.
DISHES = []

# key: look (matches the invitation card); card: which invitation card, 0 = cover
EVENTS = {
    'mehendi': dict(
        name='Mehendi & Welcome Party', card=1, paper='burgundy', ink='cream',
        venue='Faena River Club', maps='Faena River Club Sevilla',
        about='The celebrations begin with henna: intricate patterns painted onto the hands, with music and good '
              'company while they dry. Guests are welcome to have some too.',
        address=None,
        transport=None, food=None,
        know='Wet henna can stain, so choose sleeves that push up easily. The colour lasts a week or two on the skin.'),
    'wedding': dict(
        name='Wedding Ceremony', card=2, paper='cream', ink='olive',
        venue='Casa de Pilatos', maps='Casa de Pilatos Sevilla',
        about='We’ll say our vows in a Sevillian palace known for its painted tiles, courtyard and gardens.',
        address=None,
        transport=None, food=None, know=None),
    'reception': dict(
        name='Reception', card=3, paper='brown', ink='cream',
        venue='Casa de Pilatos', maps='Casa de Pilatos Sevilla',
        about='Dinner is plated, so please choose your dish when you <a href="rsvp.html">RSVP</a>. On the night, look up: '
              'the carved ceiling behind this page is one of the palace’s own.',
        address=None,
        transport=None, food=None, know=None),
    'pheras': dict(
        name='Pheras', card=4, paper='olive', ink='cream',
        venue='Hacienda Villanueva del Pitamo', maps='Hacienda Villanueva del Pítamo Sevilla',
        about='The heart of a Hindu wedding. We’ll walk around a sacred fire together, and each circle carries a '
              'promise for married life.',
        address=None,
        transport=None, food=None, know=None),
    'sangeet': dict(
        name='Reception & Sangeet', card=5, paper='blue', ink='burgundy',
        venue='Hacienda Villanueva del Pitamo', maps='Hacienda Villanueva del Pítamo Sevilla',
        about='An evening of music and dancing.',
        address=None,
        transport=None, food=None, know=None),
}

DATES = 'May 21 to 23, 2027'

# dress_icon: shirt, tuxedo or kurta (drawn in build.py)
# drawing: the venue's line drawing in venues/ (made by tools/venues), or None
DAYS = [
    dict(slug='schedule-friday', name='Friday', date='May 21, 2027', theme='Meet us Where we Met', time='7PM to late',
         dress='All-white and beige, <span class="whole">semi-casual</span>', dress_icon='shirt', drawing='faena', pinterest=None, events=['mehendi']),
    dict(slug='schedule-saturday', name='Saturday', date='May 22, 2027', theme='Meet us in the Garden', time='8PM to late',
         dress='Black tie optional', dress_icon='tuxedo', drawing='pilatos', pinterest=None, events=['wedding', 'reception']),
    dict(slug='schedule-sunday', name='Sunday', date='May 23, 2027', theme='Meet us under the Stars', time='6PM to late',
         dress='Colourful Indian attire', dress_icon='kurta', drawing='pitamo', pinterest=None, events=['pheras', 'sangeet']),
]

STORY = [
    dict(title='How we met', text=None),
    dict(title='The proposal', text=None),
    dict(title='Why Sevilla', text=None),
]

ARRIVING = [
    ('By air', 'Sevilla’s airport (SVQ) is a short drive from the city centre. Málaga (AGP) has more international flights and '
               'is a little over two hours away by road.'),
    ('By train', 'About two and a half hours from Madrid to Santa Justa station.'),
    ('In the city', 'The old centre is best explored on foot, and taxis are easy to find.'),
    ('Before you book', 'Check Spain’s entry rules for your passport, as they can change.'),
]
HOTELS = []       # dicts: name, note, url
SHUTTLES = None   # transport between hotels and venues

FAQ = [
    ('Do I need to come to every event?', None),
    ('Can I bring a guest?', None),
    ('Are children welcome?', None),
    ('What should I wear?', 'Each day has its own dress code, listed in the <a href="schedule.html">schedule</a>. '
                            'Please do wear Indian clothes on Sunday, whether or not you’re Indian.'),
    ('I’ve never been to an Indian wedding. What should I expect?',
     'Colour, music, food and a lot of dancing. <a href="schedule-friday.html">Friday</a> and '
     '<a href="schedule-sunday.html">Sunday</a> explain what happens at each event.'),
    ('How do I get between the venues?', None),
    ('What will the weather be like?', None),
    ('I have a dietary requirement or allergy.', 'There’s a space for it on the <a href="rsvp.html">RSVP form</a>.'),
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
