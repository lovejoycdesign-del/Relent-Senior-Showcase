/* RELENT exhibition inventory.
   Drop real files in by editing the strings below. Empty media stays unlabeled
   as playable. Do not point video or audio at a file that is not in this project.

   video: "media/commercial.mp4"
   audio: "media/soundscape.mp3"
   images: [{ src, alt, caption }]
   status: "on-view" or "in-production"
   statusLabel: "On view" or "In production"
*/
const WORKS = [
  {
    id: "01",
    title: "Promotional Graphic Design",
    category: "Graphic Design / Branding",
    status: "on-view",
    statusLabel: "On view",
    summary: "Three posters that put the word, the prayer, and the standard in public.",
    description: [
      "These sheets are how RELENT introduces itself before a visitor reaches the room. Each one holds the same black field and the same cream voice, then applies a different pressure.",
      "The acceptance study uses a distressed wordmark, a red drip, and an upward-looking face crossed by red writing. It is marked MMXXIV and credited to Lovejoy Visuals. The globe study binds a wireframe world in barbed wire and is marked 2027. The standard study clears the field down to a dry-brush ring and the line the exhibition is built on.",
      "Red is not decoration. It shows up only where the message has to cut."
    ],
    purpose: "To establish a visual identity strong enough to carry a philosophy, a clothing collection, a projection, and a room.",
    medium: "Digital graphic design, typography, and image editing.",
    techniques: "Distressed type, high-contrast portraiture, dry-brush marks, and a restricted poster palette.",
    software: "Adobe Photoshop and Adobe Creative Cloud.",
    philosophy: "The posters put acceptance in public. The prayer sits with the wordmark because the standard is not denial. It is the decision to see what has already happened and still move.",
    images: [
      {
        src: "images/exhibition/poster-acceptance.png",
        alt: "Promotional poster with a distressed RELENT wordmark dripping red, an upward-looking face, red gestural writing, the Serenity Prayer, and MMXXIV.",
        caption: "Acceptance study. Distressed wordmark, face, and prayer. Marked MMXXIV. Created by Lovejoy Visuals."
      },
      {
        src: "images/exhibition/poster-globe.png",
        alt: "Promotional poster with a wireframe globe wrapped in barbed wire, the Serenity Prayer, and the year 2027.",
        caption: "Globe study. A world bound in wire, with the prayer and the year 2027."
      },
      {
        src: "images/exhibition/poster-standard.png",
        alt: "Promotional poster with a clean RELENT wordmark, a dry-brush ring, the line More than clothes. It's a standard, and the year 2027.",
        caption: "Standard study. The tagline, a dry-brush ring, and the year 2027."
      }
    ],
    video: "",
    audio: "",
    embed: "",
    links: [],
    pending: ""
  },
  {
    id: "02",
    title: "The RELENT Clothing Collection",
    category: "Fashion / Wearable Art",
    status: "in-production",
    statusLabel: "In production",
    summary: "The philosophy cut into garments. Photographs of the clothes are not in this archive yet.",
    description: [
      "The clothes are one physical expression of the exhibition. They are not the whole of it, and this page is not a store.",
      "The collection is planned for the room on people, or on mannequins if that is how the installation has to work. The working catalog names seven pieces: the Forever Searching hoodie, the Relent work shirt, the Forever Searching sweatpants, the Forever Searching shorts, the Relent x BD sweatsuit, the Built Different cap, and the Built Different beanie.",
      "Those garments are not pictured here. The photographs have not been placed in the exhibition folder, so this page will not invent them. A separate catalog prototype remains in the project for the names, sizes, and production notes."
    ],
    purpose: "To move the identity off the screen and onto a body, so the standard is something a person can carry.",
    medium: "Fashion, physical production, graphic design, and wearable art.",
    techniques: "Graphic application on garments, heavyweight streetwear construction, and styling for a live room.",
    software: "Adobe Photoshop for the graphics applied to the clothes. The garments themselves are physically produced.",
    philosophy: "Wearing the work is another way of accepting the story and still showing up. The garment carries the thesis. It does not replace it.",
    images: [],
    video: "",
    audio: "",
    embed: "",
    links: [{ href: "shop.html", label: "Open the catalog prototype" }],
    pending: "Garment photographs have not been added to this archive. Nothing on this page pretends to show the clothes."
  },
  {
    id: "03",
    title: "RELENT Promotional Commercial",
    category: "Videography / Cinematography",
    status: "in-production",
    statusLabel: "In production",
    summary: "A directed commercial for the exhibition. The cut is not in the archive, so there is no player.",
    description: [
      "This work is a commercial Lovejoy records, edits, and directs for the exhibition. It is built to use cinematography, editing, visual storytelling, and sound as one piece.",
      "The film has not been added to this website. When the file is placed in the inventory, a player will appear in this frame. Until then, the frame stays empty on purpose."
    ],
    purpose: "To give the exhibition a moving invitation: a short, directed picture of the world RELENT is building.",
    medium: "Videography and cinematography.",
    techniques: "Directing, camera, editing, visual storytelling, and sound.",
    software: "Adobe Premiere Pro and Adobe After Effects.",
    philosophy: "A poster states the standard. The commercial has to prove the standard can hold a person's attention over time.",
    images: [],
    video: "",
    audio: "",
    embed: "",
    links: [],
    pending: "The commercial has not been added. There is no video to play."
  },
  {
    id: "04",
    title: "Kinetic Typography",
    category: "Motion Graphics / Animation",
    status: "on-view",
    statusLabel: "On view",
    summary: "A projection study. The alphabet arrives, RELENT drops in, a skyline rises, and the prayer resolves.",
    description: [
      "This is the time-based version of the typography sheet, built to be projected in the room. The study runs as a loop. Letters of the alphabet enter from the margins. RELENT arrives one letter at a time. Two rules draw across the frame. The word CENTURY appears. A skyline grows from the ground line. Then the Serenity Prayer settles underneath.",
      "The same sequence exists on a black field and on a bone-white field. What changes is the ground. The ceremony of the type does not.",
      "The stills below are the print sheets of that same composition. They are not a substitute for the motion. They are the score the projection performs."
    ],
    purpose: "To turn the exhibition's language into a projection, so visitors watch a sentence get built instead of only reading it.",
    medium: "Motion graphics, animation, typography, and projection.",
    techniques: "Letter-by-letter reveals, sequenced line work, a rising skyline, and a timed prayer, looped for a gallery wall.",
    software: "The study on this page is built in HTML, CSS, and JavaScript so it can run in a browser and on a projector. The thesis proposal also names Adobe After Effects for the kinetic work.",
    philosophy: "You watch something arrive that you do not get to edit: the letters, the skyline, the prayer. Staying for it is the point. Relenting, here, is a duration.",
    images: [
      {
        src: "images/Relent-type-poster-negative.png",
        alt: "Black typography poster with white RELENT lettering, the alphabet along both margins, the word CENTURY, a white skyline, and the Serenity Prayer.",
        caption: "Black-field typography sheet. The still of the projection study."
      },
      {
        src: "images/relent-type-poster.png",
        alt: "White typography poster with black RELENT lettering, the alphabet along both margins, the word CENTURY, a black skyline, and the Serenity Prayer.",
        caption: "Bone-white typography sheet. The same composition on the opposite ground."
      }
    ],
    video: "",
    audio: "",
    embed: "kinetic.html",
    embedTitle: "Kinetic typography projection study for RELENT, on a black field",
    links: [
      { href: "kinetic.html", label: "Open the black-field study" },
      { href: "kinetic-white.html", label: "Open the bone-white study" }
    ],
    pending: ""
  },
  {
    id: "05",
    title: "The RELENT Magazine",
    category: "Editorial Design / Digital Publishing",
    status: "in-production",
    statusLabel: "In production",
    summary: "A multi-page magazine for the exhibition. No spreads are in the archive yet.",
    description: [
      "The magazine is the exhibition in a form a visitor can hold. It is planned as a multiple-page sequence of typography, photography, and storytelling.",
      "No spreads have been added to this site. There is no flip-through, because there are no pages to flip. When the spreads are exported, they belong in this work's image list."
    ],
    purpose: "To give RELENT a printed, page-by-page reading of the philosophy, the places, and the work.",
    medium: "Editorial design and digital publishing, intended for print.",
    techniques: "Multi-page sequencing, typographic layout, and editorial storytelling.",
    software: "Adobe InDesign and Adobe Photoshop.",
    philosophy: "Page order is an argument: where you started, what you accepted, and what you are making now.",
    images: [],
    video: "",
    audio: "",
    embed: "",
    links: [],
    pending: "Magazine spreads have not been added. There is nothing to turn yet."
  },
  {
    id: "06",
    title: "Typography Portrait",
    category: "Digital Illustration / Typography",
    status: "in-production",
    statusLabel: "In production",
    summary: "A peer's portrait built from the repeated word RELENT. The portrait is not finished. Related type sheets are on view.",
    description: [
      "The planned portrait is a peer, drawn as a silhouette made entirely from the repeated word RELENT. Language becomes a face. The face becomes a standard.",
      "That portrait is not in the archive. What is on view are two related typography sheets: the print poster and its negative. They are not the peer portrait. They are studies of the same language — RELENT, the alphabet at the margins, the word CENTURY, a skyline, and the Serenity Prayer."
    ],
    purpose: "To make a person out of language, so identity is something you can see written.",
    medium: "Digital illustration, typography, and portraiture.",
    techniques: "Repeated type used as tone and contour, silhouette, and high-contrast poster composition.",
    software: "Adobe Photoshop and Adobe Illustrator for the portrait. The sheets on view were built as vector type posters.",
    philosophy: "A person is partly made of what they repeat. Building a face from RELENT says the standard is not outside the body.",
    images: [
      {
        src: "images/relent-type-poster.png",
        alt: "White typography poster with black RELENT lettering, alphabet margins, the word CENTURY, a skyline, and the Serenity Prayer.",
        caption: "Related study, not the peer portrait. Bone-white typography sheet."
      },
      {
        src: "images/Relent-type-poster-negative.png",
        alt: "Black typography poster with white RELENT lettering, alphabet margins, the word CENTURY, a skyline, and the Serenity Prayer.",
        caption: "Related study, not the peer portrait. Black-field negative of the same sheet."
      }
    ],
    video: "",
    audio: "",
    embed: "",
    links: [{ href: "images/relent-type-poster.html", label: "Open the print sheet" }],
    pending: ""
  },
  {
    id: "07",
    title: "Baltimore: A Visual Journey",
    category: "Documentary / Digital Storytelling",
    status: "in-production",
    statusLabel: "In production",
    summary: "A short film of Baltimore places that matter to this exhibition. The film is not in the archive.",
    description: [
      "This is a short film shot on Lovejoy's own camera: places in Baltimore he considers necessary to understanding RELENT. The locations are his to name. This page does not invent them.",
      "Baltimore is the half of the story he remembers. The film is how that half gets shown without turning the city into a backdrop. The picture has not been added here."
    ],
    purpose: "To show the city that raised the work, through places the artist chose.",
    medium: "Photography, cinematography, and documentary-style filmmaking.",
    techniques: "Location filming, personal camera work, and editorial cutting.",
    software: "Adobe Premiere Pro.",
    philosophy: "You cannot change the place that raised you. You can choose how you look at it, and what you carry out of it.",
    images: [],
    video: "",
    audio: "",
    embed: "",
    links: [],
    pending: "The Baltimore film has not been added. There is no video to play."
  },
  {
    id: "08",
    title: "Growth and Acceptance",
    category: "Short Film / Narrative Storytelling",
    status: "in-production",
    statusLabel: "In production",
    summary: "A narrative short about growth and acceptance. The film is not in the archive.",
    description: [
      "This short film is the thesis in narrative form. Where the Baltimore film looks outward at a city, this one looks at the human experience the exhibition is named for: the moment a person stops fighting a fact and starts moving with it.",
      "The cut has not been added to the website. This page will not run a stand-in video."
    ],
    purpose: "To give the philosophy a story with time and consequence, not only a definition on a wall.",
    medium: "Filmmaking, cinematography, editing, and motion graphics.",
    techniques: "Directing, narrative editing, cinematography, and motion-graphic support.",
    software: "Adobe Premiere Pro and Adobe After Effects.",
    philosophy: "Accepting a struggle is not the same thing as accepting defeat. The film has to hold both truths at once.",
    images: [],
    video: "",
    audio: "",
    embed: "",
    links: [],
    pending: "The narrative short has not been added. There is no video to play."
  },
  {
    id: "09",
    title: "The Creative Direction",
    category: "Mixed Media / Visual Research",
    status: "in-production",
    statusLabel: "In production",
    summary: "Studies already in the archive are on view. The finished mood board is still being assembled.",
    description: [
      "The mood board is the visual research for the whole room: textures, type, images, and influences gathered into one field of traditional and digital making. The finished board is not in the archive yet.",
      "What can be shown now are studies that already steer the direction. Three promotional posters. The typography sheet and its negative. The bone-white face silhouette from the Forever Searching garment graphic. Together they hold the palette, the prayer, the skyline, the face, and the rule that red is rare.",
      "These are research materials. They are not a completed mood board, and they are not photographs of a finished installation."
    ],
    purpose: "To make the decisions visible: why the room is black, why the type is this large, why the face looks up, and why the prayer is in the work.",
    medium: "Digital collage, mixed media, and visual research.",
    techniques: "Collection, comparison, restriction of palette, and testing type against image.",
    software: "Adobe Photoshop and related design tools.",
    philosophy: "Direction is a form of acceptance. You look at everything that could be in the room, and you keep the few things that tell the truth.",
    images: [
      {
        src: "images/exhibition/poster-acceptance.png",
        alt: "Acceptance poster with a distressed RELENT wordmark, a face, and red writing.",
        caption: "Research study. Acceptance poster."
      },
      {
        src: "images/exhibition/poster-globe.png",
        alt: "Poster of a wireframe globe wrapped in barbed wire.",
        caption: "Research study. Globe and barbed wire."
      },
      {
        src: "images/exhibition/poster-standard.png",
        alt: "Poster with the RELENT wordmark, a dry-brush ring, and the exhibition tagline.",
        caption: "Research study. The standard."
      },
      {
        src: "images/face-silhouette.png",
        alt: "Bone-white high-contrast face looking upward, a silhouette study from the Forever Searching garment graphic.",
        caption: "Face silhouette from the Forever Searching garment graphic. A study, not a portrait of a named sitter."
      },
      {
        src: "images/Relent-type-poster-negative.png",
        alt: "Black typography poster with white lettering, a skyline, and the Serenity Prayer.",
        caption: "Typography study used as direction for type, skyline, and prayer."
      }
    ],
    video: "",
    audio: "",
    embed: "",
    links: [{ href: "display.html", label: "Open the silhouette study" }],
    pending: ""
  },
  {
    id: "10",
    title: "The RELENT Soundscape",
    category: "Digital Audio / Sound Design",
    status: "in-production",
    statusLabel: "In production",
    summary: "A soundscape about growth at Bowie State. No recording has been added, so nothing here will play.",
    description: [
      "The soundscape is for the story of growth as an artist at Bowie State University. Sound is the part of the exhibition a visitor cannot look away from, because there is nothing to look at. It fills the room the projections do not.",
      "No audio file has been provided. This page does not include a player, a waveform, or a stand-in tone. When the recording is added to the inventory, play and pause will appear here."
    ],
    purpose: "To add a sensory dimension the walls cannot carry, and to let the story be heard as well as seen.",
    medium: "Digital audio, sound design, and audiovisual composition.",
    techniques: "Composition intended for a gallery, sitting with projection and picture.",
    software: "To be named when the recording is added. The file slot is ready in this inventory.",
    philosophy: "Some things you accept are not visible. The soundscape is the place those truths go.",
    images: [],
    video: "",
    audio: "",
    embed: "",
    links: [],
    pending: "No recording has been added. This page will not play sound."
  },
  {
    id: "11",
    title: "The Digital Experience",
    category: "Web Design / UI/UX / Interactive Media",
    status: "on-view",
    statusLabel: "On view",
    summary: "This website. The exhibition, extended past the room, and built to open from a phone inside the gallery.",
    description: [
      "The eleventh work is the site you are on. It is the part of the exhibition that can leave the room. A QR code on the contact page points at whatever address this site is being served from, so a phone in the gallery can open the same archive.",
      "The visit is organized as an entrance, the philosophy, the artist, eleven works, the physical experience, the research, the exhibition facts, and a way to write back. Every artwork is read from one inventory. A film, a photograph, a magazine spread, or the soundscape can be dropped in without rebuilding the pages.",
      "What is not finished is labeled in production. What is not here is not faked. The interface is dark, typographic, and built to be used standing up: large type, a numbered index, keyboard movement between works, and a layout that holds on a phone."
    ],
    purpose: "To extend RELENT past the physical gallery and to make every other work reachable from one honest archive.",
    medium: "Web design, user interface design, user experience design, and interactive media.",
    techniques: "Editorial layout, exhibition wayfinding, responsive galleries, media slots, and QR access.",
    software: "Hand-coded in HTML, CSS, and JavaScript. The thesis proposal names Figma for interface planning.",
    philosophy: "A website is a digital manifestation of a real-world ideal. This one manifests a standard: accept the story, then build forward. The unfinished works stay visible, because hiding them would break the thesis.",
    images: [],
    video: "",
    audio: "",
    embed: "",
    links: [
      { href: "philosophy.html", label: "Read the philosophy" },
      { href: "gallery.html", label: "Return to the index" }
    ],
    pending: "",
    plate: "You are standing in the eleventh work."
  }
];
