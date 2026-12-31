"""Every word on the wedding website, in one place. After editing, run:  python3 tools/site/build.py

None means "we don't know yet": that line, or that FAQ question, stays off the website until it is filled in.
Each day's venue, date, time and dress code appear once on its page, at the top, so leave them out of the descriptions.
The order of each evening is in the planning spreadsheet, not here: this file is public, and parts of it are a surprise.
"""

RSVP_BY = 'January 31, 2027'

# Where the RSVP form sends replies: the Google Sheet's web app address (see tools/rsvp/README.md).
# None = the form says it isn't open yet.
RSVP_ENDPOINT = 'https://script.google.com/macros/s/AKfycbw-WRS3TTdE43nbwjnNLzy-8IRQmbApyRyBup-Su17PIL6lr3rv_Mo5apF1Fval0hA/exec'

# Saturday's dinner. Every guest who is coming picks one from each course on the RSVP form: (name, its drawing in food.py).
# The courses themselves (starter, main, dessert) are also columns in the Google Sheet: see tools/rsvp/Code.gs.
DINNER = {
    'starter': [('Scallops', 'scallops'), ('Pumpkin', 'pumpkin')],
    'main': [('Lamb', 'lamb'), ('Turbot', 'turbot'), ('Aubergine tortelloni', 'tortelloni')],
    'dessert': [('Strawberry', 'strawberry'), ('Chocolate', 'chocolate')],
}
CHILDREN = 'Children’s menu'   # what the spreadsheet shows, as all three courses, for a child who has it

# At the top of the home page, under the big flower
WELCOME = ('Twelve years after we met under the stars in Taipei, we’re so excited to bring our families and favourite people together to celebrate our wedding. '
           'If you’ve received this invitation, you’re someone we truly cherish. We hope you’ll join us for the party of the century in sunny Sevilla, a city we’ve come to love.')
# the second paragraph, which ends with a link to the RSVP page
WELCOME_MORE = ('We’ve made this website to provide you with all the details you’ll need to know and, more importantly, to get you excited to party! '
                f'<a href="rsvp.html">Please RSVP by <span class="whole">{RSVP_BY}</span></a>.')

# about: one paragraph per item. tip: shown after "Tip:", or None
# key: look (matches the invitation card); card: which invitation card, 0 = cover
# food stays general: Caroline wants the details of the meals to be a surprise
EVENTS = {
    'mehendi': dict(
        name='Mehendi & Welcome Party', card=1, paper='burgundy', ink='cream',
        venue='Faena River Club', maps='Faena River Club Sevilla',
        about=['On Friday, Sevilla stands in for Taipei. We’re kicking off the weekend with a riverside party inspired by our first date which took place at a Taiwanese cocktail '
               'and shisha bar in the colourful lantern-filled neighbourhood of Ximending.',
               'We’ll feast on East Asian specialties, enjoy Faena’s masterful libations and have mehendi (henna) painted onto our hands. '
               'We’ll embrace our jetlag, partying late into the night together over good music, a surprise dessert, and even better company.'],
        address=None,
        food='East Asian-inspired small plates, passed around from 7:30PM, with cocktails and mocktails.',
        tip='Wet henna can stain, so choose sleeves that push up easily. The colour lasts a week or two on the skin.',
        photo=('3L8A4486', 'Caro and Suri standing hand in hand at an intersection in Taipei at night, under a tall neon sign')),   # one of ENGAGEMENT, below
    'wedding': dict(
        name='Wedding Ceremony', card=2, paper='cream', ink='olive',
        venue='Casa de Pilatos', maps='Casa de Pilatos Sevilla',
        about=['We’ll meet you in the palace’s Italian Garden to say our vows. '
               # from the palace's own foundation, fundacionmedinaceli.org (checked December 2026)
               'Casa de Pilatos dates back to 1483, and its orchard became this garden in the 16th century.'],
        address=None,
        food=None, tip=None),
    'reception': dict(
        name='Andalusian Reception', card=3, paper='brown', ink='cream',
        venue='Casa de Pilatos', maps='Casa de Pilatos Sevilla',
        about=['Be sure to come hungry: we’ll enjoy the best that Andalusia has to offer during cocktail hour, then sit down to a plated Spanish dinner under the stars. '
               'We’ll hear some speeches from the ones we love, and then party the night away.'],
        address=None,
        food='Cocktails and canapés, then a three-course Spanish dinner with a vegetarian option. Please choose your starter, main and dessert when you <a href="rsvp.html">RSVP</a>.',
        tip='Bring your dancing shoes, and a comfier outfit to change into if you like. We’ll be exploring the palace grounds and partying until the wee hours of the morning.'),
    'pheras': dict(
        name='Pheras', card=4, paper='olive', ink='cream',
        venue='Hacienda Villanueva del Pitamo', maps='Hacienda Villanueva del Pítamo Sevilla',
        about=['Our finale embraces all the drama, splendour and joy of an Indian wedding. The Hacienda dates back to the late Middle Ages and is the most picturesque '
               'setting for the pheras. The pheras form the symbolic heart of a Hindu wedding: we’ll walk around a sacred fire together seven times, and each circle carries a promise for married life.'],
        address=None,
        food='Indian snacks and drinks before the ceremony.', tip=None),
    'sangeet': dict(
        name='Indian Reception & Sangeet', card=5, paper='blue', ink='burgundy',
        venue='Hacienda Villanueva del Pitamo', maps='Hacienda Villanueva del Pítamo Sevilla',
        about=['We’ll enjoy our favourite Indian dishes, first over cocktails and then at a formal dinner. Then the sangeet begins, and we’ll all come together to watch '
               'our friends and family dance like they’re in a Bollywood movie.'],
        address=None,
        food='Indian bites over cocktails, then dinner served at the table, with plenty for vegetarians, and dessert later in the evening.',
        tip='Expect to get loud and party hard: the Hacienda has no neighbours for miles, so we can truly let loose. There’s space on site to change into something lighter, should you wish to dazzle us with your breakdancing.'),
}

DATES = 'May 21 - 23, 2027'

# dress_icon: shirt, tuxedo or kurta (drawn in build.py)
# dress_more: what the "i" beside the dress code says, one paragraph per item; also on the Outfit Inspiration page
# pinterest: the plain, public address of the day's Pinterest board (never the pin.it link: that one invites people to edit the board)
# paper, ink: the colours of the day's card on the Home and Schedule pages, when they aren't those of its first event
# drawing: the venue's line drawing in venues/ (made by tools/venues), or None
DAYS = [
    dict(slug='schedule-friday', name='Friday', date='May 21, 2027', theme='Meet us Where we Met', time='7PM to late',
         dress='All-white and beige, <span class="whole">semi-casual</span>', dress_icon='shirt', drawing='faena', moving=['faena-sky', 'faena-tail'],
         pinterest='https://www.pinterest.com/carolinekwesley/weslani-wedding-welcome-party/', events=['mehendi'],
         dress_more=['White, ivory, cream or sand: any mix of pale shades is perfect. Think a linen shirt and light trousers, or an easy summer dress. No tie needed.',
                     'Evenings by the river can turn cool, so bring a light layer.']),
    dict(slug='schedule-saturday', name='Saturday', date='May 22, 2027', theme='Meet us in the Garden', time='8PM to late',
         dress='Black tie optional', dress_icon='tuxedo', drawing='pilatos', moving=['pilatos-water'],
         pinterest='https://www.pinterest.com/carolinekwesley/weslani-wedding-western-gala-night/', events=['wedding', 'reception'],
         dress_more=['Formal eveningwear. Wear a tuxedo if you’d like to, or a dark suit and tie. A long gown or a dressy cocktail dress is just as welcome.',
                     'The palace has gardens and old stone floors, so a block heel will be happier than a stiletto.']),
    dict(slug='schedule-sunday', name='Sunday', date='May 23, 2027', theme='Meet us under the Stars', time='6PM to late',
         dress='Colourful Indian attire', dress_icon='kurta', paper='blue', ink='burgundy', drawing='pitamo', moving=['pitamo-ball'],
         pinterest='https://www.pinterest.com/carolinekwesley/weslani-wedding-indian-ceremony-reception/', events=['pheras', 'sangeet'],
         dress_more=['Please wear Indian clothes, whether or not you’re Indian, and the brighter the better. That could be a lehenga, a sari or an anarkali, or a kurta or a sherwani.',
                     'New to it? A kurta or a ready-made lehenga is an easy place to start.']),
]

# place: a line under the title. text: one paragraph per item. art: an illustration in story/ (its size in pixels, and what it shows); without one, the words stand alone.
STORY = [
    dict(key='met', title='Where we met', place='Taipei', art='taipei', size=(1125, 1910),
         text=['An old legend says an invisible red thread ties together two people who are meant to meet. Ours was tied under the stars one evening in June 2015, '
               'when we met in Ximending, Taipei’s lantern-filled neighbourhood.',
               'Caro had come for a summer of intensive Mandarin. Suri quickly appointed himself her local tour guide, and showed her Taipei through his eyes. '
               'We spent the next five years living long distance, but our hearts have belonged to each other ever since.'],
         alt='Line drawing of Suri kissing Caro on the cheek, with Taipei 101 and the city behind them'),
    dict(key='asked', title='The proposal', place='Fanal Forest, Madeira', art='madeira', size=(1125, 1500),
         text=['On our ten-year anniversary, Suri proposed on a misty mountaintop in the Fanal Forest of Madeira.'],
         alt='Line drawing of Suri on one knee, holding out a ring to Caro, under the old trees of Fanal Forest'),
]

ARRIVING = [       # icon (drawn in build.py), title, words
    ('plane', 'By air', 'Sevilla’s airport (SVQ) is a short drive from the city centre. Málaga (AGP) has more international flights and '
               'is a little over two hours away by road.'),
    ('train', 'By train', 'About two and a half hours from Madrid to Santa Justa station.'),
    ('taxi', 'In the city', 'The old centre is best explored on foot, and taxis are easy to find.'),
]
# What guests need to enter Spain. Checked in December 2026 against the official pages linked here: check again in spring 2027.
ENTRY_INTRO = [
    'Whichever passport you travel on, it should have been issued within the last ten years and be valid for at least three months after '
    'you leave Europe’s Schengen area. At the border you may be asked for your return ticket, proof of where you’re staying and proof of funds. '
    'Your photo and fingerprints may be taken too.',
]
# Under "Before you book", each flag opens its own words. Those who don't need a visa are also told about ETIAS.
ENTRY = [       # flag (drawn in tools/site/flags.py), title, words (a list makes paragraphs), link
    ('canada', 'Canada', 'No visa needed for stays of up to 90 days. You may need an ETIAS.',
     ('Government of Canada advice', 'https://travel.gc.ca/destinations/spain')),
    ('india', 'India', ['You’ll need a Schengen visa (€90, plus a service fee), so please start early. Apply in person through BLS, Spain’s visa centre, '
                       'from six months to 15 days before you travel. A decision usually takes 15 days, but can take 45.',
                       'You’ll need two blank passport pages, travel insurance covering at least €30,000, a hotel booking and three months of bank statements. '
                       'If you live in another country, apply through Spain’s consulate there.'],
     ('Spain’s visa page for India', 'https://www.exteriores.gob.es/Consulados/Mumbai/en/ServiciosConsulares/Paginas/Consular/Visados-Schengen.aspx')),
    ('taiwan', 'Taiwan', 'No visa needed for stays of up to 90 days, as long as your passport shows your national identity card number. '
                         'You may need an ETIAS.',
     ('EU advice for Taiwan', 'https://eeas.europa.eu/taiwan/travel-study_en')),
    ('usa', 'United States', 'No visa needed for stays of up to 90 days. You may need an ETIAS.',
     ('Spain’s entry rules', 'https://exteriores.gob.es/Consulados/chicago/en/ServiciosConsulares/Paginas/Consular/Condiciones-de-entrada-en-Espana.aspx')),
]
ETIAS = ('What is an ETIAS?', 'A new online travel permit (€20) for visitors who don’t need a visa. It hasn’t started yet, and nobody can apply, '
         'but it may begin around the time of the wedding. Please check the official site before you fly, and ignore any '
         'other site that offers to sell you one.',
         ('Official ETIAS site', 'https://travel-europe.europa.eu/en/etias/about-etias/what-is-etias'))
ENTRY_NOTE = 'Correct as of December 2026. Rules can change, so please check the official page for your passport before you book.'
WEDDING_HOTEL = [
    'Our immediate families will be staying at Hotel Las Casas de la Judería. Rooms there are limited, so we don’t recommend '
    'booking it yourself.',
    'Before you book anywhere, please check with the family, as a room may already have been reserved for you.',
]
# The hotels we recommend. They show on the Travel page (name, note, url) and as pins on the Guide's map (at, maps).
HOTELS_INTRO = 'We recommend these hotels, all a short walk from the wedding hotel. They’re marked on <a href="guide.html">our map</a> too.'
HOTELS = [
    dict(name='Hotel Murillo Reinoso', drawing='murillo', note='In the lanes of Santa Cruz, with a pool in its patio.',
         url='https://www.hotelmurilloreinoso.com/', at=(37.38571, -5.98947), maps='Hotel Murillo Reinoso Sevilla'),
    dict(name='Petit Palace Santa Cruz', drawing='petit-palace', note='An old mansion with a leafy patio, and bicycles to borrow for free.',
         url='https://www.petitpalace.com/en/hotels/petit-palace-santa-cruz/', at=(37.38836, -5.98942), maps='Petit Palace Santa Cruz Sevilla'),
    dict(name='Aguilas5 SevillaSuites', drawing='aguilas5', note='Apartments with their own kitchens, and a shared rooftop terrace.',
         url='https://www.aguilas5.com/', at=(37.38994, -5.98929), maps='Aguilas5 SevillaSuites'),
    dict(name='Casa Teva Rooms', drawing='casa-teva', note='Simple rooms just around the corner from Casa de Pilatos.',
         url='https://casatevasevilla.com/', at=(37.39048, -5.98785), maps='Casa Teva Rooms Sevilla'),
    dict(name='Catalonia Giralda', drawing='catalonia', note='A larger hotel with a pool, near Casa de Pilatos.',
         url='https://www.cataloniahotels.com/en/hotel/catalonia-giralda', at=(37.39015, -5.98483), maps='Hotel Catalonia Giralda Sevilla'),
]
# Between hotels and venues. Walking times are OpenStreetMap routes from the wedding hotel. Fares are worked out from Sevilla's official
# 2026 taxi meter rates, plus the 3.5% rise proposed for 2027; the lower figure is the early evening, the higher one late at night.
GETTING_AROUND = [
    'On Friday and Saturday, both venues are a pleasant walk or a short ride from the wedding hotel, so we’ll leave the journey to you. '
    'Wander over through the old streets, or take a taxi and save your feet for the dancing: whatever suits you best.',
    'Sunday’s venue is a little way out of the city centre, so a shuttle will run between a stop near the wedding hotel and the hacienda. If you’d rather '
    'come and go in your own time, you’re very welcome to arrange your own transport.',
]
JOURNEYS = [    # day, venue, then lines of (icon drawn in build.py, words)
    ('Friday', 'Faena River Club', [('walk', 'About 20 minutes on foot'), ('taxi', 'About €7 to €12 by taxi or Uber')]),
    ('Saturday', 'Casa de Pilatos', [('walk', 'Under 10 minutes on foot'), ('taxi', 'About €6 to €8 by taxi or Uber')]),
    ('Sunday', 'Hacienda Villanueva del Pitamo', [('bus', 'Shuttle provided. Stop and times coming soon'),
                                                  ('taxi', 'About €17 to €20 by taxi or Uber, or €21 to €30 late at night')]),
]
JOURNEYS_NOTE = 'All from the wedding hotel, each way, and approximate. Taxis cost more after 10PM, and Uber’s prices change with demand.'

# Heading, then its questions and answers. Times come from the planning spreadsheet's Run of Show tabs. None keeps a question off the page until the couple decide.
FAQ = [
    ('RSVP', [
        ('When do I need to RSVP by?', f'By {RSVP_BY}, please, on our <a href="rsvp.html">RSVP page</a>. One person can reply for up to six people.'),
        ('Do I need to come to every event?', 'We’d love to have you at all three. Each day is completely different, and we promise you won’t be bored. '
                                              'If you can only make part of the weekend, just let us know.'),
        ('Can I bring a guest?', 'Yes! Please include them when you <a href="rsvp.html">RSVP</a>.'),
        ('Are children welcome?', 'Yes! Please include them when you <a href="rsvp.html">RSVP</a> too. You can choose a children’s menu for Saturday’s dinner.'),
        ('I have a dietary requirement or allergy. Will I go hungry?',
         'Not on our watch. Tell us on the <a href="rsvp.html">RSVP form</a> and we’ll pass it on to the kitchens. There are vegetarian dishes at both sit-down dinners.'),
        ('Can I request a song?', 'Please do! There’s a space for one on the <a href="rsvp.html">RSVP form</a>.'),
        ('Do you have a gift registry?', 'No. As the old saying goes, your presence is truly the gift. We take this very seriously: we really would like you to save your money '
                                         '(to maybe join us for a leg of our honeymoon trip in 2028 😉).'),
    ]),
    ('Getting there', [
        ('When should I arrive, and when should I leave?', 'Try to be in Sevilla by Friday afternoon, as the first party is that evening. Sunday will be a late one, so we’d fly home on Monday at the earliest. '
                                                           'If you can stay longer, do: we’ve put our favourite places on <a href="guide.html">Explore Sevilla</a>.'),
        ('Do I need a visa?', 'It depends on your passport. Press your flag under “Before you book” on the <a href="travel.html">Travel page</a>. If you do need one, please start early.'),
        ('Where should I stay?', 'Please check with the family before you book, as a room may already have been reserved for you. If not, our favourite hotels are on the <a href="travel.html">Travel page</a>.'),
        ('How do I get to each venue?', 'Friday’s and Saturday’s venues are a walk or a short taxi ride from the old centre. Sunday’s is a little way out of the city, so there’ll be a shuttle. '
                                        'Walking times and taxi fares are on the <a href="travel.html">Travel page</a>.'),
        ('What will the weather be like?', 'Usually warm and sunny, with highs of about 28°C (82°F) and evenings of about 15°C (59°F). It can get a lot hotter, so pack for heat and bring a light layer for later. '
                                           'The sun doesn’t set until about 9:30PM.'),
    ]),
    ('What to wear', [
        ('What’s the dress code?', 'Friday is all-white and beige, semi-casual. Saturday is black tie optional. Sunday is colourful Indian attire. '
                                   'There’s more on our <a href="outfits.html">Outfit Inspiration</a> page.'),
        ('I’m not Indian. Can I really wear Indian clothes on Sunday?', 'Yes, please do! We’d love to see you in them, and the brighter the better. A kurta or a ready-made lehenga is an easy place to start.'),
        ('Can I wear white?', 'On Friday, absolutely: that’s the dress code. On Saturday, please leave the white to the bride.'),
        ('What shoes should I bring?', 'Ones you can dance in. Saturday’s palace has gardens and old stone floors, so a block heel will be happier than a stiletto. Sunday’s Indian Reception & Sangeet is in the Hacienda’s gardens, so block heels are preferred there, too.'),
        ('Can I change into something comfier?', 'Yes. Bring a second outfit on Saturday if you’d like one, and on Sunday there’s space at the Hacienda to change into something lighter.'),
    ]),
    ('The celebrations', [
        ('What time should I be there?', '<a href="schedule-friday.html">Friday</a> starts at 7PM. On <a href="schedule-saturday.html">Saturday</a>, please arrive at 8PM, as the ceremony begins at 8:20PM. '
                                         'On <a href="schedule-sunday.html">Sunday</a>, please arrive at 6PM, as the pheras begin at 6:20PM.'),
        ('How late will the parties go?', 'Until about 2AM on Friday and 4AM on Saturday. Sunday will be late too. Naps are encouraged.'),
        ('When will we eat?', 'On Friday, small plates are passed around from 7:30PM. On Saturday, canapés come out at about 8:45PM and dinner is at 9:30PM, which is perfectly normal in Spain, so have a late lunch. '
                              'On Sunday, there are snacks and drinks from 6PM, before the pheras, and dinner comes later.'),
        ('How do I get henna done?', 'Come and find the artists on Friday. They’ll be painting until 9:30PM, so don’t leave it too late. Everyone is welcome to have some.'),
        ('I’ve never been to an Indian wedding. What should I expect?',
         'Colour, music, food and a lot of dancing. There are three parts: the mehendi on <a href="schedule-friday.html">Friday</a>, when hands are painted with henna, then the pheras and the sangeet on '
         '<a href="schedule-sunday.html">Sunday</a>. The pheras are the ceremony itself, when we walk around a sacred fire. The sangeet is the party, with performances by our friends and family.'),
        ('Can I take photos during the ceremony?',
         'We’ve invested in one of the most talented wedding photographers in Europe, and we’d love your help protecting that investment by keeping your phones away while we say our vows in the '
         'Italian Garden. When we look back at these photos in the future, we want to see your beautiful faces, not your phones!'),
        ('Who can I contact if I have a question?', 'If you’re on the bride’s side, ask the Man of Honour, Rob. If you’re on the groom’s side, ask the Best Man, Shashi. We’ll send you their contact details closer to the time.'),
    ]),
]

# The photo at the foot of the FAQ page (one of ENGAGEMENT, below), what it shows, and the words in Caro's speech bubble
FAQ_PHOTO = ('3L8A4892-2', 'Caro and Suri at a restaurant table in Taipei, holding up their glasses of beer', 'Ask us dumb questions and we’ll tell Ralph to bite you')

# The city's story in a few lines, under the title of the Explore Sevilla page (guide.html)
SEVILLA_HISTORY = ('Sevilla is more than 2,000 years old. The Romans called it Hispalis; the Moors, who ruled for five centuries, called it Ishbiliya. '
                   'Castile took the city in 1248, and in the 1500s trade with the Americas made it one of the richest in Europe.')
SEVILLA_INVITATION = ('Check out the map below to explore Sevilla through our eyes by toggling on our customized walking routes for thrifting, tapas, or a café crawl. '
                      'In your free days before our evenings of events, make a visit to some of our favourite stops. '
                      'You can also check out some of Sevilla’s most iconic dishes below.')

# The Guide page's map: where things are (latitude, longitude). Pitamo is off the map, so it gets a bubble of its own.
MAP_VENUES = [
    dict(drawing='faena', name='Faena River Club', at=(37.38750, -6.00235), day=0),
    dict(drawing='pilatos', name='Casa de Pilatos', at=(37.39025, -5.98710), day=1),
]
MAP_FAR = dict(drawing='pitamo', name='Hacienda Villanueva del Pitamo', at=(37.32762, -5.95910), day=2)
MAP_QUARTERS = [
    ('Alameda de Hércules', (37.39835, -5.99560)),
    ('Santa Cruz', (37.38125, -5.98790)),
    ('Triana', (37.38180, -6.00480)),
]

# The layers guests can switch on and off, in the key's order. A layer with no places stays out of the key.
# The third item says whether it is on when guests arrive. Icons are in build.py, colours in site.css.
MAP_LAYERS = [
    ('venues', 'Venues', True),
    ('hotels', 'Hotels', True),
    ('restaurants', 'Restaurants', False),
    ('cafes', 'Cafés & Desserts', False),
    ('sights', 'Sights & Activities', False),
    ('shops', 'Shops & Services', False),
]
# Their places: dicts with name, note (a few words, or ''), at (latitude, longitude) and maps (what to search for in Google
# Maps). ours=True marks the wedding hotel, which gets its own colour. Venues are above; sights take their words from
# "See & Do" in GUIDE, so only their positions are here.
# order is the dish to try there.
# place is Google's own number for the exact spot, for names with several branches and for every stop of a walk below.
MAP_PLACES = {
    'hotels': [
        dict(name='Hotel Las Casas de la Judería', note='Our wedding hotel', at=(37.38678, -5.98728),
             maps='Hotel Las Casas de la Judería Sevilla', ours=True),
        *HOTELS,
    ],
    'restaurants': [
        dict(name='La Casa del Tigre', note='Our favourite restaurant in the city', at=(37.39496, -5.99232),
             order='patatas bravas', maps='La Casa del Tigre Sevilla',
             place='ChIJPyT_0sNtEg0RXql6nc0vKOM'),
        dict(name='Desacato', note='Inventive plates to share', at=(37.39401, -5.99480),
             maps='Desacato Restaurante Sevilla'),
        dict(name='TKO Sevilla', note='Tacos', at=(37.39298, -5.99381),
             maps='TKO Sevilla tacos'),
        dict(name='Bar Picantón', note='Tapas', at=(37.39235, -5.99356),
             maps='Bar Picantón Sevilla'),
        dict(name='Bar Casa Vizcaíno', note='An old bar on Calle Feria', at=(37.39680, -5.99124),
             maps='Bar Casa Vizcaíno Calle Feria Sevilla'),
        dict(name='Bar El Comercio', note='An old bar known for its churros', at=(37.39077, -5.99238),
             maps='Bar El Comercio Calle Lineros Sevilla'),
        dict(name='Bar Alfalfa', note='Tapas', at=(37.38998, -5.99012),
             maps='Bar Alfalfa Sevilla'),
        dict(name='Taqueria Doña Kika', note='Tacos', at=(37.38951, -5.98994),
             maps='Taqueria Doña Kika Sevilla'),
        dict(name='En la Espero Te Esquina', note='Tapas', at=(37.38908, -5.99043),
             maps='En la Espero Te Esquina Sevilla'),
        dict(name='La Bartola', note='Tapas', at=(37.38767, -5.98855),
             order='croquetas', maps='La Bartola Sevilla',
             place='ChIJZxeYDxxsEg0R4CLguqWIJIo'),
        dict(name='Antigüedades', note='Tapas', at=(37.38729, -5.99281),
             maps='Antigüedades Bar de Tapas Sevilla'),
        dict(name='La Sacristía', note='Tapas', at=(37.38608, -5.99064),
             maps='La Sacristía Tapas Sevilla'),
        dict(name='Bodega Santa Cruz', note='Tapas', at=(37.38601, -5.99077),
             order='montadito de pringá', maps='Bodega Santa Cruz Las Columnas Sevilla',
             place='ChIJr6w91htsEg0RJ7OrcxZD8Eg'),
        dict(name='Las Teresas', note='Tapas', at=(37.38597, -5.98932),
             order='gambas', maps='Bar Las Teresas Sevilla',
             place='ChIJ88t_VxlsEg0R2RwZljCB4SM'),
        dict(name='100 Montaditos', note='Little filled rolls', at=(37.38691, -5.99402),
             maps='100 Montaditos Avenida de la Constitución Sevilla'),
        dict(name='Hijo de E. Morales', note='An old wine bar with tapas', at=(37.38651, -5.99458),
             order='jamón ibérico', maps='Hijo de E. Morales Sevilla',
             place='ChIJiQuRuhBsEg0Rzl7GC6eJMNI'),
        dict(name='Bodegas Díaz-Salazar', note='Wine and tapas', at=(37.38652, -5.99507),
             maps='Bodegas Díaz-Salazar Sevilla'),
        dict(name='Bodeguita Antonio Romero', note='Tapas', at=(37.38555, -5.99541),
             order='pescaíto frito', maps='Bodeguita Antonio Romero Sevilla',
             place='ChIJ9alaRZNtEg0RKsvb39k1scY'),
        dict(name='Casa Mikva', note='Andalusian, Sephardic and Arabic dishes', at=(37.38633, -5.98750),
             maps='Casa Mikva Sevilla'),
        dict(name='La Gorda de los Jardines', note='', at=(37.38546, -5.98644),
             maps='Restaurante La Gorda de los Jardines Sevilla'),
    ],
    'cafes': [
        dict(name='Heladería Bolas', note='Ice cream', at=(37.39367, -5.99374),
             maps='Heladería Bolas Sevilla'),
        dict(name='Syra Coffee', note='Coffee', at=(37.39451, -5.99140),
             maps='Syra Coffee Las Setas Sevilla',
             place='ChIJA-yTGGttEg0RdxC2Aw6XmdY'),
        dict(name='chök', note='Chocolate and sweet treats', at=(37.38993, -5.99227),
             maps='chök Sevilla',
             place='ChIJRWu3QnltEg0Rvz5efUMfd80'),
        dict(name='Kala', note='Greek frozen yogurt', at=(37.38967, -5.99295),
             maps='KALA Greek Frozen Yogurt Sevilla'),
        dict(name='Gelateria Mito', note='Ice cream, by Plaza del Salvador', at=(37.38955, -5.99341),
             maps='Gelateria MITO Plaza del Salvador Sevilla'),
        dict(name='Gelateria Mito', note='Ice cream, by the Cathedral', at=(37.38534, -5.99473),
             maps='Gelateria MITO Plaza del Cabildo Sevilla'),
        dict(name='De Nata', note='Portuguese custard tarts', at=(37.38660, -5.98994),
             maps='De Nata Santa Cruz Mateos Gago Sevilla'),
        dict(name='Moin Café', note='Café', at=(37.38637, -5.98721),
             maps='Moin Café Sevilla',
             place='ChIJ9YJQBhZtEg0RLlnOTMqmcmg'),
        dict(name='Calentería 1860', note='An essential stop for churros', at=(37.38582, -5.98694),
             maps='Calentería 1860 Churrería Sevilla',
             place='ChIJ4-tQgNxtEg0RFhOY2m7UBUQ'),
        dict(name='Jester', note='Coffee and juice, near Santa Cruz', at=(37.38585, -5.98634),
             maps='JESTER Specialty Coffee & Juice Puerta de la Carne Sevilla',
             place='ChIJfUhbgx5sEg0R04Vsf2ucfD0'),
        dict(name='Jester', note='Coffee, near the Alameda', at=(37.39624, -5.99407),
             maps='Jester Coffee Calle Amor de Dios Sevilla',
             place='ChIJveBLGwBtEg0RLNbWAgAy5vc'),
    ],
    'shops': [
        dict(name='Miphai', note='Dresses for weddings and parties', at=(37.39170, -5.99373),
             maps='Miphai Calle Cuna Sevilla'),
        dict(name='Mosaico Vintage', note='Second-hand clothes', at=(37.39869, -5.99154),
             maps='Mosaico Vintage Calle Feria Sevilla',
             place='ChIJ7TAZaQBtEg0R4Dl9oRXucP4'),
        dict(name='Antro Vintage', note='Vintage clothes', at=(37.39768, -5.99162),
             maps='Antro Vintage Sevilla',
             place='ChIJnf1x0QltEg0RPLrginf5GGw'),
        dict(name='El Jueves', note='A street flea market, on Thursday mornings only', at=(37.39718, -5.99120),
             maps='El Jueves rastro Calle Feria Sevilla',
             place='ChIJ__-vuwdsEg0Rt4Xx37uY55E'),
        dict(name='Rómula Vintage', note='Vintage clothes', at=(37.39632, -5.99129),
             maps='Rómula vintage Sevilla',
             place='ChIJVUQZRjJtEg0Rr9afgtMJOVc'),
        dict(name='Nonna’s Vintage', note='Vintage clothes', at=(37.39618, -5.99109),
             maps="Nonna's Vintage Sevilla",
             place='ChIJk4jv_IxtEg0RKCd5HpuGyG8'),
        dict(name='AIRE Ancient Baths', note='Candlelit baths and massages', at=(37.38780, -5.99005),
             maps='AIRE Ancient Baths Sevilla'),
    ],
}
MAP_SIGHTS = {
    'Real Alcázar': (37.38321, -5.99018),
    'The Cathedral and La Giralda': (37.38600, -5.99280),
    'Plaza de España': (37.37697, -5.98694),
    'Las Setas': (37.39312, -5.99185),
    'Flamenco Museum': (37.38895, -5.99113),
    'La Casa del Flamenco': (37.38636, -5.98853),
    'Murillo Gardens': (37.38410, -5.98789),        # at the ficus trees
    'Parque de María Luisa': (37.37449, -5.98836),
    'Guadaluxe River Cruise': (37.38027, -5.99510),  # the landing stage by the San Telmo bridge
}

# Each entry: name, words, what to search for in Google Maps (or None) and, if there is one, a link: (label, address)
GUIDE = [
    ('See & Do', [
        ('Real Alcázar', 'A royal palace of carved plaster, tilework and gardens. Book ahead: tickets sell out.', 'Real Alcázar de Sevilla'),
        ('The Cathedral and La Giralda', 'One of the largest Gothic churches in the world. Its bell tower began life as a '
                                         'minaret, and you climb it by ramps rather than stairs.', 'Catedral de Sevilla Giralda'),
        ('Plaza de España', 'A sweeping half-circle of bridges and tiled alcoves, one for each Spanish province, beside '
                            'the shady Parque de María Luisa.', 'Plaza de España Sevilla'),
        ('Las Setas', 'A giant timber canopy, nicknamed “the mushrooms”, with a walkway across the top. Lovely at sunset, and next to our favourite Sevilla restaurant, La Casa del Tigre.', 'Setas de Sevilla'),
        ('Flamenco Museum', 'The story of flamenco dance, told through film, costumes and photographs, in an 18th-century '
                            'house. There are live shows here too.', 'Museo del Baile Flamenco Sevilla'),
        ('La Casa del Flamenco', 'An intimate hour of live guitar, singing and dance in the old Jewish quarter, with several '
                                 'shows a day.', 'La Casa del Flamenco Sevilla',
         ('Book tickets', 'https://lacasadelflamencosevilla.sacatuentrada.es/en/entradas/la-casa-del-flamenco')),
        ('Murillo Gardens', 'Shady gardens along the old Alcázar wall. Look for the huge ficus trees, with roots that '
                            'spread out like walls.', 'Jardines de Murillo Sevilla'),
        ('Parque de María Luisa', 'The city’s grandest park: long leafy avenues, tiled fountains and a pavilion on a duck '
                                  'pond.', 'Parque de María Luisa Sevilla'),
        ('Guadaluxe River Cruise', 'An hour on the Guadalquivir, past the Torre del Oro and Triana. Boats leave from the '
                                   'Muelle de Turismo, near the San Telmo bridge.', 'Guadaluxe Cruceros por el Guadalquivir Sevilla',
         ('Book a cruise', 'https://guadaluxe.com/en/')),
    ]),
]
TASTE_INTRO = ('As you might know, Caro’s quite the chef and Suri is quite the foodie. '
               'Press a plate or a glass to find out more about some of Andalusia’s most iconic tapas.')
# The dishes on the table under "Taste": name, words, drawing (from tools/venues/tapas.py, which also sets the table)
TAPAS = [
    ('Salmorejo', 'A thick, cold tomato soup topped with ham and egg.', 'salmorejo'),
    ('Espinacas con garbanzos', 'Spinach and chickpeas with cumin, and a good vegetarian tapa.', 'espinacas'),
    ('Jamón ibérico', 'Cured ham, sliced paper-thin. Try it with a glass of dry sherry.', 'jamon'),
    ('Croquetas', 'Crisp on the outside and creamy inside, often with little pieces of jamón.', 'croquetas'),
    ('Montadito de pringá', 'A small toasted roll filled with slow-cooked pork, chorizo and morcilla (blood sausage).', 'montadito'),
    ('Pescaíto frito', 'Small fish, lightly floured and fried.', 'pescaito'),
    ('Patatas bravas', 'Fried potatoes with a spicy red sauce and a drizzle of alioli (garlic mayo). Suri often buys the alioli by the bottle to bring home.', 'bravas'),
]
DRINK = ('Tinto de verano', 'Red wine and lemon soda over ice. Cheap, refreshing, and incredibly crushable. One of Caro’s favourites.')
# The walks on the Guide's map. Each switches on in the map's key: its way is shaded in along the streets (worked out by tools/guide/routes.py),
# the street names appear, and a card lists its stops.
# stops: (layer, name) from MAP_PLACES, in walking order; add a number when two places share a name (0 is the first in the list).
ROUTES = [
    dict(title='Caro’s Thrifting Route', layer='shops', favourites=['Mosaico Vintage'],
         words='Caro’s favourite shop on the route? Mosaico Vintage.', extra='browsing',
         stops=[('shops', 'Mosaico Vintage'), ('shops', 'Antro Vintage'), ('shops', 'El Jueves'), ('shops', 'Rómula Vintage'), ('shops', 'Nonna’s Vintage')]),
    dict(title='Suri’s Coffee Crawl', layer='cafes', favourites=['Moin Café'],
         words='Favourite café on the route? Moin Café, conveniently next to our wedding hotel. Suraj’s uncle Mamu Kumar recommends a cortado (extra hot).', extra='coffee',
         stops=[('cafes', 'Moin Café'), ('cafes', 'Calentería 1860'), ('cafes', 'Jester', 0), ('cafes', 'chök'), ('cafes', 'Syra Coffee')]),
    dict(title='Tapas Tasting', layer='restaurants', favourites=['La Casa del Tigre', 'La Bartola'],
         words='Our favourite restaurant in the city? La Casa del Tigre. Our favourite tapas stop? La Bartola. Try the croquetas de jamón, and maybe wash it down with a tinto de verano.', extra='tapas',
         stops=[('restaurants', 'La Casa del Tigre'), ('restaurants', 'La Bartola'), ('restaurants', 'Las Teresas'), ('restaurants', 'Bodega Santa Cruz'), ('restaurants', 'Hijo de E. Morales'),
                ('restaurants', 'Bodeguita Antonio Romero')]),
]
# The line drawing beside each one, from tools/venues/guide.py
GUIDE_DRAWINGS = {
    'Real Alcázar': 'alcazar', 'The Cathedral and La Giralda': 'giralda', 'Plaza de España': 'plaza', 'Las Setas': 'setas',
    'Flamenco Museum': 'flamenco', 'La Casa del Flamenco': 'tablao', 'Murillo Gardens': 'ficus', 'Parque de María Luisa': 'maria-luisa',
    'Guadaluxe River Cruise': 'cruise',
}


# ---------- Engagement Photos ----------
# By Ray Photography, March 2026: the eight the couple chose, in the order they are shown. The pictures are photos/engagement/<name>.webp
# (with smaller copies, -900 and -1200, for phones). First the opening picture, then two sets side by side, then the last one by itself.
# After a name: which part of the picture to keep in view when the screen is a different shape.
ENGAGEMENT = [[('3L8A4833', '50% 52%')],
              [('3L8A4515', '50% 50%'), ('3L8A4730', '61% 50%'), ('3L8A4486', '50% 50%')],
              [('3L8A4652', '50% 50%'), ('3L8A4892-2', '50% 60%'), ('3L8A4316', '50% 50%')],
              [('3L8A4689', '50% 50%')]]
