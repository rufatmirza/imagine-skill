# What changes with the subject

The rounds, the review and the deck are the same for everything. This file says what is different. `brief.md` names one subject. A run about two things (a lamp and its page) takes the one the decision is about.

The orchestrator reads the whole section and writes `mock.md` from it. Studios, reviewers and card writers read it for "The picture", "Usable means" and "Buildable means". A tool that a section asks for and that is not there: make it, put it in `<fit>/tools/`, and prove it once before the studios start.

## `app`: an app or a website

- **Today:** a real screenshot of every screen and main state.
- **The picture:** the real screen with the idea in it (`sketch.py start`, `cut`, `shoot`).
- **Ask also:** for which people (new, daily, gone for a month) and for which version.
- **Usable means:** one hand, ten seconds, no explanation, also on the hundredth day.
- **Buildable means:** on its platform, with content and data that will exist.
- **Small fixes:** yes.
- **A watch app, a widget, a TV app:** list in the brief every place it lives (the app, the watch face, a notification, a tap on the wrist). Usable means two seconds with the arm up, and the other hand is often busy.
- **Only one person uses it** (a tool the owner made for themselves): do not invent ten strangers. The ten "people" are ten moments of that one person: tired, on a train, after a week away, a day with bad news.

## `object`: a 3D print, a lamp, furniture, a vase

- **Today:** renders and photos of the thing from the front, the side and behind, lit and unlit for a lamp, and its real size in cm. A new object has no today: `today` is `none`, the card has only the idea's panels.
- **Read first:** how the owner makes things: the printer or workshop, its largest size, the materials, how parts are joined, how a lamp is wired. It goes into `target.md` as facts. What the owner likes does not.
- **The picture:** the object in a real room, with a paperback (20 cm) or a cup next to it, because these pictures always draw things too big. **A lamp is shown twice from the same angle: off by day and lit in the evening.** No words in it.
  - The shape or the shadow must be true: Blender, if it is installed. Write one script that renders a model from a fixed angle. One render at a time, so all studios share the queue.
  - Rooms, hands, materials: an image generator, if the owner has one connected. Set a spending limit for each studio and write it into `mock.md`. Give the last picture as reference for the next one, or the object changes.
  - Neither is there: a clean drawing in HTML and SVG from two sides, with the size on it.
  - **Nothing personal goes to a picture service:** not the owner's name, not an address, not a logo with a full name, not a photo of their home.
- **Ask also:** what it is for (their home, a gift, for sale), how big, and whether it may need parts that have to be bought.
- **Usable means:** it stands, lights, holds or opens every day without care, and is still good to look at after a year. Dust, a cable, a bulb to change.
- **Buildable means:** the owner's tools, their size and their materials, parts that lock together, nothing hair thin. A picture that shows marble or a glow with no source is a lie, and fails.
- **Small fixes:** none for a new object. For one that exists: a loose part, a visible cable, a sharp edge.

## `logo`: a logo, an app icon, a mark

- **Today:** the logo there is, on the same sheet as all the others.
- **The picture:** one sheet for everybody, so nobody wins by presentation: big, on a home screen among other icons, in store search, at 60, 40, 29 and 20 px, in a circle, on black, without colour. Write one script that makes this sheet from an SVG. Shapes only, no live text and no pictures inside the mark.
- **Ask also:** what must stay (a colour, a letter, the name) and where it will be seen most.
- **Usable means:** somebody finds it at 29 px among other icons, and still knows it without colour.
- **Buildable means:** clean vector shapes, and no mark that belongs to somebody else. Say so when it looks like one you know.
- **Small fixes:** none.
- The finished files are made after the pick.

## `store`: a store page, a listing, keywords

- **Today:** what is live now, as a stranger meets it: the search result, the product page, every screenshot, the words. Take it from the store, not from the project's folder.
- **The picture:** at the store's real size, shown at the size people meet it, in search or on the page. If the point is lost at that size, it is not an idea for a store page. Look up the store's current picture sizes and write them into `mock.md`.
- **Ask also:** which countries and languages, and what to win (seen more, opened more, installed more).
- **Usable means:** a stranger knows in two seconds what the app does.
- **Buildable means:** the store allows it, and the app really does what the picture says.
- **Small fixes:** yes.
- **Words and keywords are the cards an owner understands least.** Show two columns, "In the store today" and "With your yes". Strike out only words that are live now. For every word that goes, say why (over the limit, no installs, already in the title), and for every new one its proof, if there is one: how many search it, and where the app stands today. Show the limit next to the count ("106 of 100: something has to go").

## `social`: Reels, posts, carousels

- **Today:** the last ten posts of that account and what the owner said about them.
- **Read first:** everything already made and every open idea goes into `<fit>/fit/also.md`. What the owner likes stays out of the brief.
- **The picture:** a strip of 3 to 5 vertical frames, 360 x 640 each, first second on the left, under each one short line: the second, and what is heard. The first frame must stop a thumb on its own. The words on screen are the real words, in the real language. App screens are real captures, never drawn again.
- **Ask also:** which account, which language, who can be filmed and what may be spent.
- **Usable means:** it works with the sound off, and somebody sends it to a friend.
- **Buildable means:** with the people, places and app screens the owner has, in one day.
- **Small fixes:** none.
- The Reel itself is made after the pick.

## `other`: a book, a poster, packaging, a place, activities

- **Today:** the thing as people meet it: pages, a photo, the plan of a day.
- **The picture:** the thing in use, not a diagram of it. A book is shown closed and open on a table, with five to eight real openings below. An activity is shown as the moment people will talk about, with who does what.
- **Ask also:** who it is for, what it may cost, and the day it must be ready.
- **Usable means** and **Buildable means:** write one line each into `mock.md` before the studios start. If you cannot, you do not know the subject well enough yet: read more first.
- **Small fixes:** only when something exists already.
