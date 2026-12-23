function entry(word, difficulty) {
  return { word: word.toLocaleUpperCase("sl-SI"), difficulty };
}

function entries(words, difficulty) {
  return words.map((word) => entry(word, difficulty));
}

const WORDS = {
  hrana: {
    easy: [
      "ananas", "banana", "bučka", "čaj", "čebula", "fižol", "goba", "grah", "hruška", "jabolko",
      "jogurt", "kava", "korenje", "kruh", "limona", "med", "mleko", "olje", "oreh", "paprika",
      "pica", "piškot", "riba", "riž", "sir", "sol", "sok", "šunka", "torta", "voda",
      "zelje", "žemlja", "juha", "kaša", "kivi", "krompir", "maslo", "meso", "repa", "sliva"
    ],
    medium: [
      "ajvar", "avokado", "borovnica", "brokoli", "cvetača", "česen", "čips", "čufti", "golaž", "govedina",
      "hrenovka", "jota", "klobasa", "kumarica", "lešnik", "lazanja", "marmelada", "marelica", "nektarina", "omaka",
      "pašteta", "pečenka", "pomaranča", "prepečenec", "radič", "rezanci", "salama", "sendvič", "skuta", "sladoled",
      "smetana", "špinača", "testenine", "vanilija", "zavitek", "zelenjava", "žganci", "jagoda", "malina", "češnja",
      "breskev", "paradižnik", "jajce", "sladkor", "moka", "kvas", "poper", "kostanj", "buča", "puding",
      "lizika", "bonbon", "kokos", "mango", "mandarina", "slanina", "kis", "korenček"
    ],
    hard: [
      "baklava", "brancin", "čemaž", "dagnje", "gibanica", "hobotnica", "karamela", "kaviar", "kuskus", "losos",
      "medenjaki", "mineštra", "njoki", "ocvirki", "ohrovt", "omleta", "pršut", "ramstek", "ričet", "rožmarin",
      "skuša", "šparglji", "tiramisu", "artičoka", "aronija", "arašidi", "bazilika", "brusnica", "buhtelj", "bešamel",
      "bageta", "bograč", "blitva", "burek", "cimet", "cmoki", "čili", "čičerika", "čokolada", "črni ribez",
      "čevapčiči", "datelj", "drobtine", "drobnjak", "dunajski zrezek", "džem", "divjačina", "enolončnica", "endivija", "ementalec",
      "espreso", "francoska solata", "figa", "flancati", "granatno jabolko", "grenivka", "gobova juha", "gorčica", "hren", "hamburger",
      "ingver", "idrijski žlikrofi", "indijski orešček", "jetrca", "jajčevec", "jabolčni zavitek", "koriander", "kranjska klobasa", "kremna rezina", "kislo zelje",
      "krof", "kuhano vino", "leča", "lisičke", "lovor", "lignji", "limonada", "lubenica", "muškatni orešček", "majaron",
      "mocarela", "mandelj", "malinovec", "marcipan", "musaka", "narezek", "oregano", "oliva", "oslič", "obara",
      "orehova potica", "parmezan", "polenta", "potica", "pistacija", "palačinka", "prekmurska gibanica", "praženec", "pesto", "pehtran",
      "peteršilj", "rabarbara", "redkev", "rižota", "rukola", "ravioli", "ribez", "rozine", "sarma", "suši",
      "sezam", "soja", "sirovi štruklji", "smokva", "sladki krompir", "škampi", "školjke", "šmoren", "špageti", "štruklji",
      "šipek", "šampinjon", "tartuf", "tofu", "timijan", "tortelini", "tortilja", "tuna", "umešana jajca", "vaflji",
      "vampi", "vanilijev rogljiček", "vinski kis", "zelena", "zrezek", "zdrob", "zelenjavna juha", "žlikrofi", "žajbelj", "žitarice",
      "čokoladna torta", "pečen krompir", "goveja juha", "paradižnikova omaka", "kisla smetana", "bela kava", "sadna solata", "svinjska pečenka", "ocvrti sir", "pire krompir",
      "sladkorna pena", "ocvrto jajce", "jabolčni sok", "pomarančni sok", "mlečni riž", "zelena solata", "fižolova juha", "bučno olje", "oljčno olje", "arašidovo maslo",
      "vanilijev puding", "žvečilni gumi", "ribja juha", "zeliščni čaj", "zelenjavna lazanja", "sadni jogurt", "kisla repa", "krompirjeva solata", "čokoladni puding", "goveji zrezek",
      "bučna juha", "domači kruh", "jagodna marmelada"
    ]
  },
  zival: {
    easy: [
      "bik", "čebela", "črv", "gos", "golob", "hrček", "jelen", "jež", "kača", "konj",
      "koza", "krava", "krt", "kuna", "labod", "lev", "lisica", "mačka", "medved", "miš",
      "muha", "orel", "osel", "ovca", "pajek", "papiga", "pes", "petelin", "polž", "puran",
      "rak", "riba", "ris", "slon", "sova", "srna", "tiger", "vidra", "volk", "zajec",
      "žaba", "želva"
    ],
    medium: [
      "aligator", "antilopa", "bober", "čaplja", "čmrlj", "delfin", "deževnik", "fazan", "galeb", "gams",
      "gepard", "gorila", "hijena", "jazbec", "jastreb", "kanarček", "kameleon", "kenguru", "koala", "kobilica",
      "komar", "krokodil", "lastovka", "morski pes", "mravlja", "nosorog", "panda", "pingvin", "postrv", "sraka",
      "svizec", "šakal", "štorklja", "tjulenj", "veverica", "zebra", "žirafa", "kit", "poni", "kokoš",
      "raca", "oven", "vol", "mula", "opica", "prašič", "svinja", "kozel", "srnjak", "košuta",
      "meduza", "buldog", "pudelj", "jazbečar", "kobila", "žrebec", "jagnje", "tele", "piščanec", "gazela",
      "panter", "krap", "kamela", "velblod", "papagaj", "kukavica", "mops", "čivava", "mamut", "dinozaver",
      "martinček", "ovčar"
    ],
    hard: [
      "belouška", "človeška ribica", "dihur", "gad", "kačji pastir", "kozorog", "močerad", "netopir", "noj", "pelikan",
      "vrana", "žerjav", "alpaka", "bivol", "bizon", "bolha", "beli medved", "cvrček", "čriček", "detel",
      "divji prašič", "divja raca", "flamingo", "gosenica", "grizli", "hobotnica", "hrošč", "jaguar", "jegulja", "jastog",
      "krastača", "kobra", "kresnica", "kolibri", "klop", "kuščar", "kojot", "kos", "los", "lenivec",
      "lama", "losos", "leopard", "mrož", "metulj", "modras", "morski konjiček", "morska zvezda", "morski ježek", "molj",
      "nilski konj", "osa", "orka", "orangutan", "pav", "polh", "pirana", "podgana", "puma", "pikapolonica",
      "rakun", "rjavi medved", "sinica", "sokol", "som", "stonoga", "slavec", "sršen", "škorpijon", "škržat",
      "ščuka", "ščurek", "šimpanz", "tuna", "vrabec", "zlata ribica", "severni jelen", "morski lev", "nemški ovčar", "dalmatinec",
      "morski prašiček", "povodni konj", "polarna lisica", "zlati prinašalec", "domači zajec", "siamska mačka"
    ]
  },
  predmet: {
    easy: [
      "barvica", "blazina", "brisača", "čevlji", "čopič", "dežnik", "denarnica", "glavnik", "gumb", "igla",
      "kapa", "ključ", "knjiga", "kocka", "kolo", "koš", "kozarec", "lonček", "lonec", "luč",
      "majica", "metla", "milo", "miza", "nogavica", "nož", "odeja", "papir", "pisalo", "ravnilo",
      "skleda", "slika", "stol", "svinčnik", "telefon", "torba", "ura", "vaza", "vilica", "zvezek",
      "žlica", "žoga"
    ],
    medium: [
      "baterija", "brivnik", "budilka", "čelada", "čistilo", "daljinec", "dnevnik", "flomaster", "fotoaparat", "grelnik",
      "hladilnik", "kladivo", "koledar", "kovček", "kuhalnica", "kuverta", "ležalnik", "likalnik", "nahrbtnik", "obešalnik",
      "ogledalo", "paket", "pisalna miza", "podaljšek", "polnilec", "postelja", "predal", "računalnik", "rokavica", "sesalnik",
      "skodelica", "stikalo", "steklenica", "svetilka", "škarje", "štedilnik", "tipkovnica", "vijak", "vrtalnik", "zalivalka",
      "zapestnica", "zobna ščetka", "zvočnik", "žarnica", "kavč", "preproga", "televizor", "sončnik", "smuči", "sanke",
      "peresnica", "lepilo", "motor", "avtomobil", "traktor", "tovornjak", "avtobus", "letalo", "helikopter", "raketa",
      "kitara", "klavir", "ogrlica", "prstan", "britvica", "šampon", "ponev", "zajemalka", "vžigalnik", "vžigalica",
      "sveča", "darilo", "balon", "zastava", "polica", "omara", "vzmetnica", "rjuha", "kolebnica"
    ],
    hard: [
      "daljnogled", "gasilnik", "gramofon", "harmonika", "izvijač", "kalkulator", "kompas", "kuhalnik", "mikroskop", "monitor",
      "odpirač", "pečica", "pladenj", "projektor", "radirka", "spenjač", "sušilec", "termovka", "usmerjevalnik", "varovalka",
      "ventilator", "alarm", "akvarij", "antena", "album", "adapter", "avtosedež", "akumulator", "blagajna", "boben",
      "bojler", "brizga", "cedilo", "cilinder", "cev", "cvetlični lonec", "čoln", "časopis", "čajnik", "črpalka",
      "črtna koda", "dežni plašč", "dron", "drsalke", "daljinski upravljalnik", "dvigalo", "duda", "džezva", "enciklopedija", "etiketa",
      "etui", "ekran", "flavta", "frnikola", "fotelj", "filter", "fascikel", "gugalnik", "glasbena skrinjica", "garderobna omara",
      "harfa", "hladilna torba", "igralna konzola", "igralne karte", "jadrnica", "jermen", "jopič", "jedilni pribor", "jakna", "jadro",
      "jeklenka", "kljuka", "klarinet", "krožna žaga", "kuhinjska tehtnica", "klešče", "kopalni plašč", "ključavnica", "kotalke", "lupa",
      "lestenec", "lopata", "lutka", "likalna deska", "lepilni trak", "lok", "lestev", "lijak", "merilni trak", "modem",
      "mikrofon", "motika", "mlinček", "magnet", "motorna žaga", "mikrovalovna pečica", "naglavne slušalke", "naočniki", "namizna svetilka", "nalivno pero",
      "orgle", "orglice", "obesek", "okvir", "ovratnica", "osvežilec zraka", "otroški voziček", "opekač", "pinceta", "podmornica",
      "pralni stroj", "padalo", "pomivalni stroj", "ptičja hišica", "prenosni računalnik", "radiator", "revolver", "roleta", "ribežen", "ribiška palica",
      "radio", "rolka", "razglednica", "stetoskop", "sončna ura", "sekira", "saksofon", "sod", "sidro", "semafor",
      "svečnik", "spalna vreča", "snežne verige", "solnica", "šestilo", "šivalni stroj", "šilček", "šotor", "šahovnica", "šal",
      "škatla", "šivanka", "škropilnica", "ščipalka", "teleskop", "termometer", "trobenta", "tehtnica", "trampolin", "tiskalnik",
      "ukulele", "uhani", "utež", "učbenik", "umivalnik", "urnik", "violina", "violončelo", "viličar", "volan",
      "veriga", "vodna tehtnica", "voziček", "vreča", "viseča mreža", "zavora", "zemljevid", "zavesa", "zobnik", "zvon",
      "zaponka", "zračna blazina", "zrcalo", "žaga", "žebelj", "žica", "žepni nož", "žimnica", "žepna svetilka", "žepna ura",
      "zibelka", "zobna pasta", "toaletni papir", "sušilnik za lase", "kuhinjski nož", "kavni avtomat", "mobilni telefon", "sončna očala", "plavalna očala", "kolesarska čelada",
      "gorsko kolo", "smučarski čevlji", "šolska torba", "nogometna žoga", "teniški lopar", "košarkarska žoga", "plišasti medvedek", "ročna ura", "stenska ura", "kreditna kartica",
      "osebna izkaznica", "potni list", "vozniško dovoljenje", "vrtna ograja", "kuhinjska krpa", "pralni prašek", "deska za rezanje", "knjižna polica", "jedilna miza", "električna kitara",
      "športni copati", "zimska jakna", "poročni prstan", "nočna omarica", "vrtna miza", "zobna nitka", "kopalna brisača", "usnjena torba", "papirnata vrečka", "dežni škornji",
      "božična smreka", "voščilnica", "šolski zvezek", "barvni svinčnik", "otroška postelja", "lesena žlica", "električni skiro"
    ]
  },
  mesto: {
    easy: [
      "ljubljana", "maribor", "celje", "kranj", "koper", "bled", "piran", "ptuj", "izola", "velenje"
    ],
    medium: [
      "domžale", "kamnik", "novo mesto", "murska sobota", "nova gorica", "trbovlje", "jesenice", "škofja loka", "slovenj gradec", "postojna",
      "kranjska gora", "portorož", "krško", "brežice", "tržič", "vrhnika", "slovenska bistrica"
    ],
    hard: [
      "idrija", "sežana", "tolmin", "kočevje", "črnomelj", "lendava", "žalec", "radovljica", "ilirska bistrica", "ankaran",
      "ajdovščina", "bovec", "bohinjska bistrica", "borovnica", "cerknica", "cerkno", "dravograd", "divača", "dolenjske toplice", "gornja radgona",
      "grosuplje", "hrastnik", "ivančna gorica", "jezersko", "kobarid", "laško", "litija", "lenart", "logatec", "ljutomer",
      "metlika", "medvode", "mengeš", "mozirje", "moravske toplice", "ormož", "otočec", "prevalje", "pivka", "podčetrtek",
      "ribnica", "radenci", "rogaška slatina", "ravne na koroškem", "ruše", "radlje ob dravi", "sevnica", "slovenske konjice", "solčava", "strunjan",
      "šentjur", "šoštanj", "šentilj", "šenčur", "štanjel", "trebnje", "trzin", "vipava", "vojnik", "zagorje ob savi",
      "zreče", "zidani most", "žiri", "žužemberk", "železniki"
    ]
  },
  poklic: {
    easy: [
      "brivec", "čistilec", "dostavljavec", "elektrikar", "fotograf", "frizer", "gasilec", "gozdar", "hišnik", "kmet",
      "knjigar", "krojač", "kuhar", "lesar", "mesar", "mizar", "natakar", "novinar", "pek", "pleskar",
      "policaj", "poštar", "prodajalec", "receptor", "ribič", "serviser", "slikar", "sobarica", "sodnik", "šofer",
      "šivilja", "tajnik", "tesar", "trener", "trgovec", "učitelj", "uradnik", "varnostnik", "varuška", "veterinar",
      "voznik", "vrtnar", "zdravnik", "zidar", "zobozdravnik", "župan"
    ],
    medium: [
      "analitik", "arhitekt", "avtomehanik", "bančnik", "biolog", "bolničar", "carinik", "cvetličar", "čevljar", "diplomat",
      "dimnikar", "ekonomist", "električar", "farmacevt", "grafik", "inženir", "kemik", "knjižničar", "laborant", "lektor",
      "logoped", "mehanik", "monter", "oblikovalec", "odvetnik", "optik", "pedagog", "prevajalec", "programer", "psiholog",
      "računovodja", "redar", "rudar", "skrbnik", "slaščičar", "snemalec", "svetovalec", "tehnik", "tolmač", "urednik",
      "upravnik", "vulkanizer", "vzgojitelj", "zobotehnik", "železničar", "ravnatelj", "profesor", "znanstvenik", "pevec", "plesalec",
      "nogometaš", "košarkar", "smučar", "policist", "predsednik", "minister", "poslanec", "direktor", "vodovodar", "poslovodja",
      "delavec", "kuharica", "natakarica", "prodajalka", "učiteljica"
    ],
    hard: [
      "anesteziolog", "arheolog", "dermatolog", "fizioterapevt", "ilustrator", "kardiolog", "kriminalist", "nevrolog", "onkolog", "ortodont",
      "pediater", "pilot", "radiolog", "reševalec", "strojevodja", "živinorejec", "astronom", "astronavt", "avtoličar", "avtoprevoznik",
      "animator", "agronom", "akrobat", "bibliotekar", "baletnik", "babica", "blagajnik", "barist", "bagerist", "cestar",
      "čebelar", "čarovnik", "čuvaj", "čistilka", "časnikar", "dirigent", "družinski zdravnik", "detektiv", "državni tožilec", "ekolog",
      "fizik", "filozof", "fotoreporter", "filmski režiser", "finančnik", "geolog", "geograf", "glasbenik", "ginekolog", "gradbinec",
      "hotelir", "harmonikar", "igralec", "inštalater", "inštruktor", "informatik", "inšpektor", "izumitelj", "jezikoslovec", "jahač",
      "javni uslužbenec", "koreograf", "kipar", "kirurg", "kamnosek", "kovač", "ključavničar", "kozmetik", "komponist", "kaskader",
      "lončar", "lekarnar", "lovec", "ličar", "meteorolog", "matematik", "mlinar", "mornar", "maser", "manekenka",
      "medicinska sestra", "modni oblikovalec", "notar", "napovedovalec", "nogometni sodnik", "nevrokirurg", "ortoped", "oskrbnik", "operni pevec", "operater",
      "osebni trener", "psihiater", "potapljač", "pogrebnik", "pisatelj", "pomorščak", "režiser", "računalničar", "razvijalec", "reporter",
      "raziskovalec", "scenarist", "sociolog", "steklar", "stevardesa", "skladatelj", "smetar", "socialni delavec", "športni novinar", "šahist",
      "škof", "taksist", "terapevt", "tožilec", "tetovator", "turistični vodnik", "tonski mojster", "urar", "umetnik", "vinogradnik",
      "vratar", "vzdrževalec", "vojak", "varilec", "violinist", "vinar", "zlatar", "zgodovinar", "zoolog", "zasebni detektiv",
      "žagar", "župnik", "žongler", "medicinski tehnik", "veleposlanik", "voznik tovornjaka", "gorski reševalec", "televizijski voditelj", "radijski voditelj", "filmski igralec",
      "skladiščnik", "vzgojiteljica", "poklicni gasilec", "avtobusni voznik", "učitelj plavanja", "smučarski učitelj", "poklicni vojak", "kmetovalec", "gledališki igralec", "zobozdravnica",
      "prometni policist", "učitelj glasbe", "nogometni trener", "profesorica", "vodja prodaje", "športni komentator"
    ]
  }
};

const COUNTRIES = {
  easy: [
    "Albanija", "Avstrija", "Belgija", "Češka", "Danska", "Egipt", "Finska", "Francija", "Grčija", "Hrvaška",
    "Indija", "Irska", "Islandija", "Italija", "Kanada", "Kitajska", "Madžarska", "Mehika", "Nemčija", "Norveška",
    "Poljska", "Romunija", "Slovaška", "Slovenija", "Srbija", "Španija", "Švedska", "Turčija", "Ukrajina"
  ],
  medium: [
    "Argentina", "Armenija", "Avstralija", "Belorusija", "Bolgarija", "Bosna in Hercegovina", "Brazilija", "Ciper", "Čile", "Estonija",
    "Filipini", "Gruzija", "Indonezija", "Iran", "Izrael", "Japonska", "Južna Afrika", "Kolumbija", "Latvija", "Litva",
    "Luksemburg", "Maroko", "Moldavija", "Nizozemska", "Nova Zelandija", "Pakistan", "Portugalska", "Severna Makedonija", "Švica", "Tajska",
    "Tunizija", "Vietnam", "Združene države Amerike", "Združeno kraljestvo"
  ],
  hard: [
    "Afganistan", "Alžirija", "Andora", "Angola", "Azerbajdžan", "Bahami", "Bahrajn", "Bangladeš", "Bolivija", "Črna gora",
    "Dominikanska republika", "Ekvador", "Etiopija", "Fidži", "Gana", "Gvatemala", "Haiti", "Honduras", "Irak", "Jamajka",
    "Jemen", "Jordanija", "Južna Koreja", "Južni Sudan", "Kambodža", "Kamerun", "Katar", "Kazahstan", "Kenija", "Kosovo",
    "Kostarika", "Kuba", "Kuvajt", "Laos", "Libanon", "Libija", "Lihtenštajn", "Madagaskar", "Maldivi", "Malezija",
    "Mali", "Malta", "Monako", "Mongolija", "Mozambik", "Namibija", "Nepal", "Nigerija", "Nikaragva", "Oman",
    "Palestina", "Panama", "Paragvaj", "Peru", "Rusija", "Salvador", "San Marino", "Savdska Arabija", "Sejšeli", "Senegal",
    "Severna Koreja", "Singapur", "Sirija", "Slonokoščena obala", "Somalija", "Sudan", "Šrilanka", "Tanzanija", "Uganda", "Urugvaj",
    "Uzbekistan", "Vatikan", "Venezuela", "Zambija", "Združeni arabski emirati", "Zimbabve"
  ]
};

export const naCrkoCategories = [
  {
    id: "hrana",
    label: "Hrana",
    icon: "🍔",
    answers: [
      ...entries(WORDS.hrana.easy, "easy"),
      ...entries(WORDS.hrana.medium, "medium"),
      ...entries(WORDS.hrana.hard, "hard")
    ]
  },
  {
    id: "zival",
    label: "Žival",
    icon: "🐾",
    answers: [
      ...entries(WORDS.zival.easy, "easy"),
      ...entries(WORDS.zival.medium, "medium"),
      ...entries(WORDS.zival.hard, "hard")
    ]
  },
  {
    id: "predmet",
    label: "Predmet",
    icon: "🧩",
    answers: [
      ...entries(WORDS.predmet.easy, "easy"),
      ...entries(WORDS.predmet.medium, "medium"),
      ...entries(WORDS.predmet.hard, "hard")
    ]
  },
  {
    id: "drzava",
    label: "Država",
    icon: "🌍",
    answers: [
      ...entries(COUNTRIES.easy, "easy"),
      ...entries(COUNTRIES.medium, "medium"),
      ...entries(COUNTRIES.hard, "hard")
    ]
  },
  {
    id: "poklic",
    label: "Poklic",
    icon: "💼",
    answers: [
      ...entries(WORDS.poklic.easy, "easy"),
      ...entries(WORDS.poklic.medium, "medium"),
      ...entries(WORDS.poklic.hard, "hard")
    ]
  },
  {
    id: "mesto",
    label: "Kraj",
    icon: "🏙️",
    answers: [
      ...entries(WORDS.mesto.easy, "easy"),
      ...entries(WORDS.mesto.medium, "medium"),
      ...entries(WORDS.mesto.hard, "hard")
    ]
  }
];
