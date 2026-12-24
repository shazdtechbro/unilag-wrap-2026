# UNILAG WRAP 2026
## The definitive product, creative and engineering brief for Claude

**Project:** A completely original, cinematic 3D recreation of the University of Lagos and a personalised film of each student's 2026.  
**Edition:** University of Lagos, Akoka  
**Audience:** Every Akokite, from brand-new freshers to final-year students and recent graduates.

---

# 1. The big idea

UNILAG WRAP 2026 is what happens when an Akokite's year becomes a miniature animated film.

Imagine opening a website and seeing UNILAG from above. A beautiful, recognisable 3D recreation of the campus stretches out beside the Lagos Lagoon: the Senate House, campus gate, roads, shuttle buses, faculty buildings, hostels, Main Library, Sports Centre, Lagoon Front, New Hall, Iya Moria and other familiar food spots. As you scroll, the camera takes you through the university.

You select a character, tell the experience about your year by tapping relatable memories, and optionally add your own photos and stories. The campus responds to your choices. Then you receive a cinematic recap in which your character actually lives through the experiences you selected.

Your character might wake up in Jaja, rush to an 8am lecture, discover a cancelled class, trek to New Hall, eat at Iya Moria, play ball at Sports Centre, search for a missing charger, chill at Lagoon Front, meet friends and finally watch the sun set over Akoka.

Your real photographs appear naturally within the film. At the end, you receive a funny, personalised student verdict, amusing statistics and a beautiful result that you can send to friends or post to WhatsApp Status, TikTok, X and Instagram.

**The feeling:** “Omo, this was literally my 2026.”

**Product name:** UNILAG WRAP 2026  
**One-line pitch:** Your year at Akoka, brought to life.  
**Hero headline:** How was your 2026 at UNILAG?  
**Alternative launch hook:** Omo, how was your 2026 at UNILAG?  
**Primary action:** Wrap my year.

This is an interactive digital art experience and a personalised year-in-review, not a traditional game. The aim is to make something exceptionally beautiful, personal, entertaining and recognisably UNILAG. The year covers January through December 2026, based on the memories the student actually had. A newly matriculated student can reflect on their shorter time at Akoka just as meaningfully as a returning student.

The project should be built properly. The creator has GPU resources and a VPS available. Choose the architecture and production workflow that deliver the best experience. Treat quality as the goal rather than imposing an arbitrary deadline.

---

# 2. What makes it worth sharing

The campus itself is the first hook. The film and verdict make it personal.

There are five complementary sharing mechanisms:

1. **Recognition:** “Wait, is that actually Moremi? They even modelled the shuttle!”
2. **Identity:** “Apparently, I have Nepo Energy and a first-class degree in enjoyment.”
3. **Humour:** “My charger disappeared. The whole hostel did not see it.”
4. **Nostalgia:** “These were the friends, places and little moments that made my year.”
5. **Curiosity:** A friend watches the film and wants to discover their own student archetype.

The result should feel personal enough to post voluntarily, even without being asked to support the creator. Combine genuinely recognisable 3D artistry with cultural jokes and individual memories. Make the experience enjoyable on its own, with no requirement to install anything or create an account before starting.

---

# 3. The visual universe: build a real Akoka miniature

## 3.1 Get the geography right before modelling

Use actual campus geographic references. Construct a compressed visual representation of the real Akoka campus rather than inventing a random island or generic university town.

**Core research sources:**

- UniMaps: https://unimaps.com.ng/  
  Its UNILAG map and directory identify approximately 85 campus locations, including buildings, halls of residence, roads, sports facilities, gardens, shuttle stations and the waterfront. It uses OpenStreetMap and community data, which should be cross-checked for completeness.
- OpenStreetMap campus search: https://www.openstreetmap.org/search?query=University%20of%20Lagos%2C%20Akoka%2C%20Nigeria
- OSM licence and attribution information: https://www.openstreetmap.org/copyright
- Actual campus geography in an academic map: https://journals.bg.agh.edu.pl/GEOMATICS/2021.15.1/geom.2021.15.1.41.pdf (page 4; satellite/location context).
- Campus map with roads and landmarks: https://assets-eu.researchsquare.com/files/rs-2926408/v1/fc6eeb08-d1ff-422a-8880-e4baab439b27.pdf?c=1689601461 (page 13; historical reference, confirm current arrangement).
- NAMS 2026 UNILAG venue map: https://namswestconvention.com.ng/map-directions
- UNILAG's official campus explorer: https://unilag.edu.ng/explore-campus/

### Recommended geographic pipeline

1. Identify the campus boundary, lagoon shoreline, road network, green areas, sports grounds and available building footprints using OpenStreetMap and the campus maps.
2. Export the relevant open geographic data into GeoJSON or another suitable format. Use QGIS, BlenderGIS or a Blender Python import script to project the data into local metric coordinates.
3. Build a clean campus terrain base. Extrude building footprints as initial masses, then replace and refine important buildings with hand-modelled architectural geometry derived from multiple photographs.
4. Add the real road and footpath topology, campus entrances, roundabouts, clusters of hostels, vegetation and recognizable landmarks. Maintain their correct relative orientation and position, while giving the art director freedom to compress distances for strong cinematic composition.
5. Cross-check against aerial footage and current campus photography. Use appropriately licensed map and image material, retain attribution, and create original Blender geometry.
6. Establish named scene roots, camera markers, pedestrian paths, shuttle routes, interaction markers, and location IDs. The same campus world serves the landing page, interactive flow, personalized recap and aerial finale.

The project should be a beautiful artistic representation of Akoka. Photographs and maps are evidence for the model, not substitutes for the actual 3D work.

## 3.2 Real aerial and photographic reference board

Claude should build a visual reference folder or board for each landmark. Retrieve photographs from the source pages, compare views, document the image source, and use recent student photographs to resolve discrepancies. Use the following researched starting points.

### Campus entrance, architecture and aerials

| Subject | Actual research and photograph references |
|---|---|
| Main Gate | https://commons.wikimedia.org/wiki/File:University_of_Lagos_Gate.jpg (May 2025, CC BY 4.0); https://commons.wikimedia.org/wiki/File:University_of_Lagos_entrance_gate.jpg |
| Senate House | https://commons.wikimedia.org/wiki/File:Unilag-Senate-building-IMG_7156cut.jpg |
| Campus architecture | https://transnationalarchitecture.group/2024/01/19/university-of-lagos-campus/ |
| More campus architecture | https://transnationalarchitecture.group/2024/01/23/more-unilag/ |
| Aerial view and campus roads | https://www.legit.ng/people/1624057-unilag-city-photographer-shares-fascinating-video-university-lagos-akoka-campus/ |
| Drone tour | https://www.youtube.com/watch?v=e3oeiNsnMoE |
| Campus documentary | https://www.youtube.com/watch?v=i8Q4vEarOZ0 (campus tour, students and aerial views) |
| Library | https://library.unilag.edu.ng/libraries.html and https://www.archnet.org/sites/21391 |
| Sports Centre | https://unilag.edu.ng/unilag-sports-council-chairman-leads-facility-tour-charts-path-for-upgrade-and-development/ (2025 facility photos) |
| Lagoon Front | https://unilag.edu.ng/explore-campus/ and https://commons.wikimedia.org/wiki/File:The_Lagoon_Front_in_University_of_Lagos.jpg |
| Electric shuttles | https://unilag.edu.ng/unilag-electric-shuttle-will-eliminate-over-120-metric-tons-of-co%e2%82%82-before-end-of-2025/ and https://thenationonlineng.net/green-ride-revolution-reshapes-unilag/amp/ |

Campus signage, distinctive building lettering, familiar commercial signs, colours, shuttle appearance and architectural details are part of the experience. Recreate recognizable visual context faithfully and tastefully, using researched references and properly usable assets. These details should help students recognize Akoka instantly.

### Hostel references

| Subject | Actual research and photograph references |
|---|---|
| Extensive current hostel guide | https://unilagsun.com.ng/campus-life-navigating-the-accommodation-options-in-unilag/ (22 December 2026; hall names, locations, student experiences and hall social pages) |
| Life on and off campus | https://unilagsun.com.ng/to-stay-or-not-to-stay-students-on-pros-and-cons-of-living-on-off-campus/ |
| King Jaja Hall | https://commons.wikimedia.org/wiki/File:(Photo-walk_Nigeria),_King_Jaja_hall_UNILAG,.jpg and https://www.instagram.com/unilag_kingjajahall/ |
| Moremi Hall | https://thenigeriaeducationnews.com/2024/11/27/unilag-shifts-to-online-classes-amid-hostel-renovations/ and https://www.instagram.com/moremihallunilag/ |
| Eni Njoku Hall | https://www.instagram.com/eninjokuhallunilag/ |
| Sodeinde Hall | https://www.instagram.com/sodeindehall_unilag/ |
| Mariere Hall | https://www.instagram.com/marierehall/ |
| Saburi Biobaku Hall | https://www.instagram.com/saburibiobaku.hall/reels/ |
| Madam Tinubu Hall | https://www.instagram.com/mth_unilag/ |
| Makama Hall | https://www.instagram.com/makamahall_unilag/ |
| Kofo Ademola Hall | https://www.instagram.com/kofoademolahall_unilag/ |
| Queen Amina Hall | https://www.instagram.com/queenaminahallunilag/ |
| Honours Hall | https://www.instagram.com/honourshallunilag/ |
| UNILAG Women Society Hostel | https://ulws.org/hostel/ |
| University confirmation of renovations | https://unilag.edu.ng/important-notice-update-on-movement-into-halls-of-residence/ |

The 2026 campus reporting identifies the central cluster around King Jaja, Mariere and Moremi; New Hall serves as a major residential and food hub for halls including Eni Njoku, Sodeinde, Makama, Fagunwa and Madam Tinubu. Biobaku, Kofo Ademola and Queen Amina are associated with the education/environmental sciences area, while Honours is closer to DLI. Verify individual entrances and facades against the map and recent photographs.

### Food spots

- Iya Moria, Mavise, Cafe One, Tek Kitchen/CITS Beans, Salado and AY's Pizza: https://unilagsun.com.ng/the-untold-stories-behind-unilags-favorite-food-spots/
- Iya Moria, Korede Spag, Seun's Yam and Oil, CITS Ewa Agoyin, New Hall food courts, Jaja ice cream and Moremi popcorn: https://unilagsun.com.ng/a-freshers-guide-to-thriving-in-unilag/
- Mara Peppersoup, Korede Spaghetti and Yumz: https://masscope.ng/2026/07/11/what-are-we-eating-in-unilag/
- Iya Moria photographic reference: https://theunilagstudentoracle.blogspot.com/2019/04/top-seven-places-to-eat-in-unilag.html (older image of the DLI stall; obtain recent exterior and dining area reference)
- Mavise location reference: https://ofadaa.com/lagos/restaurants/mavise-food (Red Brick Complex; verify the branch that students actually know, including any New Hall location)
- 2001 Cafeteria, New Hall: https://unilag.edu.ng/nbc-rebrands-unilag-main-cafeteria/

Collect current exterior and interior references wherever feasible. Build recognisable food counters, signs, awnings, stools, food trays, people ordering and eating, rather than representing every food spot with one anonymous shop.

### Other campus reference sources

- https://unilag.edu.ng/unilag-historical-odyssey/ (campus development, buildings)
- https://unilag.edu.ng/unilag-matriculates-8660-fresh-students-charges-them-on-purposeful-studentship/ (2026 matriculation)
- https://unilag.edu.ng/revised-academic-calendar-for-first-semester-2026-2027-session/ (academic-calendar context)
- https://unilagsun.com.ng/unilag-to-introduce-new-balloting-system/ (hostel balloting context)
- https://newsroom.spotify.com/2026-12-02/2026-wrapped-user-experience/ (personalised storytelling and sharing inspiration)

Campus map and photo verification matters particularly because renovations and commercial outlets change. Some photos are older; they are useful modelling references, not proof of the exact 2026 facade.

## 3.3 The world to produce

### Exterior campus scenes

- Main Gate and entry boulevard, security point, familiar gate geometry and surrounding greenery.
- The actual road network, campus junctions, pedestrian routes, shuttle stops and entrance areas.
- Senate House as an unmistakable centrepiece.
- Main Library, faculty buildings and identifiable lecture halls.
- Afe Babalola Hall, Main Auditorium, Multipurpose Hall, key event locations.
- New Hall and the cluster of residences and eateries around it.
- King Jaja Hall, Moremi, Mariere, Eni Njoku, Makama, Fagunwa, MTH, Sodeinde, Biobaku, Kofo Ademola, Amina, Honours and relevant private/postgraduate residences.
- Sports Centre, football pitch, basketball court, running track and associated facilities.
- Iya Moria, Mavise and other selected food spots.
- Lagoon Front, shoreline, gardens, Love Garden, waterfront pathways, trees and sunset environment.
- MAD House, CITS, campus prayer spaces and other student-life landmarks where relevant.
- The rest of the campus as a cohesive visual world, with recognizable academic and residential silhouettes.

### Interiors and close-up stages

Build interior environments for the things people actually remember: classroom/lecture theatre, hostel room, hallway, common area, bunk beds, reading room, library table, cafeteria, food counter, event space, study desk, laptop/registration moment, room with a fan, shared space, and a campus shuttle interior. Use separate stages inside the same geographic/cinematic world where that produces a better shot.

### Characters, vehicles and actions

Create a diverse set of expressive original 3D Akokite characters, with hairstyles, skin tones, headscarves, clothing, backpacks, glasses, sportswear and accessories. A shared animation rig will make it practical to animate the same chosen character everywhere. Offer a richer character picker that feels like selecting the protagonist of a tiny movie.

Create supporting students and relevant background characters. Build white electric shuttles, campus cabs and other transport visible in verified references. Animate people boarding, queuing, walking, rushing, sitting, studying, eating, waving, cheering, celebrating, playing basketball/football, reading, searching a bag, checking a phone, carrying luggage, and interacting naturally. The emotional beats come from these small actions.

## 3.4 Art direction

Style: premium miniature architectural diorama, with authentic Lagos street details, lush tropical vegetation, warm concrete tones, natural-looking materials, cinematic light, depth and a beautiful lagoon horizon. Keep materials, object design, animation and lighting consistent. The result should look handcrafted rather than a generic procedural model.

Use a full range of views: sweeping drone/aerial shots, isometric overview, street-level shots, gentle camera fly-throughs, intimate character closeups, and transitions that move between places. Particularly invest in sunrise, bright school-day light, golden hour, and night with warm windows.

Use the actual GPU capabilities to develop high-quality Blender renders. Benchmark Eevee and Cycles for the visual quality and render throughput you want, including shadows, water, ambient occlusion, depth of field and subtle motion blur. Export optimized interactive assets separately from production-quality movie assets. The web experience and the final rendered film should share a consistent visual identity, but the final film can be substantially more detailed.

Design the product's interface with the same thoughtfulness: modern editorial typography, strong image-led storytelling, delightful interactions, beautiful phone layouts and purposeful copy. Treat the campus itself as the dominant graphic element.

---

# 4. The landing page: an actual 3D tour of UNILAG

Create a polished scrolling landing page, not simply a form with a hero image. The scroll should feel like a journey through Akoka.

### Scene 1: Akoka from the sky

First viewport: a dramatic wide aerial view of the campus, Lagos Lagoon and Senate House. The camera subtly moves toward the main entrance.

Copy:

> UNILAG WRAP 2026  
> How was your 2026 at UNILAG?  
> Your year at Akoka, brought to life.

CTA: **Wrap my year**

Let the user enter immediately. Also invite them to scroll and discover the world. The headline and subtitle are deliberately direct. The visual experience demonstrates the technology; there is no need to advertise Blender, 3D, AI or the implementation stack in the public-facing copy.

### Scene 2: Through the gate

As users scroll, descend from the aerial view to the gate, pan through the grounds and show students moving along the road.

Copy: **Remember the first time you walked through this gate?**

### Scene 3: The actual Akokite experience

Travel past the electric shuttle, lecture halls, library, food outlets and New Hall. Show expressive animated vignettes: rushing, checking a phone, trekking and eating.

Copy: **The early lectures. The food. The trekking. The shege.**

### Scene 4: Hostel stories

Approach the hostel cluster and cut to a warm, detailed room interior. A student rummages through a bag while friends sit on bunk beds.

Copy: **Some of you have stories we still haven't heard.**

### Scene 5: The good memories

Move to Sports Centre, Lagoon Front, campus social spaces and a beautiful sunset.

Copy: **But it was never just about school.**

### Scene 6: Show what they will receive

Reveal a miniature portrait film preview, sample student verdict, memory collage and shareable card. Use an example that clearly represents how the finished experience works.

Copy: **What does your 2026 look like?**  
CTA: **Wrap my year**

### Interaction direction

The page should work beautifully with touch scrolling and desktop input. Smooth camera rails, scene transitions, gradual detail loading and subtle animation will make the page feel alive. The user can start at any point. Offer an accessible way to experience the page and controls on mobile devices with varying graphics capabilities. A high-quality still image can appear immediately while the interactive scene loads, and smaller devices can use an optimized rendering tier.

---

# 5. Personalisation flow

Create a guided journey through the campus rather than presenting a dense wall of questions.

The core interaction is a memory-selection experience with visual options, dynamic follow-ups, optional free text, optional pictures, and progress. Questions should feel like a friend asking how the year went. Selecting an answer triggers a little visual reaction in the campus scene. When a chapter is complete, the camera carries the character to the next location.

The user can return to a chapter, change anything, and add memories that are not covered by the predefined choices. Keep the momentum high and make skipped questions natural. Let students select as many relevant memories as they want; adapt the presentation to keep it enjoyable.

## Chapter A: Meet your 2026 character

Copy: **Choose the main character of your year.**

Pick an avatar from a beautiful set of 3D characters. Provide an enjoyable selection experience and, if useful, simple choices for outfit, hairstyle and backpack.

Optional personal touch: “Add a picture of you” or “Add your favourite picture from this year”. This can become a printed photograph, a campus ID-style souvenir card or a final-film portrait, while the selected avatar remains the animated protagonist.

Then ask lightweight context:

- What level were you in during 2026? 100L, 200L, 300L, 400L, 500L, 600L+, postgraduate, final-year/graduate, or another answer.
- Were you a fresher, returning student, graduating, or a mixture across the year?
- Faculty or course, if the student wants to select it.
- Where did you spend most of your university year? Campus, off-campus accommodation, commuting, or mixed.

Context should make the film and verdict feel more relevant. For example, a fresher who just matriculated should receive a story about their first chapter, not an assumption that they spent all twelve months on campus.

## Chapter B: School showed you shege?

Copy: **How did academics treat you this year, honestly?**

Example choices:

- Made it to an 8am lecture.
- Came early only to hear the lecture was cancelled.
- Came late and still entered class.
- Sat in a classroom that felt like an oven.
- Slept in class.
- Missed a test.
- Attended a lecture in which I understood absolutely nothing.
- Read overnight.
- Started reading when the exam timetable dropped.
- Printed plenty of handouts.
- Submitted an assignment at the last minute.
- Fought with course registration.
- Chased my course adviser.
- Checked my portal more times than I can count.
- Celebrated a result I was proud of.
- Questioned my choice of course.
- Matriculated.
- Finished my final year.
- Did a group project that became my solo project.
- Got through a stressful semester.
- Add my own academic story.

Optional micro-question: “How many times did you actually make that 8am?” Options such as Never, Once or twice, Plenty, Every time (I tried). Use selected answer for funny copy and scoring.

The avatar should really do the chosen actions in relevant scenes: arrive at class, find it empty, sit with a tired expression, study at night, print notes, check a phone, celebrate a result, interact with a group.

## Chapter C: Hostel and accommodation

Copy: **Where did you survive the night?**

Choose the actual hall(s) or living arrangement during 2026:

- King Jaja Hall
- Moremi Hall / Moremi Extension
- Mariere Hall
- Eni Njoku Hall
- Makama Bida Hall
- Fagunwa Hall
- Madam Tinubu Hall (MTH)
- Sodeinde Hall
- Saburi Biobaku Hall
- Kofo Ademola Hall
- Queen Amina Hall
- Honours Hall
- El-Kanemi
- Henry Carr Hall
- Erastus Akingbola Hall
- UNILAG Women Society Hostel
- Another campus/private hostel
- Stayed off-campus
- Commuted from home
- Moved during the year

Use the campus context and reference photos to assign the correct exterior and transition to an appropriate hostel or off-campus scene. If multiple accommodations were selected, represent the move as part of the story.

For hostel residents, follow with: **What happened in your hostel this year?**

- Balloted for a bed space.
- Got a hostel spot.
- Didn't get the hostel I wanted.
- Had an amazing roommate.
- Made friends in the hostel.
- Borrowed something and forgot to return it.
- Lost something / something was stolen.
- Searched everywhere for my charger.
- Had no water when I needed to bathe.
- Waited or queued for the bathroom.
- Had a power cut while reading.
- Survived a hot room.
- Had a roommate playing music when I wanted to sleep.
- Cooked Indomie at an unexpected hour.
- Had a midnight gist session.
- Moved my things between rooms.
- Had an unforgettable hostel experience.
- Add my own hostel story.

If they select theft or a missing item, follow with:

**Omo, what disappeared?**

- Charger
- Slippers
- Bucket
- Clothes
- Earphones
- Food
- Money
- Phone
- Something else (type it)
- Mystery item that has never been found

Show the character searching their bed or bag, opening the cupboard, scratching their head or looking around the hostel. A missing item may be rendered as a small visual prop. The humour is in the relatable situation. Do not invent the identity of the person who took something.

If the user lived off campus or commuted, show alternative questions:

- Left home before sunrise.
- Spent longer travelling than attending class.
- Got stuck in traffic.
- Missed the shuttle.
- Had transport fare stress.
- Stayed in school until dark.
- Found a way to make commuting work.
- Worked or studied from home.
- Add my own commuter story.

## Chapter D: Chop life

Copy: **Where did you spend your food money this year?**

Clickable illustrated food cards, with the actual businesses or recognizable scenes:

- Iya Moria (amala and other Nigerian food)
- Mavise
- Korede Spag
- CITS Beans / Tek Kitchen
- 2001 Cafeteria / New Hall
- Mara Peppersoup
- Cafe One
- AY's Pizza
- Seun's Yam and Oil
- Yumz
- Salado
- Jaja ice cream
- Moremi popcorn
- Home-cooked food
- Other spot (type it)

Follow-up ideas:

- Which one was your go-to spot?
- Ate amala and went back for more.
- Spent my transport money on food.
- Bought shawarma after class.
- Took food from home.
- Had a meal that was not worth the money.
- Bought food for a friend.
- A friend promised to send money later.
- Tried a new food spot.
- Treat yourself moment.

All selected places can appear in a rapid, amusing food montage. Favourite location gets a more prominent scene. The character should sit, order, receive food, eat, share with a friend, or carry takeaway according to the selected memory.

## Chapter E: Movement around campus

Copy: **How did you actually get around Akoka?**

- Took electric shuttles.
- Queued for a shuttle.
- Trekked because the queue was too much.
- Entered a campus cab.
- Ran for a shuttle.
- Walked from Gate to class.
- Waited at New Hall / shuttle station.
- Trekked in the sun.
- Got caught in the rain.
- Discovered a shortcut.
- Visited a faculty I had never been to.
- Took a picture at the gate.
- Add my own trip.

Give the animated transport sequence real geography: the character travels along the actual campus road/footpath network, enters a shuttle, gets off at a relevant stop and continues walking. Aerial scenes can show a playful route ribbon to visualize the places that mattered to them during the year, without pretending to know their precise past movements or revealing live or future whereabouts.

## Chapter F: Sports, leisure, campus life

Copy: **Apart from class, what did you actually do?**

- Went to Sports Centre.
- Played football.
- Played basketball.
- Swam.
- Watched a campus match.
- Cheered for my faculty.
- Chilled at Lagoon Front.
- Went to Love Garden.
- Visited New Hall.
- Bought snacks at Jaja or Moremi.
- Spent time at MAD House.
- Attended an event.
- Joined a fellowship, society or community.
- Went to the library.
- Took pictures on campus.
- Attended a campus concert or cultural programme.
- Tried something completely new.
- Add my own experience.

Show the relevant location and action, not just a title: a basketball shot at Sports Centre, football cheering, sitting beside the Lagoon, taking a photo, attending a gathering. The result can show peaceful experiences and funny ones.

## Chapter G: The people and personal moments

Copy: **School was never just about school.**

- Made a friend I won't forget.
- Found my people.
- Fell in love.
- Went on a date.
- Had my heart broken.
- Met someone unexpected.
- Joined a new community.
- Got an internship.
- Won a competition.
- Started a business or side project.
- Had a proud moment.
- Celebrated with friends.
- Missed someone.
- Stayed close to family.
- Grew in my faith.
- Did something I never thought I could.
- Just kept going.
- Add my own story.

Celebrate the range of real student lives. Use warm, expressive animations such as walking side by side, waving, exchanging a small gift, taking a photo, sitting together at Lagoon Front, working on a laptop, a group celebration, or an individual reflective moment.

## Chapter H: Tell us the story we missed

Copy: **Okay, what happened to you that we didn't ask?**

Free-text field. Prompt with funny examples:

- “One day I reached class and they told us the lecture had been moved online.”
- “Somebody carried my slippers from the hostel.”
- “I played ball at Sports Centre and ate at Iya Moria after.”
- “I met my best friend in Moremi.”
- “I defended a project that my group members did not help me do.”

Allow students to add multiple custom memories and optionally attach a photo to each. A small preview shows how the system understood the event, e.g. “Hostel room • lost slippers • searching animation.” The student can confirm or correct the interpreted memory.

## Chapter I: Add the real photographs

Copy: **Your real memories belong in this too.**

Offer an optional photo gallery. The student can upload favourite pictures, attach them directly to earlier memories, optionally label them, choose their favourite portrait, and choose the order. They can use the whole product without pictures if they prefer.

The pictures are not merely enclosed in a boring slideshow. Integrate them meaningfully:

- A real hostel photograph appears as a printed picture on the character's desk, then fills the frame.
- A real Sports Centre photo appears at the end of the animated game.
- A real food or friendship photo is framed as a Polaroid in the associated scene.
- A portrait or group picture becomes a beautiful final recap memento.
- The character pauses and appears to hold up the real photograph at a meaningful moment.
- The final aerial shot becomes a moving collage of photos and places.

The user selects and previews what they want to include. Preserve image proportions, crop intelligently, handle orientation metadata, and keep text readable. Optional person photo can personalize the result card without forcing a face swap or asking for extra identity information.

## Chapter J: One final feeling

Copy: **Be honest. How would you describe your 2026?**

- I saw shege, but I survived.
- Academic weapon in the making.
- I came for school. I found my people.
- Enjoyment minister.
- My Akoka story just started.
- I actually had a good time.
- God carried me through.
- I grew a lot.
- I'm proud of myself.
- It was a lot, abeg.

CTA: **Reveal my 2026**

---

# 6. Memory-to-scene intelligence: regex, an LLM, or both?

**Recommendation: use a hybrid scene compiler, not just regex.**

Structured answers are easy and deterministic: a selected experience already carries a scene ID, action ID, props and caption. Custom experiences are less predictable. Students will write in Nigerian English, Pidgin, abbreviations, slang and typos. A purely regex-based approach will miss many meaningful memories. A large language model can understand the intent and map it to available scenes, but its output must be grounded in a well-defined scene catalogue.

### Recommended architecture

1. **Structured selection registry.** Each predefined answer is already linked to one or more scene IDs, actions, props, mood tags, score dimensions, captions and photo slots.
2. **Local matching first.** Maintain aliases for actual locations and actions, using normalized text, keyword regexes, spelling variations and fuzzy matching. Examples: “Yamoria”, “Iya Moria”, “Yamoriah”; “Mavi”, “Mavise”, “Mavins”; “Jaja”, “King Jaja”; “spag”; “sports cen”; “trek”, “waka”; “slippers”, “slipass”; “shege”.
3. **LLM interpretation for richer statements.** Call a suitable model for ambiguous or custom text, supplying the available scene/action catalogue. Request structured JSON describing events, location, objects, action sequence, mood, and suggested caption. A server-side key or local model inference service can be deployed through the available VPS or workstation, depending on the chosen model and workload.
4. **Validate the returned plan.** Resolve all scene and action IDs against the asset catalogue, recognize negation (“I never went to the library”), separate multiple memories, preserve uncertainty when a location cannot be identified, and show a quick preview when appropriate.
5. **Create a flexible fallback.** Unusual experiences can still be shown through a custom vignette using a relevant generic campus stage, modular props, character poses, illustrated text or the attached photograph. The exact real memory remains visible as a caption rather than being silently discarded.
6. **Compile the story.** Assemble the selected events into a meaningful route around campus. Arrange scenes by place, action and narrative rhythm, rather than rigidly assuming the events happened on a particular day. If the student provides chronology, preserve it.

### Illustrative schema

```json
{
  "memoryId": "custom-002",
  "originalText": "Person carry my slippers for Jaja, I looked everywhere",
  "location": {
    "id": "king-jaja-hall",
    "confidence": 0.98
  },
  "events": [
    {
      "action": "search_for_missing_item",
      "scene": "hostel_room",
      "props": ["slippers", "bunk_bed", "backpack"],
      "emotion": "comically_frustrated",
      "caption": "My slippers disappeared. The search began."
    }
  ],
  "tags": ["hostel", "chaos"],
  "photoIds": []
}
```

### Additional examples

| User text | Interpretation and render |
|---|---|
| “I chop for Iya Moria then play ball for sport center” | Two events: eat at Iya Moria, then play sport at Sports Centre. |
| “I didn't go library once” | Do not animate the user studying there. An amusing optional caption can reflect the explicit statement if useful. |
| “Mavins was holding my whole life together fr” | Match Mavise, food-related positive memory, render the recognizable food spot. |
| “I made a friend while waiting for shuttle at New Hall” | New Hall stop, shuttle waiting, two students meeting/waving, friendship tag. |
| “I defended my project after plenty all-nighters” | Late-night reading/work montage, project presentation scene, academic achievement. |
| “Was duped of my bedspace” | Hostel-balloting-related disappointment, thoughtful caption and relevant scene; avoid inventing an alleged wrongdoer's identity. |

Use the LLM to interpret and plan, not to fabricate experiences. The engine should be able to explain the scene mapping and let students edit it. Keep actual choices and custom text in the student's control.

---

# 7. The verdict: give people a reason to compare

The verdict is one of the biggest sharing opportunities. It should combine the student's behaviour, selected experiences and vibe into a funny cultural identity.

## Student archetypes

Create a bank of compelling results, including but not limited to:

- **Nepo Energy**: soft-life, enjoyment, treated themselves, social campus spots. This is an affectionate fictional vibe, not a claim about family income.
- **Certified Shege Survivor**: queues, trekking, cancelled lectures, hostel wahala, persistence.
- **Academic Weapon**: reading, assignments, meaningful academic achievement and late-night study.
- **Minister of Enjoyment**: social events, good food, sports, chill spots.
- **New Hall Diplomat**: New Hall food and hostel memories, shuttle and social habits.
- **Hostel Historian**: rich hostel stories, roommates, midnight gist, missing items.
- **Campus Explorer**: visited many places, tried new things, went around Akoka.
- **Lagoon Front Romantic**: selected romance and waterfront memories.
- **Akoka Entrepreneur**: side projects, business and opportunities.
- **Off-Campus Warrior**: commuting and transport memories.
- **The Ghost Student**: lighter campus/social choices, self-reported minimal participation.
- **Fresh Akokite**: recently matriculated and the campus story is just beginning.
- **Certified Akokite**: broad mixture of experiences.
- **Soft Life Scholar**: academic and enjoyment indicators both strong.
- **Main Character**: a balanced mix of memorable stories, friendship and personal milestones.

Each result has unique phrasing, a distinct animated hero pose, a visual treatment, stronger associated scenes and a humorous description. Let users see how their choices led to the vibe. Use sensitivity around private experiences and avoid equating missing memories with failure.

## Playful statistics

People love stats because they make a result feel specific. Create two layers:

1. **Real, computed personal counts**, such as number of selected memories, number of distinct food spots, places visited according to choices, hostel(s) lived in, types of campus activity, uploaded photos, or answers to frequency questions.
2. **Clearly playful WRAP estimates**, derived from a scoring system rather than presented as verified university-wide data. These can be extremely funny.

Suggested stats:

- Shege Index: 94/100.
- Academic Weapon Energy: 88/100.
- Trekking Credentials: 97/100.
- Food Lover Score: 73/100.
- Nepo Energy: 84/100.
- Hostel Survival: 91/100.
- Main Character Score: 96/100.
- Enjoyment Level: 92/100.
- “Top 1% of enjoyment ministers (WRAP vibes ranking).”
- “Your unofficial degree: B.Sc. in Shege Management.”
- “A suspected 93% chance of saying ‘next semester I'm locking in’.” Frame this as a joke, not a genuine prediction.

Make the playful nature clear with a small label such as **WRAP vibes, not real campus statistics** in the result panel. The point is to make a funny shareable verdict, not mislead people with an invented measured percentile. You can use rich, entertaining animations and percentile-style badges within that fictional system.

### Suggested scoring design

Each selected memory contributes weighted points to one or more dimensions: academic effort, resilience, enjoyment, social life, exploration, comfort, and hostel stories. Questions with explicit frequency adjust the weight. Normalize each dimension using the applicable questions, so a fresher or commuter is not disadvantaged by categories irrelevant to them. Use a deterministic mixed profile to determine the archetype.

For example:

- “Read overnight”: academic effort + resilience.
- “Spent time at Lagoon Front”: social life + exploration.
- “Lost charger in hostel”: hostel story + resilience.
- “Ate at several different spots”: food-related enjoyment + exploration.
- “Got an internship”: academic/career achievements.
- “Matriculated”: fresher context.

Prioritize a recognizable description over a technically elaborate scoring engine. The result should be entertaining, easy to understand and plausibly connected to the memories the user selected. Use multiple possible lines per archetype so results feel fresh.

---

# 8. The final reveal: turn their year into a film

This should be the visual climax. First reveal a polished sequence of interactive story panels, then the student's personalised film and result card. The film must show their selected character performing the actual selected experiences. Do not collapse a rich set of memories into three generic clips.

## Narrative architecture

The film compiles from the student's memories. Length can adapt to the number of memories and pictures. Offer an optional shorter share cut and a fuller recap. Let the student review, reorder or remove memories before generation if they wish.

### Example final video: one believable student's 2026

Assume a returning 200-level student actually selected these memories: stayed in King Jaja Hall, arrived for an 8am lecture that was cancelled, trekked after waiting for a shuttle, ate at Iya Moria, lost a charger, played basketball at Sports Centre, made friends, spent time at Lagoon Front, and added photographs of friends. Their chosen avatar is the lead character throughout.

Illustrative 45-second shareable edit, with an adaptive full-length cut for richer memory sets:

| Time | Cinematic action and camera | Exact sample on-screen caption |
|---|---|---|
| 00:00–00:04 | Begin above the lagoon and actual campus skyline, with the Senate House in view. The camera sweeps toward Main Gate. Descend to reveal the chosen avatar walking into Akoka. | **Welcome to my 2026.** |
| 00:04–00:09 | Follow the character rushing through the actual faculty/classroom entrance to an 8am lecture. They find the classroom empty, check their phone and react with comic disbelief. | **8am lecture. I came. The lecturer didn't.** |
| 00:09–00:14 | Transition through the real campus road network. Show a recognizable white electric shuttle, the character opting to walk, and an aerial shot of the journey toward New Hall. | **UNILAG should give me a certificate for trekking.** |
| 00:14–00:19 | Fly into the actual Iya Moria model. Show the character ordering, receiving and eating a meal. A close-up of the food and their satisfied expression supplies the punchline. | **At least Iya Moria understood me.** |
| 00:19–00:25 | Cut to the recognizable King Jaja Hall exterior, then its hostel room. The avatar searches a bunk bed, backpack and cupboard, searching for the missing charger. Friends react in the background. | **My charger disappeared in Jaja. Investigation still ongoing.** |
| 00:25–00:30 | Travel to Sports Centre and show the character playing basketball and celebrating with friends. | **School no be everything.** |
| 00:30–00:36 | Switch from the funny montage to warm golden-hour Lagoon Front. The character sits with friends. Real uploaded photos emerge as carefully composed snapshots, then momentarily fill the screen. | **And somehow, I found my people.** |
| 00:36–00:45 | Circle the hero character. Pull back from the lagoon to reveal the campus glowing at dusk. Animate the personalized verdict, actual selected-memory counts and playful scores. End on a visually striking result screen and the actual product URL. | **PROFESSIONAL AKOKITE** followed by **That's my 2026. What does yours look like?** |

The example's precise captions belong only to the example input. Captions, camera, actions, route, prop choices, photos and verdict must respond to each user's selected memories. This is a miniature movie starring the student, not a slideshow of answers, a timetable, or the same generic film with a few words replaced.

A fresher will have a fundamentally different film from a commuter, academic-focused student, hostel resident, graduate, or social butterfly. Choose the pacing and camera language that fit their actual year. Put the funniest moments first or between warmer moments, and build towards a satisfying emotional and humorous ending.

### The closing reveal

Example of one student's result:

> MY UNILAG 2026  
> PROFESSIONAL AKOKITE  
> Small academics. Plenty trekking. Maximum character development.  
> Shege Index: 94/100  
> Academic Energy: 72/100  
> Enjoyment Level: 89/100  
> Nepo Energy: 38/100  
> Label: **Unofficial vibes-based statistics**.
>
> That's my 2026.  
> What does yours look like?  
> UNILAG WRAP 2026 · [actual URL]

Use the user's selected avatar, a hero campus view and optional chosen photo as the composition. The visual verdict should be distinctive and collectible, not a report card. The example scores are fictional entertainment values, while actual counts are derived from selections.

### Copywriting system

Write punchlines the way a UNILAG student would naturally describe a year to a friend. Be specific about the experience they selected. Use Nigerian English and Pidgin where it feels effortless. Some moments should be funny, some understated, and some genuinely emotional. One short, strong caption per beat is usually more effective than explanatory paragraphs. Let the animation complete the joke.

| Actual selected experience | Example caption |
|---|---|
| Lost a charger in the hostel | My charger left Jaja before I did. |
| Cancelled lecture | Came all the way to school for absolutely nothing. |
| Frequent Main Library visits | At this point, the library should know my name. |
| Frequent Iya Moria visits | Iya Moria saw more of me than some lecturers. |
| Last-minute reading | Academic weapon. Activated during emergencies. |
| Fell in love | Apparently, I didn't come to UNILAG for academics alone. |
| Newly matriculated | Just entered Akoka. Already have stories. |
| Made meaningful friendships | The best part of school wasn't always school. |
| Graduated | Akoka, it's been a journey. |
| Trekked often | UNILAG should give me a certificate for trekking. |
| Played sports with friends | School no be everything. |

Write frequency jokes only when the student explicitly selected a frequency or context that supports them. Generate new captions from the actual memory where appropriate, rather than forcing these examples onto every person.

Every selected memory should appear somewhere in the full experience, either as a recognizable animated action, a meaningful photo/caption beat, or a compact montage detail. Customize narrative pace and scene duration based on how much the student shares. A sparse selection should still produce a beautiful, honest short film. The 45-second example is an illustration, not a mandatory limit.

### Camera and rendering

- Use a real 3D animated camera path linked to the actual campus layout.
- Mix high aerial/diorama shots, ground-level campus shots, animated character closeups, sweeping transitions, warm light, and dramatic finale.
- Show actual selected avatar consistently across scenes. Maintain its appearance, outfit and accessories.
- Match the camera to the action and location. If the student selects Iya Moria, show Iya Moria. If they pick Moremi, show the recognisable Moremi entrance/interior rather than swapping it for a random building. If they went to Sports Centre, animate the action selected there.
- Make motion, character acting, editing and subtitles intentional. Ensure the story remains understandable when shared without audio.
- Produce a high-resolution portrait master for social sharing, and optionally landscape or square variants as appropriate.
- Support both a quick preview and a production-quality render, using the GPU for the final hero experience.

---

# 9. The shareable result and virality loop

Create a striking result card in addition to the film. It should feature:

- UNILAG WRAP 2026.
- The student's selected avatar or optional chosen picture.
- A recognisable campus hero scene.
- Their archetype/verdict in large readable type.
- The most fun three or four stats.
- Their own memorable line.
- The actual creation URL or a scannable link placement that does not clutter the design.

### Sample result

**CERTIFIED SHEGE SURVIVOR**

Omo, UNILAG tried you. You still came out smiling.

Shege Index: 94/100  
Trekking Credentials: 97/100  
Food spots: 4 selected  
Unofficial degree: B.Sc. Shege Management

From Jaja to Iya Moria, the memories were undefeated.

**UNILAG WRAP 2026**  
MAKE YOURS: [URL]

The user's pictures should look integrated, not pasted on top of an unrelated background. Give the user the option of a funny hero card and a more nostalgic photo-led card.

### Sharing functionality

- **Share my WRAP**: invoke the platform share sheet when supported.
- **Send video**: provide the actual generated MP4 for a phone's sharing or download workflow.
- **Save video** and **Save picture**: reliable, accessible downloads.
- **Copy link** and **copy caption**: make sharing easy even on browsers without direct file sharing.
- **Short share cut**: create an engaging quick version for Status and social platforms, alongside the full film.
- **Compare with a friend**: a share prompt such as “What kind of Akokite were you?”

A creator can also choose to generate a shareable personal result link, if desired, with an explicit choice about which memories, pictures and verdict are public. The default invitation links to the creation experience. A retrospective hostel or campus place can be shown when the student chooses; do not expose current location or future whereabouts.

### Launch message

> Omo, I made UNILAG WRAP 2026 😂  
> How was your 2026 at UNILAG? 😂  
> Your year at Akoka, brought to life. Pick what actually happened to you this year, watch your own film and find out what kind of Akokite you were.  
> Wrap your year: [LINK]

Make the Open Graph preview a beautiful aerial or gate/character hero image. Ensure link previews communicate the concept instantly.

Seed the experience with actual students across different faculties, levels, hostels and communities. Encourage students to share their videos and verdicts naturally. Campus creators, course groups, hall communities, student society groups and friends are excellent initial distribution channels. The product will be its own advertisement if the film and archetype are sufficiently appealing.

---

# 10. Recommended technical architecture

The creator has GPU resources, a workstation and a VPS. Choose a production pipeline that takes advantage of these capabilities. A high-quality rendering pipeline separates the interactive web view from the production film rather than forcing a mobile browser to do all high-resolution film work.

## Components

| Layer | Proposed role |
|---|---|
| Web application | React/Next.js or an equally suitable TypeScript framework, mobile-first, scroll-driven 3D landing page, questions, photo uploads, preview and result screens. |
| Interactive 3D | Three.js or React Three Fiber, optimized GLB/glTF models, campus map scene, lightweight avatar animation, camera rails, responsive quality tiers. |
| Blender production assets | Master campus .blend, modular location interiors, original character rigs, props, action library, camera library, light rigs and reusable title compositions. |
| Memory interpreter | Deterministic choice mapping, local text matching, LLM-assisted interpretation for custom text, structured scene plan validation. |
| Backend | Deploy a suitable API on the available VPS for session/job creation, optional photo uploads, structured LLM requests, render job status, and generated output delivery. |
| Render queue | Store structured render jobs with explicit state and progress. Redis/queue service or another robust equivalent is appropriate. |
| GPU worker | Headless Blender controlled using Python and the scene plan. Render on the creator's GPU-capable machine or a GPU server, securely connected to the VPS's job queue. Benchmark against the available hardware. |
| Video assembly | Composite rendered frames, captions, cards and user photos with Blender compositing and/or FFmpeg. Encode a compatible MP4 master and share cut. |
| Storage | Store rendered outputs and optional media using a suitable storage solution on the VPS or object storage. Use scoped job media access and clean up temporary job data according to the chosen retention approach. |
| Result generation | Compute verdict and playful stats from structured choices; build a shareable image using the same visual system as the film. |

A VPS can handle serving, job orchestration, LLM API calls and storage even if its CPU/GPU is not ideal for Blender rendering. Let the GPU workstation render the heavy jobs while the VPS stays responsive. If there is a GPU on the deployment server, choose whichever worker arrangement performs best.

## Example project organization

```
unilag-wrap-2026/
  web/
    app/
    components/
    experience/
    landing/
    result/
    share/
  api/
    memories/
    sessions/
    render-jobs/
    uploads/
    results/
  engine/
    campus-config/
    memory-registry/
    interpreter/
    archetypes/
    scene-compiler/
  blender/
    campus/
    location-scenes/
    characters/
    rigs/
    actions/
    props/
    lighting/
    cameras/
    scripts/
    references/
  worker/
    job-runner/
    render/
    composite/
    encode/
  assets/
    maps/
    web-models/
    stills/
    previews/
  docs/
```

## Scene registry design

Each location should have a stable ID and associated campus coordinates, exterior asset, optional interior asset, references, camera paths and available actions. Each action owns a character animation with interaction markers, prop requirements and possible emotional variants. The scene compiler selects from these combinations.

An example:

```json
{
  "sceneId": "iya-moria",
  "displayName": "Iya Moria",
  "cameraPaths": ["approach", "counter", "dining-closeup", "transition-out"],
  "actions": ["arrive", "order-food", "eat", "takeaway", "share-with-friend"],
  "props": ["amala-plate", "food-tray", "table", "chair"],
  "photoSlots": ["table-photo", "memory-card"],
  "lightingVariants": ["day", "golden-hour", "night"]
}
```

The project benefits from modularity. Build one reusable, original campus world and a scalable library of scenes, actions and costumes. This makes it practical to keep adding real experiences and support other universities later if the creator chooses.

## Renderer pipeline example

1. User confirms avatar, memories, photos and mood.
2. Backend validates the story and returns an instant summary, verdict and low-latency scene preview.
3. The profile compiles into a JSON storyboard (scene/action/camera/lighting/photo/caption).
4. The GPU worker assembles the relevant Blender scenes, instantiates the avatar and actions, inserts photos, selects paths, and renders image sequences.
5. FFmpeg or Blender composites captions, transitions and result cards; exports MP4 with broadly compatible encoding and the result PNG/JPEG.
6. UI shows useful progress. The preview and result card remain accessible while the higher-resolution movie is rendering.
7. User previews the output, optionally regenerates an edited selection, and shares or downloads the file.

Support concurrent render jobs with queue management, cached environment passes where practical, sensible output storage and a worker-recovery strategy. Render job errors should be recoverable, with a clear message and working result image or preview. For launch, benchmark several realistic full-film jobs on the intended GPU to decide rendering presets, queue concurrency and how many simultaneous users the system can serve. Choose architecture from observed throughput rather than an assumed hardware limit.

## Media handling and sharing

Handle user-uploaded photos with standard format validation, correct orientation, image cropping and image size optimizations. Let students choose what goes into the export and link. Validate inputs and uploads, isolate render jobs and don't execute user text as code. Keep secrets server-side. Users should be able to share their own result, review the actual media file, and save it without confusion.

Use a widely compatible MP4 encoding (e.g. H.264/AAC-compatible container where appropriate; a silent video can omit an audio track) and high-quality image exports. Test mobile playback and native share sheet support. Where direct sharing is unavailable, offer the download and copy-link experience.

---

# 11. The quality standard and development plan

Build toward the complete creative vision, rather than treating this as a time-boxed landing page demo. The following is a suggested production order, not a limit on what Claude may build:

### Foundation

Gather reference images, maps, verified place names and real campus geography. Establish the art direction and prototype a recognisable aerial overview and gate.

### World production

Build the terrain, roads, shoreline, recognizable campus architecture, hostel complexes, food spots, shuttle vehicles, sports facilities, interiors, vegetation and distinct characters. Design visual reference comparisons for the prominent locations.

### Experience production

Create the scroll-driven landing page, avatar selection, all memory chapters, contextual follow-ups, personal photo gallery, custom text experience, and live scene responses. Make the flow engaging and pleasant on a phone.

### Intelligence and storytelling

Implement memory mappings, the custom-text interpreter, scene compiler, scoring, archetype selection, persona-specific descriptions, full story montage and short cut.

### Render and distribution

Integrate the GPU rendering worker and VPS orchestration. Generate high-quality results, video exports, card designs and attractive link previews. Test actual output on Android, iPhone and desktop.

### Creative review

Invite current Akokites to play through the experience and compare the actual references with the 3D results. Pay particular attention to familiar food spots, shuttle appearance, hostel culture, campus layout, everyday language, funny results and the emotional ending. Collect input from students who live in different halls, commute or recently matriculated. Improve places and experience choices from that feedback.

The success criterion is a satisfying digital piece of Akoka, not simply a checklist of functionality. Aim for people to recognize the campus, laugh at their verdict, admire their film, and want their friends to make one.

---

# 12. What matters most

Imagine the result being posted to WhatsApp in the middle of the holiday season. A friend is scrolling through Status and sees an animated miniature version of their university. It is immediately identifiable: Main Gate, Senate House, electronic shuttle, Moremi or Jaja, Iya Moria, Sports Centre and Lagoon Front. Then they see a familiar face or picture, funny stats, and a verdict that actually feels like the person who shared it.

They want to know how to make their own.

That is UNILAG WRAP 2026.

Create a compelling, full-featured project. Use the actual maps, photos, GPU and deployment resources. Make the 3D faithful, the interface intuitive, the questions culturally specific, the film personal, and the final output delightful enough that people will want to share it for the plot.
