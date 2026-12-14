// RELENT Magazine 2.0 — 12-page saddle-stitch issue.
// Does NOT open or edit RELENT Magazine — Final.
#target indesign

(function () {
  var LOG = [];
  function log(s) { LOG.push(String(s)); }
  function flushLog() {
    try {
      var lf = new File("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/Magazine_2.0/build-log.txt");
      lf.encoding = "UTF-8";
      lf.open("w");
      lf.write(LOG.join("\r\n"));
      lf.close();
    } catch (eFlush) {}
  }

  try {

  var root = Folder("C:/Users/LJ Chirombo/Development/RELENT Senior Showcase/Magazine_2.0");
  var assets = Folder(root.fsName + "/Assets");
  var pagesDir = Folder(root.fsName + "/Pages");
  var prevDir = Folder(root.fsName + "/Previews");
  if (!pagesDir.exists) pagesDir.create();
  if (!prevDir.exists) prevDir.create();

  app.scriptPreferences.userInteractionLevel = UserInteractionLevels.NEVER_INTERACT;
  app.scriptPreferences.enableRedraw = false;
  app.scriptPreferences.measurementUnit = MeasurementUnits.POINTS;

  var bebas = app.fonts.itemByName("Bebas Neue\tRegular");
  var franklin = app.fonts.itemByName("Franklin Gothic Demi\tRegular");
  var georgia = app.fonts.itemByName("Georgia\tRegular");
  var georgiaI = app.fonts.itemByName("Georgia\tItalic");
  log("FONTS " + bebas.isValid + " " + franklin.isValid + " " + georgia.isValid + " " + georgiaI.isValid);

  var di;
  for (di = app.documents.length - 1; di >= 0; di--) {
    if (String(app.documents[di].name).indexOf("Untitled") === 0) app.documents[di].close(SaveOptions.NO);
  }

  var doc = app.documents.add();
  var dp = doc.documentPreferences;
  dp.facingPages = true;
  dp.pagesPerDocument = 12;
  dp.pageWidth = "612pt";
  dp.pageHeight = "792pt";
  dp.pageOrientation = PageOrientation.PORTRAIT;
  dp.documentBleedTopOffset = "9pt";
  dp.documentBleedBottomOffset = "9pt";
  dp.documentBleedInsideOrLeftOffset = "9pt";
  dp.documentBleedOutsideOrRightOffset = "9pt";
  doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.POINTS;
  doc.viewPreferences.verticalMeasurementUnits = MeasurementUnits.POINTS;
  doc.viewPreferences.rulerOrigin = RulerOrigin.PAGE_ORIGIN;

  var none = doc.swatches.itemByName("None");
  var near = rgb(doc, "RELENT Near Black", 8, 8, 8);
  var black = rgb(doc, "RELENT Black", 0, 0, 0);
  var cream = rgb(doc, "RELENT Cream", 232, 221, 197);
  var red = rgb(doc, "RELENT Deep Red", 142, 41, 41);
  var ivory = rgb(doc, "RELENT Warm Ivory", 245, 242, 234);
  var sand = rgb(doc, "RELENT Muted Sand", 200, 185, 155);

  var layerBg = doc.layers[0];
  layerBg.name = "Background";
  var layerImg = doc.layers.add({ name: "Images" });
  var layerText = doc.layers.add({ name: "Text" });

  var S = {};
  S.kicker = style(doc, "Kicker", franklin, 8, 10, cream, 160);
  S.kickerRed = style(doc, "Kicker Red", franklin, 8, 10, red, 180);
  S.display = style(doc, "Display", bebas, 64, 58, cream, 12);
  S.displaySm = style(doc, "Display Sm", bebas, 42, 40, cream, 16);
  S.head = style(doc, "Head", bebas, 28, 28, cream, 20);
  S.sub = style(doc, "Sub", franklin, 11, 14, cream, 80);
  S.label = style(doc, "Label", franklin, 8, 10, red, 180);
  S.body = style(doc, "Body", georgia, 9.5, 13, cream, 0);
  S.bodySm = style(doc, "Body Sm", georgia, 8.5, 11.5, cream, 0);
  S.deck = style(doc, "Deck", georgiaI, 11, 15, ivory, 0);
  S.dict = style(doc, "Dict", georgiaI, 8.5, 11, sand, 0);
  S.syn = style(doc, "Syn", franklin, 7.5, 10, sand, 40);
  S.quote = style(doc, "Quote", georgiaI, 14, 20, ivory, 0);
  S.credit = style(doc, "Credit", franklin, 7.5, 9, cream, 60);
  S.folio = style(doc, "Folio", franklin, 7.5, 9, cream, 140);
  S.tag = style(doc, "Tag", franklin, 10, 13, cream, 120);
  S.meta = style(doc, "Meta", franklin, 6.5, 8, sand, 20);

  // Ensure 12 pages
  while (doc.pages.length < 12) doc.pages.add();

  buildCover(doc.pages[0]);
  buildContents(doc.pages[1]);
  buildMeaning(doc.pages[2]);
  buildPhilosophy(doc.pages[3]);
  buildCollection(doc.pages[4]);
  buildArtwork(doc.pages[5]);
  buildVisualLanguage(doc.pages[6]);
  buildCreator(doc.pages[7]);
  buildShowcase(doc.pages[8]);
  buildColophon(doc.pages[9]);
  buildInsideBack(doc.pages[10]);
  buildBackCover(doc.pages[11]);

  var over = 0;
  var si;
  for (si = 0; si < doc.stories.length; si++) {
    if (doc.stories[si].overflows) {
      over += 1;
      log("OVERFLOW " + doc.stories[si].contents.substring(0, 40).replace(/\r/g, " "));
    }
  }
  log("OVERFLOWS " + over);
  log("PAGES " + doc.pages.length);

  var indd = new File(root.fsName + "/RELENT_Magazine_2.0.indd");
  if (indd.exists) indd.remove();
  doc.save(indd);
  log("SAVED INDD");

  try {
    var idml = new File(root.fsName + "/RELENT_Magazine_2.0.idml");
    if (idml.exists) idml.remove();
    doc.exportFile(ExportFormat.INDESIGN_MARKUP, idml, false);
    log("SAVED IDML");
  } catch (eIdml) {
    log("IDML FAIL " + eIdml);
  }

  // Digital PDF (screen)
  with (app.pdfExportPreferences) {
    pageRange = PageRange.ALL_PAGES;
    exportReaderSpreads = false;
    viewDocumentAfterExport = false;
  }
  var dig = new File(root.fsName + "/Magazine_2.0.pdf");
  if (dig.exists) dig.remove();
  doc.exportFile(ExportFormat.PDF_TYPE, dig, false);
  log("PDF DIGITAL " + dig.length);

  // Print PDF
  try {
    app.pdfExportPresets.itemByName("[PDF/X-4:2008]").name;
  } catch (ePx) {}
  var printPdf = new File(root.fsName + "/Magazine_2.0_Print.pdf");
  if (printPdf.exists) printPdf.remove();
  try {
    doc.exportFile(ExportFormat.PDF_TYPE, printPdf, false, app.pdfExportPresets.itemByName("[PDF/X-4:2008]"));
    log("PDF PRINT " + printPdf.length);
  } catch (ePrint) {
    doc.exportFile(ExportFormat.PDF_TYPE, printPdf, false);
    log("PDF PRINT FALLBACK " + printPdf.length);
  }

  // JPEG pages
  app.jpegExportPreferences.jpegQuality = JPEGOptionsQuality.MAXIMUM;
  app.jpegExportPreferences.exportResolution = 150;
  app.jpegExportPreferences.jpegExportRange = ExportRangeOrAllPages.EXPORT_ALL;
  app.jpegExportPreferences.exportingSpread = false;
  var jpgAll = new File(prevDir.fsName + "/Magazine_2.0_pages.jpg");
  // export each page individually
  var names = [
    "Cover_2.0",
    "Contents_2.0",
    "Page_02_The_Meaning_2.0",
    "Page_03_The_Philosophy_2.0",
    "Page_04_The_Collection_2.0",
    "Page_05_The_Artwork_2.0",
    "Page_06_The_Visual_Language_2.0",
    "Page_07_The_Creator_2.0",
    "Page_08_Senior_Showcase_2.0",
    "Page_10_Colophon_2.0",
    "Page_11_Inside_Back_2.0",
    "Page_09_Back_Cover_2.0"
  ];
  var pi;
  for (pi = 0; pi < doc.pages.length; pi++) {
    app.jpegExportPreferences.pageString = String(doc.pages[pi].name);
    app.jpegExportPreferences.jpegExportRange = ExportRangeOrAllPages.EXPORT_RANGE;
    var jf = new File(pagesDir.fsName + "/" + names[pi] + ".jpg");
    if (jf.exists) jf.remove();
    doc.exportFile(ExportFormat.JPG, jf, false);
    log("JPG " + names[pi] + " " + jf.length);
  }

  // Native packageForPrint signature varies by InDesign build; use Source/_package_only.jsx
  // or the manual Package/RELENT_Magazine_2.0 folder (INDD + IDML + PDFs + Links).
  log("PACKAGE see Package/RELENT_Magazine_2.0 (manual links package)");

  doc.close(SaveOptions.YES);

  flushLog();
  log("DONE");
  flushLog();

  } catch (eTop) {
    log("FATAL " + eTop);
    if (eTop && eTop.message) log("MSG " + eTop.message);
    if (eTop && eTop.line) log("LINE " + eTop.line);
    flushLog();
    throw eTop;
  }

  // ---- page builders ----
  function groundPage(page) {
    var g = page.rectangles.add();
    box(g, none);
    g.geometricBounds = [-9, -9, 801, 621];
    g.fillColor = near;
    g.itemLayer = layerBg;
  }
  function folio(page, n, label) {
    text(page, layerText, 766, 36, 782, 100, n, S.folio);
    var b = text(page, layerText, 766, 400, 782, 576, label || "RELENT", S.folio);
    b.paragraphs[0].justification = Justification.RIGHT_ALIGN;
  }

  function buildCover(page) {
    groundPage(page);
    // Face poster as full-bleed cover art field
    placeFill(page, layerImg, assets.fsName + "/Face_Poster.jpg", 0, 0, 612, 520, none);
    // Lower brand band
    var band = page.rectangles.add();
    box(band, none);
    band.geometricBounds = [520, -9, 801, 621];
    band.fillColor = near;
    band.itemLayer = layerBg;
    rule(page, layerText, 36, 536, 72, 2.5, red, none);
    text(page, layerText, 548, 36, 610, 576, "RELENT", S.display);
    text(page, layerText, 616, 36, 650, 400, "MORE THAN CLOTHES.\rIT'S A STANDARD.", S.tag);
    placeFitted(page, layerImg, assets.fsName + "/cover-graffiti.jpg", 36, 662, 300, 90, 1024, 682, cream, none);
    text(page, layerText, 760, 36, 782, 360, "SENIOR THESIS EXHIBITION  ·  SPRING 2027", S.credit);
  }

  function buildContents(page) {
    groundPage(page);
    text(page, layerText, 36, 36, 50, 300, "CONTENTS", S.kickerRed);
    text(page, layerText, 64, 36, 120, 500, "IN THIS ISSUE", S.displaySm);
    var lines =
      "02    The Meaning\r" +
      "03    The Philosophy\r" +
      "04    The Collection\r" +
      "05    The Artwork\r" +
      "06    The Visual Language\r" +
      "07    The Creator\r" +
      "08    Senior Showcase\r" +
      "09    Back Cover";
    text(page, layerText, 160, 36, 420, 500, lines, S.head);
    text(page, layerText, 460, 36, 540, 520, "A senior thesis exhibition of clothing, posters, and visual language.\rBowie State University · Spring 2027", S.deck);
    text(page, layerText, 580, 36, 620, 400, "Created by: Lovejoy Visuals", S.credit);
    folio(page, "—", "RELENT 2.0");
  }

  function buildMeaning(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 300, "02    THE MEANING", S.kicker);
    text(page, layerText, 52, 36, 140, 560, "WHAT DOES IT\rMEAN TO RELENT?", S.displaySm);
    text(page, layerText, 150, 36, 200, 560, "To relent is not necessarily to surrender. Sometimes it means accepting what you cannot change, learning from what you have experienced, and understanding that your struggles are part of your story.", S.deck);

    text(page, layerText, 214, 36, 244, 290, "RELENTLESS", S.head);
    text(page, layerText, 248, 36, 300, 290, "RELENTLESS (adjective): Showing or promising no abatement of severity, intensity, strength, or pace; unrelenting.", S.dict);
    text(page, layerText, 306, 36, 330, 290, "Persistent · Unrelenting · Unyielding · Determined · Steadfast · Tenacious · Unremitting", S.syn);
    text(page, layerText, 340, 36, 480, 290, "Relentless is the pursuit. It is the decision to keep building a name, a body of work, and a standard after the day has already been hard. The ambition does not get retired. The practice does not get negotiated down to nothing.\r\rYou can stay relentless about where you are going.", S.body);
    text(page, layerText, 488, 36, 510, 290, "Ambition · Discipline · Standard · Practice", S.syn);

    text(page, layerText, 214, 320, 244, 576, "RELENT", S.head);
    text(page, layerText, 248, 320, 300, 576, "RELENT (verb): To become less severe, harsh, or strict; to cease resistance; to let up or slacken.", S.dict);
    text(page, layerText, 306, 320, 330, 576, "Soften · Yield · Ease · Abate · Relax · Slacken · Give in", S.syn);
    text(page, layerText, 340, 320, 480, 576, "Relent is the other half. It is the moment you stop pretending the past can be edited. To relent is to accept. Not accepting failure. Accepting your struggles as part of your story, then using them as the reason to move.\r\rIt is how a person transcends trauma on the way to something they can actually build.", S.body);
    text(page, layerText, 488, 320, 510, 576, "Accept · Release · Move · Build", S.syn);

    rule(page, layerText, 36, 530, 48, 1.5, red, none);
    text(page, layerText, 548, 36, 620, 576, "These two ideas can coexist. A person can remain determined about the future while accepting experiences that cannot be changed.", S.body);
    placeFitted(page, layerImg, assets.fsName + "/04_The_Standard.jpg", 380, 620, 196, 120, 1600, 2392, cream, none);
    folio(page, "02", "RELENT");
  }

  function buildPhilosophy(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 360, "03    THE PHILOSOPHY", S.kicker);
    text(page, layerText, 56, 36, 160, 576, "\u201CGod, grant me the serenity to accept the things I cannot change, courage to change the things I can, and wisdom to know the difference.\u201D", S.quote);

    text(page, layerText, 180, 36, 196, 400, "THE HISTORY OF THE SERENITY PRAYER", S.label);
    text(page, layerText, 204, 36, 340, 340, "The Serenity Prayer is generally attributed to theologian Reinhold Niebuhr. The exact date of composition is not settled; historical research has also found the prayer\u2019s formula circulating earlier than some later accounts suggested.\r\rAccording to accounts connected to Niebuhr\u2019s family, he used the prayer in a church service. His friend and neighbor Howard Chandler Robbins requested a copy and arranged for it to be printed in a Federal Council of Churches publication for chaplains and servicemen during World War II. The prayer later became closely associated with Alcoholics Anonymous. How it first reached AA has been told in conflicting ways and is not fully settled.", S.bodySm);

    text(page, layerText, 350, 36, 366, 400, "THE CONNECTION: ACCEPTANCE AND ACTION", S.label);
    text(page, layerText, 374, 36, 540, 340, "The Serenity Prayer asks us to recognize the difference between what we can change and what we must learn to accept. RELENT explores that same distinction through personal growth.\r\rThere are experiences we cannot reverse and circumstances beyond our control. Accepting those realities does not mean surrendering ambition. It means recognizing what has happened, learning from it, and choosing how to move forward.\r\rRELENT is the balance between determination and acceptance: remaining relentless about the future while making peace with the parts of the past that cannot be rewritten.", S.bodySm);

    placeFitted(page, layerImg, assets.fsName + "/05_Serenity_Globe.jpg", 360, 180, 216, 320, 1600, 2392, cream, none);
    text(page, layerText, 700, 36, 740, 340, "Sources: Yale Alumni Magazine (Fred Shapiro); Alcoholics Anonymous G.S.O. historical paper SMF-129.", S.meta);
    folio(page, "03", "RELENT");
  }

  function buildCollection(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 360, "04    THE COLLECTION", S.kicker);
    text(page, layerText, 52, 36, 180, 340, "THE\rSTANDARD\rWORN", S.displaySm);
    text(page, layerText, 190, 36, 250, 300, "The clothes are one physical expression of the exhibition. They are not the whole of it.", S.deck);
    placeFitted(page, layerImg, assets.fsName + "/Hoodie_Black_final.png", 340, 40, 240, 240, 3000, 3000, cream, none);
    placeFitted(page, layerImg, assets.fsName + "/Sweatpants_Black_final.png", 36, 340, 200, 200, 3000, 3000, cream, none);
    placeFitted(page, layerImg, assets.fsName + "/SweatsuitHoodie_Black_final.png", 250, 340, 150, 150, 3000, 3000, cream, none);
    placeFitted(page, layerImg, assets.fsName + "/Shorts_Black_final.png", 420, 340, 130, 130, 3000, 3000, cream, none);
    text(page, layerText, 560, 36, 640, 560, "Hoodie · Sweatpants · Relent x BD sweatsuit · Shorts\rGarment plates from the RELENT clothing archive. Shirt mockups on third-party templates are named, not plated as finished product photography.", S.bodySm);
    text(page, layerText, 660, 36, 700, 400, "More than clothes. It\u2019s a standard.", S.tag);
    folio(page, "04", "RELENT");
  }

  function buildArtwork(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 300, "05    THE ARTWORK", S.kicker);
    text(page, layerText, 52, 36, 90, 300, "ON VIEW", S.displaySm);
    placeFitted(page, layerImg, assets.fsName + "/Face_Poster.jpg", 36, 110, 260, 390, 1600, 2392, cream, none);
    text(page, layerText, 510, 36, 540, 290, "Acceptance study / Face Poster", S.credit);
    placeFitted(page, layerImg, assets.fsName + "/13_Graffiti_Question.jpg", 310, 110, 130, 195, 1600, 2392, cream, none);
    placeFitted(page, layerImg, assets.fsName + "/12_Eclipse.jpg", 452, 110, 130, 195, 1600, 2392, cream, none);
    placeFitted(page, layerImg, assets.fsName + "/01_Century_Negative.jpg", 310, 320, 130, 195, 1600, 2392, cream, none);
    placeFitted(page, layerImg, assets.fsName + "/05_Serenity_Globe.jpg", 452, 320, 130, 195, 1600, 2392, cream, none);
    text(page, layerText, 530, 310, 620, 576, "Graffiti Question · Eclipse · Century Negative · Serenity Globe\rExhibition posters from the 24×36 print set. Captions use verified titles only.", S.bodySm);
    placeFitted(page, layerImg, assets.fsName + "/face-silhouette.png", 36, 560, 120, 160, 864, 1152, cream, none);
    text(page, layerText, 580, 170, 680, 400, "Face silhouette study. Cream on black. Used as a graphic mark across the brand system.", S.bodySm);
    folio(page, "05", "RELENT");
  }

  function buildVisualLanguage(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 400, "06    THE VISUAL LANGUAGE", S.kicker);
    text(page, layerText, 52, 36, 190, 400, "BLACK.\rCREAM.\rRED.", S.displaySm);
    text(page, layerText, 200, 36, 250, 340, "The field is black. The voice is cream. Red is not decoration. It shows up only where the message has to cut.", S.deck);

    swatch(page, 36, 270, 70, 70, black, "BLACK\r#000000");
    swatch(page, 120, 270, 70, 70, cream, "CREAM\r#E8DDC5");
    swatch(page, 204, 270, 70, 70, red, "DEEP RED\r#8E2929");
    swatch(page, 288, 270, 70, 70, ivory, "WARM IVORY\r#F5F2EA");
    swatch(page, 372, 270, 70, 70, sand, "MUTED SAND\r#C8B99B");
    swatch(page, 456, 270, 70, 70, near, "NEAR BLACK\r#080808");

    text(page, layerText, 380, 36, 400, 200, "TYPE", S.label);
    text(page, layerText, 410, 36, 470, 280, "BEBAS NEUE\rDisplay / caps", S.head);
    text(page, layerText, 410, 300, 470, 560, "FRANKLIN GOTHIC DEMI\rLabels / kickers", S.sub);
    text(page, layerText, 490, 36, 560, 560, "Georgia carries the body. Georgia Italic carries the prayer, the deck, and the dictionary line. The four faces are the ones embedded in the current magazine PDF.", S.body);
    placeFitted(page, layerImg, assets.fsName + "/01_Century_Negative.jpg", 400, 580, 176, 160, 1600, 2392, cream, none);
    text(page, layerText, 580, 36, 700, 380, "Century type sheet — negative. The editorial prayer in the magazine does not include Amen; Amen appears only when it is part of the artwork itself.", S.bodySm);
    folio(page, "06", "RELENT");
  }

  function buildCreator(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 300, "07    THE CREATOR", S.kicker);
    text(page, layerText, 52, 36, 130, 340, "LOVEJOY\rCHIROMBO", S.displaySm);
    text(page, layerText, 140, 36, 200, 340, "Baltimore-based Zimbabwean UI/UX design specialist, digital creative, and Founder of Lovejoy Visuals.", S.deck);
    placeFitted(page, layerImg, assets.fsName + "/lovejoy-portrait.jpg", 360, 40, 216, 144, 1024, 682, cream, none);

    text(page, layerText, 220, 36, 236, 280, "EDUCATION", S.label);
    text(page, layerText, 244, 36, 340, 300, "Kenwood High School\rBaltimore, Maryland.\r\rBowie State University\rB.S. in Visual Communication and Digital Media Arts, concentration in Digital Media Arts.", S.bodySm);

    text(page, layerText, 220, 320, 250, 576, "LOVEJOY VISUALS", S.head);
    text(page, layerText, 254, 320, 270, 576, "FOUNDER & CEO", S.sub);
    text(page, layerText, 278, 320, 400, 576, "Lovejoy Visuals is a creative digital media and visual communications company specializing in branding, graphic design, photography, and digital experiences.", S.bodySm);
    text(page, layerText, 408, 320, 424, 576, "LOVEJOYVISUALS.COM", S.credit);

    text(page, layerText, 360, 36, 376, 200, "THE ARTIST", S.label);
    text(page, layerText, 384, 36, 560, 300, "My creative perspective is shaped by growing up in Baltimore and by my roots in Zimbabwe. I utilize technology and photography to develop the visual brand and story for small businesses and organizations. My artwork reflects resilience, discipline, and the standard of success my parents instilled in me.\r\rWhat distinguishes my approach is the balance between human ingenuity and computer capabilities.", S.bodySm);

    rule(page, layerText, 36, 580, 48, 1.5, red, none);
    text(page, layerText, 596, 36, 700, 560, "I came into higher education challenging many of the beliefs I arrived with. At first, I was relentless. Then I had to learn when to be relentless and when it was time to relent. This gallery is the visual reality of that realization.", S.deck);
    text(page, layerText, 720, 36, 750, 500, "VCDMA / Digital Media Arts context: Bowie State describes the concentration as combining digital arts and technology with traditional art making, research, and gallery exhibition.", S.meta);
    folio(page, "07", "RELENT");
  }

  function buildShowcase(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 360, "08    SENIOR SHOWCASE", S.kicker);
    text(page, layerText, 56, 36, 190, 340, "SENIOR\rSHOWCASE", S.display);
    text(page, layerText, 200, 36, 250, 320, "The gallery exhibition for RELENT.\rBowie State University.", S.deck);
    placeFitted(page, layerImg, assets.fsName + "/face-silhouette.png", 380, 40, 196, 260, 864, 1152, cream, none);

    text(page, layerText, 270, 36, 286, 200, "DATE", S.label);
    text(page, layerText, 290, 36, 320, 300, "SPRING 2027", S.head);
    text(page, layerText, 340, 36, 356, 200, "TIME", S.label);
    text(page, layerText, 360, 36, 390, 300, "5:00 PM", S.head);
    text(page, layerText, 410, 36, 426, 200, "LOCATION", S.label);
    text(page, layerText, 434, 36, 490, 340, "14000 Jericho Park Rd\rBowie, MD 20715", S.body);

    rule(page, layerText, 36, 480, 48, 1.5, red, none);
    text(page, layerText, 500, 36, 600, 360, "A senior thesis exhibition of clothing, posters, and visual language. The work on view is the standard made visible.", S.body);
    text(page, layerText, 620, 36, 660, 360, "Created by: Lovejoy Visuals", S.credit);
    placeFitted(page, layerImg, assets.fsName + "/cover-graffiti.jpg", 360, 520, 216, 144, 1024, 682, cream, none);
    folio(page, "08", "RELENT");
  }

  function buildColophon(page) {
    groundPage(page);
    text(page, layerText, 28, 36, 42, 300, "COLOPHON", S.kickerRed);
    text(page, layerText, 60, 36, 160, 500, "PRODUCTION\rNOTES", S.displaySm);
    text(page, layerText, 180, 36, 520, 560, "RELENT Magazine 2.0 is produced for the Senior Thesis Exhibition, Spring 2027, Bowie State University.\r\rTrim: 8.5 × 11 in. Bleed: 0.125 in. Binding intended: saddle-stitch (12 pages).\r\rType: Bebas Neue, Franklin Gothic Demi, Georgia.\rPalette: Black, Cream #E8DDC5, Deep Red #8E2929, Warm Ivory, Muted Sand, Near Black.\r\rArtwork is from the RELENT Senior Showcase archive and exhibition print set. No stock substitutes.\r\rSerenity Prayer research consulted: Yale Alumni Magazine (Fred Shapiro); Alcoholics Anonymous G.S.O. SMF-129.\rVCDMA program information consulted: bowiestate.edu.\r\rCreated by: Lovejoy Visuals.", S.body);
    folio(page, "—", "RELENT 2.0");
  }

  function buildInsideBack(page) {
    groundPage(page);
    text(page, layerText, 300, 36, 380, 576, "RELENT", S.display);
    rule(page, layerText, 36, 400, 72, 2.5, red, none);
    text(page, layerText, 420, 36, 480, 500, "More than clothes.\rIt\u2019s a standard.", S.tag);
    text(page, layerText, 520, 36, 560, 400, "Created by: Lovejoy Visuals", S.credit);
    folio(page, "—", "RELENT");
  }

  function buildBackCover(page) {
    groundPage(page);
    text(page, layerText, 220, 36, 300, 576, "RELENT", S.display);
    rule(page, layerText, 36, 320, 72, 2.5, red, none);
    text(page, layerText, 340, 36, 400, 520, "You cannot change everything that has happened.\rYou can change how you move forward.", S.deck);
    text(page, layerText, 430, 36, 490, 420, "Created by: Lovejoy Visuals\rBowie State University · Spring 2027", S.credit);
    // Decorative non-functional barcode area — no invented ISBN/ISSN
    var bar = page.rectangles.add();
    box(bar, none);
    bar.geometricBounds = [680, 400, 740, 576];
    bar.strokeWeight = 0.5;
    bar.strokeColor = cream;
    bar.fillColor = none;
    bar.itemLayer = layerText;
    text(page, layerText, 690, 410, 730, 566, "BARCODE AREA\rNo ISBN assigned", S.meta);
    text(page, layerText, 760, 36, 782, 240, "PAGE 09  ·  DESIGN LABEL", S.meta);
  }

  function swatch(page, x, y, w, h, color, caption) {
    var r = page.rectangles.add();
    box(r, none);
    r.geometricBounds = [y, x, y + h, x + w];
    r.fillColor = color;
    r.strokeWeight = 0.4;
    r.strokeColor = cream;
    r.itemLayer = layerImg;
    text(page, layerText, y + h + 4, x, y + h + 36, x + w + 20, caption, S.meta);
  }

  // ---- helpers ----
  function rgb(d, name, rr, gg, bb) {
    var unique = name + " " + String((new Date()).getTime()) + String(Math.floor(Math.random() * 1000));
    return d.colors.add({ name: unique, model: ColorModel.PROCESS, space: ColorSpace.RGB, colorValue: [rr, gg, bb] });
  }
  function style(d, name, fontObj, size, leading, color, tracking) {
    var s = d.paragraphStyles.add({ name: name });
    s.appliedFont = fontObj;
    s.pointSize = size;
    s.leading = leading;
    s.fillColor = color;
    s.justification = Justification.LEFT_ALIGN;
    s.tracking = tracking;
    s.hyphenation = false;
    return s;
  }
  function box(item, noneSwatch) {
    try { item.appliedObjectStyle = doc.objectStyles.itemByName("[None]"); } catch (e1) {}
    item.strokeWeight = 0;
    item.strokeColor = noneSwatch;
    item.fillColor = noneSwatch;
  }
  function text(pg, layer, y1, x1, y2, x2, content, st) {
    var tf = pg.textFrames.add();
    try { tf.appliedObjectStyle = doc.objectStyles.itemByName("[None]"); } catch (e2) {}
    tf.geometricBounds = [y1, x1, y2, x2];
    tf.itemLayer = layer;
    tf.contents = content;
    tf.texts[0].appliedParagraphStyle = st;
    tf.textFramePreferences.insetSpacing = [0, 0, 0, 0];
    try { tf.textFramePreferences.firstBaselineOffset = FirstBaseline.CAP_HEIGHT; } catch (e3) {}
    return tf;
  }
  function rule(pg, layer, x, y, w, weight, color, noneSwatch) {
    var r = pg.rectangles.add();
    box(r, noneSwatch);
    r.geometricBounds = [y, x, y + weight, x + w];
    r.fillColor = color;
    r.itemLayer = layer;
  }
  function placeFill(pg, layer, path, x, y, w, h, noneSwatch) {
    var f = new File(path);
    if (!f.exists) { log("MISSING " + path); return; }
    var r = pg.rectangles.add();
    box(r, noneSwatch);
    r.geometricBounds = [y, x, y + h, x + w];
    r.itemLayer = layer;
    r.place(f);
    r.fit(FitOptions.FILL_PROPORTIONALLY);
    r.fit(FitOptions.CENTER_CONTENT);
  }
  function placeFitted(pg, layer, path, x, y, maxW, maxH, pxW, pxH, stroke, noneSwatch) {
    var f = new File(path);
    if (!f.exists) { log("MISSING " + path); return; }
    var s = Math.min(maxW / pxW, maxH / pxH);
    var w = pxW * s;
    var h = pxH * s;
    var r = pg.rectangles.add();
    box(r, noneSwatch);
    r.geometricBounds = [y, x, y + h, x + w];
    r.strokeWeight = 0.5;
    r.strokeColor = stroke;
    r.itemLayer = layer;
    r.place(f);
    r.fit(FitOptions.PROPORTIONALLY);
    r.fit(FitOptions.CENTER_CONTENT);
  }
})();
