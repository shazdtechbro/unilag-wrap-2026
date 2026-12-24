// Everything the site says about UNILAG lives here, so it is easy to read and change.
export const DEV = '2347084708292', HI = 'Hi Shazily, I saw your project UNILAG Wrapped and ';
// at = campus position (tens of metres from the centre), s = distance along the shuttle route
export const PLACES = {
  gate: { n: 'Main Gate', at: [-101.5, -2.4], z: 1.0, k: 'gate', t: 'First day, you took a picture here. You still have it.' },
  sport: { n: 'Sports Centre', at: [-59, -14], z: .72, k: 'note', t: 'Everybody has a “from Monday I’ll start jogging” story.' },
  mosque: { n: 'The mosque', at: [-46.3, 12.6], z: 1.1, k: 'wall', t: 'Exam season, both the mosque and the chapel are full. God sees us.' },
  newhall: { n: 'New Hall', at: [-28, 23], z: .62, k: 'red', t: 'You came to eat. You stayed for the gist.' },
  cafe: { n: '2001 Cafeteria', at: [-31, 19], z: 1.1, k: 'menu', t: 'Rice at 2 p.m. with the whole of campus.' },
  shuttle: { n: 'Shuttle park', at: [3.3, 7.5], z: 1.2, k: 'note', t: 'The queue moves when you stop looking at it.' },
  garden: { n: 'Coca-Cola Garden', at: [8.5, 3.8], z: 1.3, k: 'red', t: '“I’m outside.” They were not outside.' },
  moremi: { n: 'Moremi Hall', at: [25, -3], z: 1.0, k: 'wall', t: 'Visiting hours ended. The conversation didn’t.' },
  jaja: { n: 'King Jaja Hall', at: [38.5, -16.5], z: 1.0, k: 'red', t: 'Hall of Kings. The water situation was also royal.' },
  arts: { n: 'Faculty of Arts', at: [38, 22], z: .85, k: 'wall', t: 'That corridor has more gist than any blog.' },
  moria: { n: 'Iya Moria', at: [39, 27], z: 1.2, k: 'menu', t: 'If you know, you know. If you don’t, follow the queue.' },
  senate: { n: 'Senate House', at: [48.5, 18], z: 1.0, k: 'wall', t: '“Come back on Monday.” You came back on Monday.' },
  library: { n: 'Main Library', at: [58.7, 25.6], z: 1.0, k: 'note', t: 'You went to read. You charged your phone.' },
  eng: { n: 'Engineering', at: [53, 1], z: .72, k: 'note', t: 'Ask them how they are. Only if you have time.' },
  sci: { n: 'Faculty of Science', at: [54, -29], z: .85, k: 'note', t: 'Practical by 8. Report by midnight.' },
  dli: { n: 'DLI', at: [-20.4, -65], z: 1.0, k: 'note', t: 'Far from the main road. Still UNILAG. Say it louder.' },
  lagoon: { n: 'Lagoon Front', at: [71, 15], z: .8, k: 'bare', t: 'Everybody’s sad song has played here.' } };
// the ride: what appears as the shuttle passes. s = where on the route, look = what the camera leans toward
export const RIDE = [
  { s: 1, look: 'gate', k: 'gate', b: 'Remember the first time you walked through this gate?', p: 'One file of documents, and your mum holding the photocopies.', side: 'low' },
  { s: 43, look: 'sport', k: 'note', b: 'January you said you’d jog here.', p: 'We’re not judging. The track is still there.', side: 'top' },
  { s: 60, look: 'mosque', k: 'wall', b: 'Some of those results were pure prayer.', p: 'You read. But you also prayed. Both counted.', side: 'top' },
  { s: 80, look: 'newhall', k: 'red', b: 'Some of you have stories we still haven’t heard.', p: 'Like who took that pot. Somebody in New Hall knows.', side: 'low' },
  { s: 116, look: 'garden', k: 'note', b: '“Just come outside. Five minutes.”', p: 'It was not five minutes. It was your whole evening.', side: 'top' },
  { s: 143, look: 'arts', k: 'menu', b: 'The early lectures. The food. The trekking. The shege.', p: 'You trekked for an 8 a.m. class. The lecturer cancelled at 8:20.', side: 'low' },
  { s: 152, look: 'senate', k: 'wall', b: '“Come back on Monday.”', p: 'So you came back on Monday. And the Monday after.', side: 'low' },
  { s: 176, look: 'lagoon', k: 'bare', b: 'But it was never just about school.', p: 'It was who you were with when the lights came on.', side: 'low' } ];
// the wrap. pts: which verdicts an answer leans toward
export const ASK = [
  { id: 'you', at: 'gate', q: 'Who’s wrapping?' },
  { id: 'class', at: 'eng', q: 'Pick your class moments.', sub: 'Up to three. Be honest, nobody is checking.', max: 3, min: 1, o: [
    ['8 a.m. class. I got there 8:47.', 'soft', '8 a.m. class. You arrived 8:47.'], ['I trekked. Lecturer cancelled.', 'shege', 'You trekked. The lecturer cancelled.'], ['My CGPA did a comeback', 'weapon', 'Your CGPA did a comeback.'], ['Carryover humbled me', 'shege', 'A carryover humbled you. You’re still here.'], ['They sent me out of the library at closing', 'weapon', 'They had to send you out of the library.'], ['Group project. Only me did it.', 'weapon', 'Group of seven. Work of one.'], ['I signed for somebody', 'main', 'You signed attendance for somebody. We saw nothing.'], ['I never missed a class', 'weapon', 'You never missed a class. Who are you?'], ['What is a class?', 'ghost', 'Class? You heard about it.']] },
  { id: 'live', at: 'newhall', q: 'Where did you sleep this year?', max: 1, min: 1, o: [['New Hall', 'diplomat', 'New Hall', 'newhall'], ['King Jaja', 'historian', 'King Jaja', 'jaja'], ['Moremi', 'historian', 'Moremi', 'moremi'], ['Mariere', 'historian', 'Mariere', 'arts'], ['Eni Njoku', 'historian', 'Eni Njoku', 'newhall'], ['Makama Bida', 'historian', 'Makama Bida', 'newhall'], ['Kofo', 'historian', 'Kofo', 'gate'], ['Biobaku', 'historian', 'Biobaku', 'sport'], ['Amina', 'historian', 'Amina', 'gate'], ['Honours', 'historian', 'Honours', 'dli'], ['Another hall', 'historian', 'the hostel', 'newhall'], ['Off campus', 'offcamp', 'off campus', 'gate'], ['Squatting', 'shege', 'somebody’s floor', 'newhall']] },
  { id: 'lost', at: 'newhall', q: 'What went missing?', sub: 'Pot, dignity, anything.', max: 2, min: 1, o: [
    ['My pot', 'historian', 'Your pot went missing. The case is still open.'], ['One leg of slippers', 'historian', 'One leg of slippers. Who takes one leg?'], ['Bucket', 'historian', 'Your bucket left without saying goodbye.'], ['Charger', 'historian', 'Your charger was “borrowed”.'], ['Food from the fridge', 'shege', 'Somebody ate your food. They know themselves.'], ['Sleep', 'weapon', 'What went missing was sleep.'], ['Money', 'shege', 'Your money went missing. You spent it.'], ['My mind', 'shege', 'Your mind went missing in second semester.'], ['Nothing. I lock my door.', 'nepo', 'Nothing went missing. You lock your door.']] },
  { id: 'food', at: 'moria', q: 'Who fed you this year?', max: 3, min: 1, o: [
    ['Iya Moria', 'main', 'Iya Moria knew your order.', 'moria'], ['Mavise', 'soft', 'Mavise carried you.', 'arts'], ['Korede Spag', 'soft', 'Korede Spag understood you.', 'newhall'], ['CITS beans', 'akokite', 'CITS beans. Elite taste.', 'shuttle'], ['2001 Cafeteria', 'akokite', '2001 Cafeteria was home.', 'cafe'], ['Mara Peppersoup', 'soft', 'Mara Peppersoup healed you.', 'newhall'], ['New Hall mallams', 'diplomat', 'Mallam knew your voice before your face.', 'newhall'], ['Indomie in my room', 'shege', 'Indomie. Again. In your room.', 'newhall'], ['I cooked', 'historian', 'You cooked. The whole block smelt it.', 'moremi'], ['Other people’s plates', 'main', 'You ate from other people’s plates.', 'cafe']] },
  { id: 'move', at: 'shuttle', q: 'How did you move around?', max: 2, min: 1, o: [
    ['The shuttle queue', 'akokite', 'You and that shuttle queue. Longest relationship of the year.'], ['I trekked everywhere', 'shege', 'You trekked. Your calves have a degree.'], ['Cab. Always cab.', 'nepo', 'Cab. Always cab. Whose child are you?'], ['I know every shortcut', 'explorer', 'You know shortcuts that are not on any map.'], ['I hardly entered school', 'ghost', 'Campus missed you. Sometimes literally.'], ['Somebody’s car', 'soft', 'Somebody’s car. We won’t ask whose.']] },
  { id: 'heart', at: 'lagoon', q: 'It was never just school. What happened?', max: 3, min: 1, o: [
    ['I found my people', 'main', 'You found your people.'], ['I fell in love', 'lagoon', 'You fell in love.'], ['I got served', 'lagoon', 'You got served. Lagoon Front heard about it.'], ['I started a business', 'hustle', 'You started a business between lectures.'], ['I won something', 'weapon', 'You won something.'], ['I built something', 'hustle', 'You built something from nothing.'], ['I lost somebody', 'akokite', 'You carried something heavy, and you kept going.'], ['I found God again', 'akokite', 'You found your way back to God.'], ['Five-a-side was my therapy', 'explorer', 'Five-a-side was your therapy.'], ['I survived', 'shege', 'You survived. That counts.']] },
  { id: 'story', at: 'arts', q: 'Tell one story only you can tell.', sub: 'Two lines is enough. It goes in your film.' },
  { id: 'photos', at: 'garden', q: 'Add the faces.', sub: 'Up to six photos. They stay on your phone, we never see them.' },
  { id: 'word', at: 'senate', q: 'One word for 2026?', max: 1, min: 1, o: ['Grateful', 'Tired', 'Proud', 'Loved', 'Wiser', 'Changed', 'Unserious', 'Still standing'].map(w => [w, '', w]) } ];
export const VERDICT = {
  nepo: ['Nepo Energy', 'You moved through Akoka like somebody’s father is on the council.'], shege: ['Certified Shege Survivor', 'Akoka tried you all year. You’re still here, posting.'], weapon: ['Academic Weapon', 'The library should give you your own chair.'], soft: ['Soft Life Scholar', 'You came for the degree. You refused to suffer for it.'],
  diplomat: ['New Hall Diplomat', 'You settled fights, borrowed salt and knew everybody’s business.'], historian: ['Hostel Historian', 'Whatever happened in that hall, you were a witness.'], explorer: ['Campus Explorer', 'You know roads in this school that Google doesn’t.'], lagoon: ['Lagoon Front Romantic', 'Your year had a soundtrack, and it was played by the water.'],
  hustle: ['Akoka Entrepreneur', 'Lecture notes on one side. Customer orders on the other.'], offcamp: ['Off-Campus Warrior', 'Landlord, light and traffic. You beat all three before 8 a.m.'], ghost: ['Ghost Student', 'Some people still think you graduated.'], fresh: ['Fresh Akokite', 'First year in. Akoka has already changed you.'], akokite: ['Certified Akokite', 'If they cut you, first semester would come out.'], main: ['Main Character', 'The year happened around you, and you let it.'] };
export const VIBES = { shege: ['Kilometres trekked', 'enough'], weapon: ['Pages read', 'too many'], soft: ['Suffering accepted', '0%'], nepo: ['Shuttle rides', '0'], diplomat: ['Fights settled', '14'], historian: ['Gist collected', '100%'], explorer: ['Shortcuts known', 'all'], lagoon: ['Sunsets watched', '31'], hustle: ['Hours slept', '4'], offcamp: ['Times NEPA struck', 'daily'], ghost: ['Classes attended', 'a few'], fresh: ['Times you got lost', '27'], akokite: ['Akoka in your blood', '98%'], main: ['Times they asked of you', '64'] };
