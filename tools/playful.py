# Playful layer for the talk pages: a guess card before a big number, one line asides on dotted
# words, memes the owner picked, and the TLDR as a trading card. Safe to rerun: it strips its own
# markers first. Run it after anything that rebuilds a talk page (gelastinta-work/talks17-19/make.py).
# Usage: python3 tools/playful.py [Talk-Name ...]   (no names = every talk in DATA)
# Asides, guess cards and meme captions are drafts in the owner's voice: OWNER TO CHECK.
import html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, 'src', 'pages')

# guess: anchor = start of the paragraph that gives the answer; the card goes just before it.
# asides: (exact words in the text, the aside). memes: (anchor of the paragraph it follows, blob, alt, caption, credit)
# Pictures the owner pulled from the web (28 Dec). (anchor of the paragraph, style, blob, alt, caption, credit)
# style 'pic' = full width figure after the paragraph, 'pol' = tilted polaroid floated beside the paragraph.
# Captions are drafts in the owner's voice and credits marked "to confirm" need checking: OWNER TO CHECK.
PICS = {
 'OrigamiRobot': [
  ('The clever part is the folding, not the magnets', 'polpx', 'bbf29642a669fc3f77c45f0abeeee1ad', 'Pixel art of the GelasTinta character behind his desk with a red paper crane and a creased sheet',
   'Paper with a memory', 'My GelasTinta character, in pixels.'),
  ('The robot starts from an origami gripper pattern', 'pic', '21e3a7b3ac98f0d6606215eb640368e7', 'Three white paper sheets folded into zigzag and diamond patterns on a dark table',
   'Fold a flat sheet the right way and it gains new shapes and new stiffness. The robot’s panels use the same trick, in plastic.', 'Source to confirm.'),
  ('Instead of chasing a uniform field, the team built a rig', 'pic', '8a51ab75d1d144754c5f2d398a739e7f', 'Iron filings lined up in curved lines around the two poles of a bar magnet',
   'Iron filings tracing the field of a bar magnet. Near the poles the lines bunch up, and that uneven pull is exactly what the rig puts to work.', 'Black and Davis, Practical Physics (1913), public domain, to confirm.')],
 'LearningBrain': [
  ('Every time you learn something, your brain is supposed to rebuild', 'pic', '0fc73ba4d60d2156ee6fed84dbd0464c', 'A hand drawn ink picture of neurons with cell bodies and long branching fibres',
   'Neurons drawn by hand more than a century ago. Cell bodies and branches, the same two parts this paper tries to measure.', 'Drawing by Santiago Ramón y Cajal, public domain.'),
  ('The trouble is that the standard MRI measure', 'polpx', '347f770cbf9c59d4556f82e913f9129b', 'Pixel art of the GelasTinta character at an upright piano with notes floating up',
   'Same keys, again and again', 'My GelasTinta character, in pixels.'),
  ('Diffusion MRI does not photograph cells', 'pic', 'e98495d26db9ed073b97eb498cb9dcaf', 'A white Siemens MRI scanner with its patient table in a clinic room',
   'A clinical MRI scanner. The study used the Connectome scanner, a research machine with far stronger gradients, but the bore and the table look much the same.', 'Siemens Magnetom Spectra. Source to confirm.')],
 'SkinEffect': [
  ('The skin effect is the oddest of those things', 'pol', '96a282f52334c32cb2688e4926b6f6be', 'Cross section of a litz wire, seven bundles of many thin copper strands',
   'Not that skin effect', 'Litz wire diagram. Source to confirm.'),
  ('Each step is built from ordinary optics', 'pic', 'd3136281c621d22f51f5939b797c1bfe', 'A black optical table covered in mirrors, lenses and mounts with green laser beams bouncing between them',
   'An optical table of the kind these experiments live on. Every mirror and plate is bolted to a heavy table that soaks up vibration.', 'Image: Thorlabs. Source to confirm.'),
  ('A flow that heads one way no matter where it starts is useful', 'pic', '579a4f348ba4afc223e26bedbb3fd77f', 'A bundle of glowing optical fibres fanning out against black',
   'Light already does a lot of our heavy lifting, down fibres like these. A one way street for it that survives noise is what this paper is about.', 'Image: AFL.')],
 'Voyager': [
  ('Of all the numbers in this story', 'polpx', 'ff01a47c8e3262f33bf89937091517bd', 'Pixel art of the GelasTinta character waving from a terracotta roof at night at a tiny Voyager under a crescent moon',
   'Selamat malam, Voyager', 'My GelasTinta character, in pixels.'),
  ('Voyager 1 launched from Cape Canaveral on 5 September 1977', 'polpx', '0d8dc882cb998501df43da81b2cdad2f', 'Pixel art of the GelasTinta character on the grass at dusk watching a rocket climb from its tower',
   'Lift off, 1977', 'My GelasTinta character, in pixels.'),
  ('Every word goes through NASA’s Deep Space Network', 'pic', '3dfb65d97754e46faccbbb1225e1a646', 'A huge white radio dish on a steel frame in front of forested hills',
   'A big radio dish. The Deep Space Network’s largest are 70 metres across, and they need every square metre to hear a spacecraft more than 25 billion km away.', 'Source to confirm.'),
  ('Both Voyagers carry a 12 inch, gold plated copper record', 'pic', '9c7d10701611fc9c8e991db195d3c970', 'The Golden Record’s gold cover etched with diagrams, beside the gold disc itself',
   'The Golden Record. On the left, the cover, with instructions drawn in pictures. On the right, the disc, The Sounds of Earth.', 'NASA/JPL.')],
 'Riemann': [
  ('Two months ago I called Talk 09', 'polpx', '693b58a1c166c32ecc9fefb28f56df45', 'Pixel art of the GelasTinta character thinking beside a laptop with a green tick and a paper stack that runs off the top',
   'Checked, not yet understood', 'My GelasTinta character, in pixels.'),
  ('The problem is the Riemann Hypothesis, a guess about prime numbers', 'pol', '014d0764964e73d0581ec58918c7f187', 'A handwritten page in German, the first page of Riemann’s 1859 paper',
   'Where it all started', 'Riemann’s 1859 paper, in his own hand. Public domain.'),
  ('Riemann worked out the first few of these zeros', 'pic', '0c281d58c0cdc854e179349a7a604601', 'A plot of the real part in red and the imaginary part in blue of zeta on the critical line, from minus 30 to 30',
   'Zeta walking up the critical line. Red is the real part, blue the imaginary part. Where both hit zero at the same height there is a zero, the first at about 14.13.', 'Plot of ζ(½ + ix). Source to confirm.'),
  ('The Clay Mathematics Institute offers $1 million for each of its seven', 'pic', 'd0fcffebccd024ddd7a94c91261bd0aa', 'A table of the seven Millennium Prize Problems with Clay’s label and this week’s claims for each',
   'Where the seven Millennium Prize Problems stood on 22 November. Two claims in one week.', 'Chart: FourWeekMBA.')],
 'Roadster': [
  ('I went into this expecting to write a debunking', 'polpx', '1851b3e8d586b160bf5b08a1510a78eb', 'Pixel art of the GelasTinta character with a lightbulb moment as a toy car leaves a ramp',
   'Came to debunk, left impressed', 'My GelasTinta character, in pixels.'),
  ('It was real. The more interesting question is how', 'polpx', 'f9448b2f6a9aba553fa0fc5ddf034045', 'Pixel art of the GelasTinta character in a suit driving a red roadster through space above Earth',
   'The last Roadster that flew had a rocket', 'My GelasTinta character, in pixels.'),
  ('The Roadster was first shown in 2017', 'pic', 'ef51d511e25c05f1b821185cbd1931e8', 'Elon Musk on stage beside a red Tesla Roadster under spotlights',
   'The 2017 reveal, and the 1.9 second promise that took eight more years to arrive.', 'Photo: Tesla.'),
  ('My dynamics course has a lecture on exactly this', 'pol', '405cdd2cd2a789589e5ee33bff267717', 'A flying DeLorean hovering at night with Marty standing on the bonnet and Doc at the wheel',
   'The original flying car pitch', 'Back to the Future Part II (1989), © Universal Pictures.'),
  ('None of the parts are new. Cold gas thrusters', 'pic', '3e4c010aac7db8b3429125aa55ea5949', 'Two jets of gas firing sideways from the top of a black rocket booster against a blue sky',
   'Gas thrusters puffing sideways on a SpaceX booster to turn it. The same idea as the Roadster’s Thrust version, at rocket scale.', 'SpaceX.')],
 'Crowds': [
  ('Most of us have stood in a crowd', 'polpx', '9a768f432dac1512386189ac2c395c57', 'Pixel art of the GelasTinta character squeezed into a swaying crowd of white shirts and red scarves, thinking 18 seconds',
   'Counting to 18', 'My GelasTinta character, in pixels.'),
  ('Every year on 6 July, just before noon', 'pic', '9c40812929b42824af9174948594d858', 'A packed square of people in white with red scarves held up high, confetti and a giant yellow ball in the air',
   'The Chupinazo in Pamplona at noon. Red scarves up, confetti in the air, and about five thousand people in a square only about 50 by 20 metres.', 'Source to confirm.'),
  ('A team of physicists from Lyon and Pamplona', 'polpx', '8c9c4d71b2891c979f83e5aea5b5fb29', 'Pixel art of the GelasTinta character thinking beside a big mug with a milk swirl and rising steam',
   'Nobody thinks about the molecules', 'My GelasTinta character, in pixels.'),
  ('Most crowd models you will meet', 'pol', 'c715b38dcd29bb7b8220c184e4e14909', 'A huge flock of starlings making a wave shaped cloud against an orange sunset',
   'No leader here either', 'Starling murmuration. Source to confirm.'),
  ('Crowd crushes keep happening, and they rarely look dramatic', 'pic', '1c5af2d94dcccd18ee588b6f62f0e50a', 'A dense, cheerful crowd dancing in a street in front of a domed city hall',
   'A packed street festival in San Francisco. From inside, a dense crowd mostly feels fine, which is why a warning sign you can read from above matters.', '© David Yu Photography. Event to confirm.')],
 'WaveCollapse': [
  ('I came to this paper as someone who makes', 'polpx', '7304770207ae5969afdd671c8656faf7', 'Pixel art of the GelasTinta character at his monitor while a pixel farm fills in from grey fog',
   'Could it plant my fields?', 'My GelasTinta character, in pixels.'),
  ('In September 2016 a game developer called Maxim Gumin', 'pic', '8eb9df80624cc599f3dc91be19ccf8ba', 'An animation where a tiny pixel art sample of green vines and yellow flowers grows into a bigger garden in the same style',
   'Gumin’s own demo. A tiny sample of vines and flowers, windows of 3 by 3 pixels, and a much bigger garden grown from it.', 'Maxim Gumin, WaveFunctionCollapse on GitHub.'),
  ('Oskar Stålberg, a technical artist, pushed it furthest', 'pic', 'b6fe5e22d26032c7c7760a9119e84e47', 'A colourful island town of red, yellow and blue houses with orange roofs, stairs and arches over teal water',
   'Townscaper, Stålberg’s town builder. You click on the water, and rules about which pieces may sit next to which decide the houses, stairs and arches.', 'Townscaper, © Oskar Stålberg and Raw Fury.'),
  ('That is the paper’s main finding. The strength of WFC', 'polpx', 'd2864960c28d81c52dd5a591fe592d9e', 'Pixel art of the GelasTinta character thinking over a newspaper Sudoku with a pencil',
   'Pencil marks, the original propagation', 'My GelasTinta character, in pixels.'),
  ('Even the name has a sensible reading in the new language', 'pic', '480538414b77a599063af4d41d987cc6', 'Schrödinger’s cat drawn twice, once alive and once lying down, beside a broken poison flask and a radioactive trigger',
   'Schrödinger’s cat, alive and not until someone looks. A WFC cell is the same joke with tiles, every pattern at once until it collapses to one.', 'Schrödinger’s cat diagram by Dhatfield, Wikimedia Commons, CC BY SA 3.0, to confirm.')],
 'EdibleBattery': [
  ('It sounds like a party trick, and in a way it is', 'grid', [('c5e38e5a5194b003582a61fed9c46d98', 'A botanical drawing of the caper plant with its white flower and buds', 'Capers'),
                                                               ('65b9a8268eb479fec056815dfc8936b0', 'A sheet of gold leaf being lifted with a bamboo tool', 'Gold leaf'),
                                                               ('98f871a6b07c1514fef02e57edd2b74a', 'Sheets of dried nori seaweed', 'Nori'),
                                                               ('75aef178d3a5a1cb3a8424fcea02ac6c', 'A small glass vial of bright yellow powder', 'Riboflavin')],
   'Shopping list', 'Four of the nine ingredients. Capers are where the quercetin comes from, and the yellow powder is vitamin B2.', 'Caper plate from Thomé, Flora von Deutschland (1885), public domain. Others: sources to confirm.'),
  ('Looking inside the gut today usually means a gastroscopy', 'pol', 'e30ebaca60464cc73636546c2218dbb8', 'A round, blurry reddish view of the inside of a gut, taken by a capsule camera',
   'The view from a swallowed camera', 'Capsule endoscopy frame. Source to confirm.'),
  ('So researchers have been building edible electronics instead', 'pol', '69e628207cd47d18611840ebc6cc685a', 'A warning label: ingestion hazard, this product contains a button cell or coin battery, keep out of reach of children',
   'On every coin cell, for a reason', 'Warning label. Source to confirm.'),
  ('In 1959 Feynman gave a talk called', 'polpx', 'ab916556e4a305cc1f67c4b2104d2344', 'Pixel art of the GelasTinta character in a lab coat beside a chalkboard that reads plenty of room at the bottom, 1959',
   'Plenty of room at the bottom', 'My GelasTinta character, in pixels.')],
}

DATA = {
 'CacioPepe': dict(
  guess=('The lab heated each sample slowly', 'How long did the lab take to heat each sample from 50 to 95 °C?', ['4 minutes', '40 minutes', '4 hours'], 1,
         'About 40 minutes, so the clumps had time to settle. Your pan does it in about one.'),
  asides=[('about 40 minutes from 50 to 95 °C', 'No nonna in history has heated a sauce for 40 minutes on purpose.'),
          ('trisodium citrate', 'Also known as E 331, and the reason processed cheese melts so politely.')]),
 'Salmon': dict(
  guess=('These fish are tagged and monitored', 'By the end, how much farther from the release site did the benzoylecgonine fish get than untreated fish?', ['About 120 m', 'About 1.2 km', 'About 12.3 km'], 2,
         'As much as 12.3 km. That is a lot of wandering for a fish the size of a sandwich.'),
  asides=[('benzoylecgonine', 'Try saying it three times fast. The fish never had to.'),
          ('coconut oil', 'Dosed in coconut oil. The salmon were more wellness than they knew.')]),
 'Necro': dict(
  guess=('The necrobotic gripper can lift objects', 'How much can the spider gripper lift, compared with its own weight?', ['A tenth of it', 'About 1.3 times', 'Ten times'], 1,
         'About 1.3 times its own weight, for around 700 grabs.'),
  asides=[('superglue', 'Every engineering problem ends with superglue eventually. Even necromancy.'),
          ('700 actuation cycles', 'Then it retires, which seems fair for a spider that already died once.')]),
 'ProjectHailMary': dict(
  guess=('Science fiction usually hand waves gravity', 'How fast would the Hail Mary have to spin to give Rocky his home gravity?', ['1.5 rpm', '4.9 rpm', '49 rpm'], 1,
         'About 4.9 rpm, for Erid’s 20.48 m/s². Grace would weigh twice as much.'),
  asides=[('29 times Earth’s air pressure', 'Rocky would find a pressure cooker relaxing.'),
          ('Zylon', 'A real fibre, one of the strongest for its weight that people have ever made.')]),
 'DreamPuzzles': dict(
  guess=('Yes, more often than you might expect', 'Of the 20 sleepers, how many dreamt about at least one unsolved puzzle?', ['3', '8', '15'], 2,
         'Fifteen of the twenty. Homework follows you everywhere.'),
  asides=[('Waking Life', 'The other dream film. Fewer spinning tops, more talking.'),
          ('targeted memory reactivation', 'A radio left on quietly all night, playing only the songs you need.')]),
 'ModularLegs': dict(
  guess=('They also learned tricks', 'On command, the five module quadruped jumps and spins in midair. How far does it turn?', ['6°', '66°', '666°'], 1,
         '66°, then it lands and walks on. Very cat like.'),
  asides=[('37 cm into the air', 'A single leg doing hopscotch by itself. Very literal.'),
          ('435 distinct ways', 'Two 2 by 4 Lego bricks join in 24 ways. These legs win easily.')]),
 'HairClipFish': dict(
  guess=('Out in a lake, running at 3 tail beats', 'How fast did the untethered clip fish swim in the lake?', ['0.5 body lengths a second', '2 body lengths a second', '10 body lengths a second'], 1,
         '2.03 body lengths a second, 43.6 cm/s, on a hair clip.'),
  asides=[('PETG', 'The same plastic a lot of us 3D print phone stands from.'),
          ('554 cm in 12.7 seconds', 'Not Olympic pace, but it has no arms and it never trained.')]),
 'OrigamiRobot': dict(
  guess=('It is a great demo, and the numbers underneath', 'How often did a single motion mode work as planned?', ['About half the time', 'More than 90% of the time', 'Every single time'], 1,
         'Mostly more than 90% of the time. Switching between modes was the shaky part.'),
  asides=[('0.81 g', 'About as heavy as a single paper clip.'),
          ('live silkworm', 'Caught, carried and let go unharmed. Five stars from the silkworm.')],
  memes=[('Most robots I know have one personality', '2c833feca3a887d5f8e9f340560ef46b', 'Optimus Prime at sunset with the caption like us, there’s more to them than meets the eye',
          'One fold, two stable shapes, eight ways to move. Under a gram.', 'Still from Transformers, © Paramount.')]),
 'NavierStokes': dict(
  guess=('Here is the whole idea in one line of school maths', 'Start y at 1 and let it grow at a rate equal to its own square. When does it reach infinity?', ['At t = 1', 'At t = 100', 'Never'], 0,
         'At t = 1, because y = 1/(1 − t). Squared growth does not just get big, it runs out of time.'),
  asides=[('roughly 10,000 of them at once', 'Ten thousand agents. Imagine the group chat.'),
          ('Think of a figure skater', 'The one piece of physics everyone learns from the Winter Olympics.')]),
 'FlyConnectome': dict(
  guess=('Some findings simply come from finally having', 'What share of the fly’s brain cells start and end inside the brain?', ['15%', '50%', '85%'], 2,
         '85%. Most of the brain is busy talking to itself.'),
  asides=[('40 nanometres thick', 'About two thousand times thinner than a human hair.'),
          ('proboscis', 'The fly’s drinking straw, which it also tastes with.')]),
 'Cyberpunk': dict(
  guess=('Real research works almost entirely in the other direction', 'In the PRIMA retinal chip trial, what share of patients got a clinically meaningful gain in sight?', ['About 8%', 'About 40%', 'About 80%'], 2,
         'About 80% of 38 patients. You will find it on the timeline below.'),
  asides=[('restorative', 'Fix first, upgrade later. Sorry, Night City.'),
          ('about 80 ms faster', 'Roughly five wingbeats of a hummingbird.')]),
 'LearningBrain': dict(
  guess=('So this paper runs the same learning experiment again', 'How many key presses did each volunteer make in the scanner?', ['60', '900', '9,000'], 1,
         '15 blocks of 60 presses, so 900 in one sitting.'),
  asides=[('jiggle about randomly', 'Brownian motion, the same jiggle Einstein used in 1905 to argue that atoms are real.'),
          ('2 mm voxel', 'A pixel with depth, like a tiny sugar cube of brain.')]),
 'SkinEffect': dict(
  guess=('Their test bed is a photonic quantum walk', 'In this experiment, what plays the coin in the coin toss game?', ['A real coin and a robot', 'The photon’s polarisation', 'The photon’s colour'], 1,
         'The photon’s polarisation, horizontal or vertical. A coin that refuses to land.'),
  asides=[('BBO', 'Beta barium borate. Every optics lab talks about its crystal like a pet.'),
          ('Picture a coin toss game', 'Heads or tails, except the coin is quantum and keeps both.')]),
 'Voyager': dict(
  guess=('A light day is a distance, not a time', 'Driving nonstop at 100 km/h, how long would one light day take?', ['About 3 years', 'About 300 years', 'About 30,000 years'], 2,
         'About 30,000 years. Bring snacks.'),
  asides=[('Titan IIIE Centaur', 'Only seven ever flew, and two of them launched the Voyagers.'),
          ('13 metre boom', 'Longer than a London double decker bus.')]),
 'Riemann': dict(
  guess=('Normally a proof is a paper that other experts read', 'How long had Alpöge’s written version grown before he decided not to post it?', ['250 pages', '25,000 pages', '250,000 pages'], 2,
         'Past 250,000 pages. Printed double sided, a stack about 12 metres tall.'),
  asides=[('250,000 pages', 'Printed double sided, a stack about 12 metres tall.'),
          ('175,187 modules', 'Every one compiled first time round. Programmers, take a moment.')],
  memes=[('Normally a proof is a paper that other experts read', '9a1db4a62527f3100a7b5b03519c7d93', 'SpongeBob in an armchair, getting up to leave, with the caption ight imma head out',
          'Me, reaching page three of the 250,000.', 'Still from SpongeBob SquarePants, © Nickelodeon.'),
         ('On 21 November the Lean Focused Research Organization', 'f44a0e366448dedf2e9f3d8796eb5322', 'Todd Howard on stage with the caption it just works',
          'Lean, after 175,187 modules compile and still nobody can say why the proof is true.', 'Todd Howard at E3 2015, © Bethesda.')]),
 'Roadster': dict(
  guess=('The 0.81 second run is a nice check', 'Going 0 to 60 mph in 0.81 seconds means an average of how many times gravity?', ['About 1 g', 'About 3.4 g', 'About 10 g'], 1,
         'About 3.4 g, far more than tyres can grip on their own.'),
  asides=[('10,000 psi', 'About 300 times the pressure in a car tyre.'),
          ('Chaparral 2J', 'Nicknamed the sucker car and banned after one season, the highest compliment in motorsport.')],
  memes=[('Put a nozzle near each corner, pointing down', '94c6b96a6144aabe7ae15faa35dfb5a5', 'Marty, Jennifer and Doc in the DeLorean, Doc saying roads?', 'Where we’re going, we need 10,000 psi.', 'Still from Back to the Future (1985), © Universal Pictures.'),
         ('Two live demos carried the night', '7bf56df1b1f32249aa96b6a5f6b4e42b', 'A baby next to a pint of beer with the caption hold my beer, I got this',
          'Tesla, when someone says a car can’t drive on the ceiling.', 'A long running internet photo.'),
         ('The 0.81 second run is a nice check', '934a608b53890597de1193519fd7bbbc', 'Lightning McQueen with the caption Speed. I am... speed?',
          'The Roadster at 3.4 g, when the tyres can only grip about 1 g.', 'Still from Pixar’s Cars, © Disney and Pixar.')]),
 'Crowds': dict(
  guess=('A loop has a handedness', 'Most people are right handed. So which way does the crowd go round?', ['Clockwise', 'Anticlockwise', 'Both, equally often'], 2,
         'Both, equally often over a few minutes. Each patch picks a way, like a pencil falling off its tip.'),
  asides=[('red handkerchiefs', 'The pañuelo rojo, tied on the moment the rocket goes up.'),
          ('just four of their own frames', 'Four pictures. Most of us need more tries than that to learn a new phone.')],
  memes=[('Two other results here surprised me', '38f05b0c9c90b71c9f067002dd129765', 'Four grinning cartoon villains standing shoulder to shoulder',
          'Hundreds of strangers past ρ*, all pointing the same way with nobody leading.', 'Still from the 1967 Spider-Man cartoon, © Marvel.')]),
 'WaveCollapse': dict(
  guess=('Run it a few times and you will see', 'On the maze, how many of the 960 cells does WFC actually have to choose?', ['About 30', 'About 280', 'All 960'], 1,
         'About 280. Propagation fills in the other two thirds for free.'),
  asides=[('PICO-8', 'A pretend games console with a 128 by 128 screen. Tiny, and very loved.'),
          ('Clingo', 'Part of the Potassco toolkit from Potsdam, and the best name in this whole review.')],
  memes=[('The last experiment adds one rule', '0b5da848e3063af210b57f54c1e6d91e', 'A soldier in a bush hat with the caption mission failed, we’ll get em next time',
          'WFC on the Skyline, after dead end number two hundred, starting from scratch again.', 'Call of Duty: Modern Warfare (2019), © Activision.')]),
 'EdibleBattery': dict(
  guess=('It is worth putting a number on how modest', 'One cell holds about 23 millijoules. That could lift an apple by how much?', ['2.4 cm', '2.4 m', '24 m'], 0,
         'About 2.4 centimetres. A modest apple, a modest battery.'),
  asides=[('capers', 'The only battery in the world that pairs well with smoked salmon.'),
          ('nori', 'The seaweed from your sushi, doing a second job.')],
  memes=[('The claim is that the authors built the first edible rechargeable battery', '060cfd7b01fe0dfe805b78f9e6f0fa1c', 'An anime man with glasses pointing at a butterfly with the caption is this a pigeon?', 'Me, holding a beeswax wrapped battery. Is this a snack?', 'Still from The Brave Fighter of Sun Fighbird (1990), © Sunrise.'),
         ('Happy Christmas. Here is a battery', '2a1a8ec2520cb51e873dc9e92fe99936', 'Two buttons, red and blue, and a grinning man in a red flight suit hitting one of them',
          'Red button, eat the battery. Blue button, charge my phone with it. Spoiler, one cell gives 0.65 volts.', 'Two buttons meme, with a still from Sonic the Hedgehog (2020), © Paramount.'),
         ('One cell gives 0.65 volts, not enough for an LED', 'ff4a11ffd3cdda4d6104b2accc202d9b', 'A smiling farmer in a field with the caption it ain’t much but it’s honest work',
          'Two edible cells and one small red LED.', 'A long running internet photo.')]),
}

CSS = r'''/* pf:start · playful layer (tools/playful.py) */
.pf-guess{border:2px solid #10131C;background:#FBF9F6;padding:18px 20px;margin:28px 0;box-shadow:6px 6px 0 var(--wada-fill,#2B44C8)}
.pf-q{margin:0 0 14px;font-size:19px;line-height:1.45;font-weight:600}
.pf-tag{display:inline-block;font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:12px;letter-spacing:.14em;text-transform:uppercase;background:#10131C;color:#FBF9F6;padding:3px 8px;margin:0 10px 6px 0;vertical-align:2px}
.pf-opts{display:flex;flex-wrap:wrap;gap:10px}
.pf-opts button{font:inherit;font-size:16px;padding:9px 16px;border:2px solid #10131C;background:#FFFFFF;color:#10131C;cursor:pointer;border-radius:999px;transition:transform .15s,background .2s}
.pf-opts button:hover{transform:translateY(-2px)}
.pf-guess.done .pf-opts button{cursor:default;transform:none;opacity:.55}
.pf-guess.done .pf-opts button.right{opacity:1;background:var(--wada-fill,#2B44C8);color:var(--pf-on,#10131C)}
.pf-guess.done .pf-opts button.wrong{opacity:1;text-decoration:line-through}
.pf-reveal{display:none;margin:14px 0 0;font-size:17px;line-height:1.55}
.pf-guess.done .pf-reveal{display:block;animation:pfIn .35s ease-out}
@keyframes pfIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.pf-aside{text-decoration:underline dotted;text-decoration-color:var(--wada-fill,#2B44C8);text-decoration-thickness:2px;text-underline-offset:4px;cursor:help;position:relative;outline:none}
.pf-aside::after{content:attr(data-aside);position:absolute;left:50%;bottom:calc(100% + 10px);transform:translate(-50%,4px);width:max-content;max-width:280px;background:#10131C;color:#FBF9F6;font-size:14px;line-height:1.45;font-style:normal;font-weight:400;padding:9px 12px;border-radius:8px;box-shadow:4px 4px 0 var(--wada-fill,#2B44C8);opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;z-index:30;white-space:normal;text-align:left}
.pf-aside:hover::after,.pf-aside:focus::after,.pf-aside.on::after{opacity:1;transform:translate(-50%,0)}
.pf-pic{margin:30px 0 34px;padding:0}
.pf-pic img{display:block;width:100%;height:auto;border:1px solid #111314;background:#fff}
.pf-pic figcaption{margin-top:12px;font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:12px;line-height:1.55;letter-spacing:.06em;text-transform:uppercase}
.pf-pic figcaption span{opacity:.6}
.pf-grid{border:1px solid #111314;background:#FBF9F6;padding:16px 16px 14px;transform:rotate(-.4deg)}
.pf-gtitle{margin:0 0 12px!important;font-family:'Titillium Web',system-ui,sans-serif;font-weight:800;font-size:18px;color:#111314}
.pf-gcells{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.pf-gcell img{width:100%;aspect-ratio:1;object-fit:cover;border:1px solid #111314;background:#fff}
.pf-gcell span{display:block;margin-top:6px;font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:11px;letter-spacing:.08em;text-transform:uppercase;text-align:center;color:#111314}
.pf-grid figcaption{color:#111314}
.pf-pol{float:right;clear:right;width:min(42%,250px);margin:6px -8px 18px 28px;padding:10px 10px 12px;background:#FFFFFF;border:1px solid #111314;box-shadow:6px 6px 0 rgba(16,19,28,.18);transform:rotate(2deg);transition:transform .25s}
.talk-nav,.pf-meme,.pf-pic,.pf-guess{clear:both}
.pf-pol:nth-of-type(even){transform:rotate(-2deg)}
.pf-pol:hover{transform:rotate(0) scale(1.03)}
.pf-pol img{display:block;width:100%;height:auto;border:1px solid rgba(16,19,28,.25)}
.pf-px img{image-rendering:crisp-edges;image-rendering:pixelated}
.pf-pol figcaption{padding-top:10px;text-align:center;color:#111314}
.pf-pol figcaption b{display:block;font-family:'Titillium Web',system-ui,sans-serif;font-weight:700;font-size:16px;line-height:1.25}
.pf-pol figcaption span{display:block;margin-top:4px;font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:10px;letter-spacing:.04em;opacity:.65}
.pf-meme{display:grid;grid-template-columns:minmax(0,240px) minmax(0,1fr);gap:22px;align-items:center;border:1px solid #111314;background:#FBF9F6;padding:16px;margin:24px 0;transform:rotate(-.6deg)}
.pf-meme:nth-of-type(even){transform:rotate(.6deg)}
.pf-meme img{width:100%;height:auto;border:1px solid #111314;display:block}
.pf-meme p{margin:0;font-size:17px;line-height:1.6}
.pf-meme .meta{display:block;font-size:11px;opacity:.8;margin-top:6px}
.pf-card{position:relative;max-width:560px;margin:26px auto 8px;padding:14px;border-radius:20px;background:linear-gradient(150deg,var(--wada-fill,#2B44C8),var(--wada-ink,#10131C));box-shadow:0 18px 40px rgba(16,19,28,.28);transform:rotate(-1.4deg);transition:transform .45s cubic-bezier(.16,1,.3,1)}
.pf-card:hover{transform:rotate(0) translateY(-4px)}
.pf-card::before,.pf-card::after{content:"";position:absolute;width:120px;height:28px;background:rgba(244,236,214,.88);box-shadow:0 1px 3px rgba(0,0,0,.15);z-index:2}
.pf-card::before{top:-13px;left:-18px;transform:rotate(-28deg)}
.pf-card::after{bottom:-12px;right:-20px;transform:rotate(-24deg)}
.pf-in{background:#FBF9F6;border:2px solid #10131C;border-radius:12px;padding:14px 18px 16px;color:#10131C}
.pf-top{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.pf-name{font-family:'Titillium Web',system-ui,sans-serif;font-weight:800;font-size:22px;line-height:1.15}
.pf-hp{font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:13px;letter-spacing:.1em;white-space:nowrap}
.pf-hp b{font-size:20px;color:var(--wada-ink,#10131C)}
.pf-art{position:relative;aspect-ratio:16/9;margin:10px 0 12px;border:2px solid #10131C;background:#10131C var(--pf-img) center/cover;overflow:hidden}
.pf-art::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,transparent 30%,rgba(255,255,255,.45) 45%,rgba(255,220,250,.25) 52%,transparent 65%);transform:translateX(-120%);transition:transform .9s ease}
.pf-card:hover .pf-art::after{transform:translateX(120%)}
.pf-badge{position:absolute;left:8px;top:8px;font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:12px;letter-spacing:.12em;background:#FBF9F6;color:#10131C;border:2px solid #10131C;padding:2px 8px;z-index:1}
.pf-in > p[style*="italic"]{font-size:17px !important;margin:0 0 8px;padding:6px 10px;border-left:4px solid var(--wada-fill,#2B44C8);background:rgba(16,19,28,.04)}
.pf-in .steps{margin-top:10px !important}
.pf-in .steps li{font-size:15px;line-height:1.5}
.pf-foot{display:flex;justify-content:space-between;gap:10px;margin-top:12px;padding-top:10px;border-top:1px dashed rgba(16,19,28,.4);font-family:'Ubuntu Mono',ui-monospace,monospace;font-size:12px;letter-spacing:.08em}
.pf-foot span:last-child{color:var(--wada-ink,#10131C);letter-spacing:.2em}
html[data-theme="dark"] .pf-card,html[data-theme="dark"] .pf-meme,html[data-theme="dark"] .pf-guess,html[data-theme="dark"] .pf-pol,html[data-theme="dark"] .pf-grid{filter:invert(1) hue-rotate(180deg)}
html[data-theme="dark"] .pf-card img,html[data-theme="dark"] .pf-meme img,html[data-theme="dark"] .pf-pol img,html[data-theme="dark"] .pf-grid img{filter:none}
@media (max-width:640px){
.pf-meme{grid-template-columns:minmax(0,1fr);transform:none!important}
.pf-pol{float:none;width:min(78%,280px);margin:22px auto 26px}
.pf-gcells{grid-template-columns:repeat(2,minmax(0,1fr))}
.pf-q{font-size:17px}
.pf-card{transform:rotate(-.8deg);padding:10px}
.pf-card::before,.pf-card::after{width:80px;height:22px}
.pf-name{font-size:19px}
.pf-aside::after{display:none}
}
.pf-toast{position:fixed;left:12px;right:12px;bottom:18px;z-index:9999;background:#10131C;color:#FBF9F6;font-size:15px;line-height:1.45;padding:12px 14px;border-radius:10px;box-shadow:4px 4px 0 var(--wada-fill,#2B44C8);opacity:0;transform:translateY(8px);transition:opacity .2s,transform .2s;pointer-events:none}
.pf-toast.on{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.pf-card,.pf-card:hover,.pf-meme,.pf-pol,.pf-pol:hover{transform:none}.pf-art::after{display:none}.pf-guess.done .pf-reveal{animation:none}}
/* pf:end */
'''

JS = r'''  // pf:start · playful layer: guess cards and asides (tools/playful.py)
  pfInit() {
    if (this.pfOff) return;
    // hero clips: start muted on loop, or hold still for readers who turn motion off
    const still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    document.querySelectorAll('video.cp-hero-bg').forEach((v) => { v.muted = true; v.loop = true; v.playsInline = true; if (still) v.pause(); else { const p = v.play(); if (p && p.catch) p.catch(() => {}); } });
    // figures with Play and Replay buttons play by themselves and loop, until the reader takes over
    const figOf = (el) => el.closest('.viz') || el.closest('figure') || el.closest('[data-gd]');
    const isPlay = (b) => /^\s*▶\s*Play\s*$/.test(b.textContent);
    const isGo = (b) => isPlay(b) || /^\s*↺?\s*(Replay|Start again)\s*$/.test(b.textContent);
    const tick = () => {
      if (still || document.visibilityState !== 'visible') return;
      const h = window.innerHeight || 800, now = Date.now(), figs = new Set();
      document.querySelectorAll('button').forEach((b) => { if (b.offsetParent && isGo(b)) { const f = figOf(b); if (f) figs.add(f); } });
      figs.forEach((f) => {
        if (f.__pfHeld) return;
        const bs = Array.from(f.querySelectorAll('button')).filter((x) => x.offsetParent);
        const race = f.querySelector('[data-cp-race]');
        if (bs.some((x) => /‖\s*Pause/.test(x.textContent)) || (race && race.__cp && race.__cp.raf)) { f.__pfStop = 0; return; }
        const r = f.getBoundingClientRect();
        if (!(r.height && r.top < h * 0.75 && r.bottom > h * 0.25)) { f.__pfStop = 0; return; }
        if (!f.__pfStop) { f.__pfStop = now; return; }
        if (now - f.__pfStop < (f.__pfRan ? 3000 : 900)) return;
        const go = bs.find((x) => /Replay/.test(x.textContent)) || bs.find(isPlay) || bs.find(isGo);
        f.__pfStop = 0; f.__pfRan = true;
        if (go) go.click();
      });
    };
    this.pfAutoT = setInterval(tick, 700);
    const on = (e) => {
      const t = e.target && e.target.closest ? e.target : null;
      if (!t) return;
      if (e.isTrusted) {
        const f = figOf(t), c = t.closest('button, input, select, [role="button"], [data-mx-s], [data-bd-s], [tabindex]');
        if (f && c) f.__pfHeld = !(c.tagName === 'BUTTON' && isGo(c));
      }
      const b = t.closest('[data-pf-opt]');
      if (b) {
        const card = b.closest('[data-pf-guess]');
        if (!card || card.classList.contains('done')) return;
        const a = card.getAttribute('data-a');
        card.querySelectorAll('[data-pf-opt]').forEach((x) => {
          if (x.getAttribute('data-pf-opt') === a) x.classList.add('right');
          else if (x === b) x.classList.add('wrong');
          x.setAttribute('aria-disabled', 'true');
        });
        const r = card.querySelector('.pf-reveal');
        if (r) r.firstChild.textContent = b.getAttribute('data-pf-opt') === a ? 'Spot on. ' : 'Not quite. ';
        card.classList.add('done');
        return;
      }
      const s = t.closest('.pf-aside');
      document.querySelectorAll('.pf-aside.on').forEach((x) => { if (x !== s) x.classList.remove('on'); });
      if (s) s.classList.toggle('on');
      // phones: show the aside as a toast on the page itself, clear of the scroll cards
      if (window.matchMedia('(max-width: 640px)').matches) {
        let tt = document.querySelector('.pf-toast');
        if (!tt) { tt = document.createElement('div'); tt.className = 'pf-toast'; tt.setAttribute('role', 'status'); document.body.appendChild(tt); }
        clearTimeout(this.pfT);
        if (s && s.classList.contains('on')) {
          tt.textContent = s.getAttribute('data-aside');
          tt.style.setProperty('--wada-fill', getComputedStyle(s).getPropertyValue('--wada-fill'));
          tt.classList.add('on');
          this.pfT = setTimeout(() => { tt.classList.remove('on'); s.classList.remove('on'); }, 5000);
        } else tt.classList.remove('on');
      }
    };
    document.addEventListener('click', on, true);
    this.pfOff = () => { document.removeEventListener('click', on, true); clearTimeout(this.pfT); clearInterval(this.pfAutoT); const tt = document.querySelector('.pf-toast'); if (tt) tt.remove(); this.pfOff = null; };
  }
  // pf:end
'''

def esc(x): return html.escape(x, quote=True)
def lum(h):
    h = h.lstrip('#'); r, g, b = (int(h[i:i+2], 16)/255 for i in (0, 2, 4))
    f = lambda c: c/12.92 if c <= .03928 else ((c+.055)/1.055)**2.4
    return .2126*f(r)+.7152*f(g)+.0722*f(b)

def strip(s):
    s = re.sub(r'/\* pf:start .*?/\* pf:end \*/\n', '', s, flags=re.S)
    s = re.sub(r'  // pf:start .*?  // pf:end\n', '', s, flags=re.S)
    s = re.sub(r'<!-- pf:(g|m|p|c1|c2) -->.*?<!-- /pf:\1 -->', '', s, flags=re.S)
    s = re.sub(r'<span class="pf-aside" tabindex="0" data-aside="[^"]*">(.*?)</span>', r'\1', s)
    s = s.replace(' this.pfInit();', '').replace('\n    if (this.pfOff) this.pfOff();', '')
    return s

def text_pos(s, phrase, lo, hi, visible=False):
    """First place in s[lo:hi] where phrase sits in plain text (not in a tag, svg, script or heading)."""
    i = lo
    while True:
        i = s.find(phrase, i, hi)
        if i < 0: return -1
        lt, gt = s.rfind('<', 0, i), s.rfind('>', 0, i)
        ok = gt > lt
        for a, b in (('<svg', '</svg>'), ('<script', '</script>'), ('<style', '</style>'), ('<h1', '</h1>'), ('<h2', '</h2>'), ('<h3', '</h3>'), ('<button', '</button>'), ('<figcaption', '</figcaption>')):
            o = s.rfind(a, 0, i)
            if o >= 0 and s.find(b, o) > i: ok = False
        if visible:
            o = s.rfind('<sc-if', 0, i)
            if o >= 0 and s.find('</sc-if>', o) > i: ok = False
        if ok and 'class="pf-' not in s[max(0, s.rfind('<', 0, i)):i]: return i
        i += len(phrase)

def parent_class(s, pos):
    depth = 0
    for m in reversed(list(re.finditer(r'<div\b[^>]*>|</div>', s[:pos]))):
        if m.group(0) == '</div>': depth += 1
        elif depth: depth -= 1
        else:
            c = re.search(r'class="([^"]*)"', m.group(0)); return c.group(1) if c else ''
    return ''

def plain_col(c):
    k = c.split()
    return bool(k) and k[0] in ('col', 'col-wide') and not any(x.startswith('cols-') for x in k)

def para_start(s, anchor, lo, hi):
    i = text_pos(s, anchor, lo, hi)
    assert i >= 0, ('anchor not found', anchor)
    return s.rfind('<p', 0, i), i

def build(name, d, meta):
    p = os.path.join(PAGES, f'Talk-{name}.dc.html')
    s = strip(open(p).read())
    fill = re.search(r'--wada-fill:(#[0-9A-Fa-f]{6})', s).group(1)
    pf_on = '#10131C' if lum(fill) > .35 else '#FFFFFF'
    s = s.replace('/* wada:start */', CSS + '/* wada:start */', 1)
    s = s.replace('/* pf:end */\n/* wada:start */', f'.pf-guess{{--pf-on:{pf_on}}}\n/* pf:end */\n/* wada:start */', 1)
    lo = s.index('class="dropcap"')
    hi = lambda: s.index('class="talk-nav"')
    warn = []
    # asides
    for phrase, joke in d['asides']:
        i = text_pos(s, phrase, lo, hi(), visible=True)
        if i < 0:
            i = text_pos(s, phrase, lo, hi())
            if i >= 0: warn.append(f'aside only in a collapsed box: {phrase!r}')
        if i < 0: warn.append(f'aside anchor not found: {phrase!r}'); continue
        s = s[:i] + f'<span class="pf-aside" tabindex="0" data-aside="{esc(joke)}">{phrase}</span>' + s[i + len(phrase):]
    # memes after their paragraphs (do these before the guess so anchors stay simple)
    for anchor, blob, alt, cap, credit in d.get('memes', []):
        ps, i = para_start(s, anchor, lo, hi())
        pe = s.index('</p>', i) + 4
        if not plain_col(parent_class(s, ps)): warn.append(f'meme parent is {parent_class(s, ps)!r}')
        fig = (f'<!-- pf:m --><figure class="pf-meme"><img src="/_blob/{blob}" alt="{esc(alt)}" loading="lazy">'
               f'<p>{esc(cap)}<span class="meta">Meme picked by me. {esc(credit)}</span></p></figure><!-- /pf:m -->')
        s = s[:pe] + fig + s[pe:]
    # pictures the owner pulled from the web
    for anchor, style, blob, alt, cap, credit in PICS.get(name, []):
        ps, i = para_start(s, anchor, lo, hi())
        if not plain_col(parent_class(s, ps)): warn.append(f'pic parent is {parent_class(s, ps)!r}')
        if style == 'grid':
            cells = ''.join(f'<div class="pf-gcell"><img src="/_blob/{b}" alt="{esc(a)}" loading="lazy"><span>{esc(lab)}</span></div>' for b, a, lab in blob)
            pe = s.index('</p>', i) + 4
            fig = (f'<!-- pf:p --><figure class="pf-pic pf-grid"><p class="pf-gtitle">{esc(alt)}</p><div class="pf-gcells">{cells}</div>'
                   f'<figcaption>{esc(cap)} <span>{esc(credit)}</span></figcaption></figure><!-- /pf:p -->')
            s = s[:pe] + fig + s[pe:]
            continue
        if style in ('pol', 'polpx'):
            px = ' pf-px' if style == 'polpx' else ''
            fig = (f'<!-- pf:p --><figure class="pf-pol{px}"><img src="/_blob/{blob}" alt="{esc(alt)}" loading="lazy">'
                   f'<figcaption><b>{esc(cap)}</b><span>{esc(credit)}</span></figcaption></figure><!-- /pf:p -->')
            s = s[:ps] + fig + s[ps:]
        else:
            pe = s.index('</p>', i) + 4
            fig = (f'<!-- pf:p --><figure class="pf-pic"><img src="/_blob/{blob}" alt="{esc(alt)}" loading="lazy">'
                   f'<figcaption>{esc(cap)} <span>{esc(credit)}</span></figcaption></figure><!-- /pf:p -->')
            s = s[:pe] + fig + s[pe:]
    # guess card before its paragraph
    anchor, q, opts, a, reveal = d['guess']
    ps, i = para_start(s, anchor, lo, hi())
    if not plain_col(parent_class(s, ps)): warn.append(f'guess parent is {parent_class(s, ps)!r}')
    ans = re.sub(r'[^\d.,]', '', opts[a]) or opts[a]
    plain = re.sub(r'<[^>]+>', ' ', s[lo:ps])
    if ans and len(ans) > 1 and ans in plain: warn.append(f'answer {opts[a]!r} already appears before the card')
    btns = ''.join(f'<button type="button" data-pf-opt="{k}">{esc(o)}</button>' for k, o in enumerate(opts))
    card = (f'<!-- pf:g --><div class="pf-guess" data-pf-guess data-a="{a}" role="group" aria-label="Guess first">'
            f'<p class="pf-q"><span class="pf-tag">Guess first</span>{esc(q)}</p><div class="pf-opts">{btns}</div>'
            f'<p class="pf-reveal" aria-live="polite"><b>…</b>{esc(reveal)}</p></div><!-- /pf:g -->')
    s = s[:ps] + card + s[ps:]
    # TLDR trading card
    t0 = s.index('data-st-ch="TLDR?"'); t1 = s.index('</section>', t0)
    h2e = s.index('</h2>', t0) + 5
    col_open = s.rindex('<div class="col"', t0, h2e)
    depth, k = 0, col_open
    for m in re.finditer(r'<div\b|</div>', s[col_open:t1]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0: k = col_open + m.start(); break
    col_close = k
    num, title, date, img, mins = meta
    stars = '★' * (1 + min(4, mins // 5))
    c1 = (f'<!-- pf:c1 --><div class="pf-card" style="--pf-img:url(/_blob/{img})"><div class="pf-in">'
          f'<div class="pf-top"><span class="pf-name">{esc(title)}</span><span class="pf-hp"><b>{mins}</b> MIN</span></div>'
          f'<div class="pf-art" role="img" aria-label="Cover of Talk {num}"><span class="pf-badge">TALK {num}</span></div><!-- /pf:c1 -->')
    c2 = f'<!-- pf:c2 --><div class="pf-foot"><span>GelasTinta Talks · {date}</span><span aria-label="Rarity">{stars}</span></div></div></div><!-- /pf:c2 -->'
    s = s[:h2e] + '\n' + c1 + s[h2e:col_close] + c2 + '\n' + s[col_close:]
    # hooks
    if ' this.cmMount();' in s:
        s, n1 = re.subn(r'(componentDidMount\(\) \{[^\n]*?) this\.cmMount\(\);', r'\1 this.pfInit(); this.cmMount();', s, count=1)
    else:
        s, n1 = re.subn(r'(componentDidMount\(\) \{[^\n]*?)( \})', r'\1 this.pfInit();\2', s, count=1)
    s, n2 = re.subn(r'(componentWillUnmount\(\) \{)', r'\1\n    if (this.pfOff) this.pfOff();', s, count=1)
    s, n3 = re.subn(r'(\n  componentDidMount\(\))', lambda m: '\n' + JS.rstrip('\n') + m.group(1), s, count=1)
    assert n1 == n3 == 1, (name, n1, n2, n3)
    if n2 != 1: warn.append('no componentWillUnmount')
    open(p, 'w').write(s)
    return warn

def metas():
    b = open(os.path.join(ROOT, 'build.mjs')).read()
    rows = re.findall(r"'Talk-([A-Za-z]+)\.dc\.html': \{ title: '([^']*)', img: '([0-9a-f]+)'[^}]*?date: '(\d{4}-\d\d-\d\d)'", b)
    rows.sort(key=lambda r: r[3])
    M = {}
    mon = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    for k, (name, title, img, date) in enumerate(rows, 1):
        s = open(os.path.join(PAGES, f'Talk-{name}.dc.html')).read()
        m = re.search(r'(\d+) min read', s); mins = int(m.group(1)) if m else 10
        t = html.unescape(title.split(' · ')[0]); short = t.split('. ')[0] if '. ' in t else t
        y, mo, dd = date.split('-')
        M[name] = (f'{k:02d}', short, f'{int(dd)} {mon[int(mo)-1]} {y}', img, mins)
    return M

if __name__ == '__main__':
    M = metas()
    names = sys.argv[1:] or list(DATA)
    for n in names:
        n = n.replace('Talk-', '').replace('.dc.html', '')
        w = build(n, DATA[n], M[n])
        print(f'{M[n][0]} {n:16s} ok' + ('' if not w else '  ! ' + '; '.join(w)))
