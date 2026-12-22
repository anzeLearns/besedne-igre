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
      "smetana", "špinača", "testenine", "vanilija", "zavitek", "zelenjava", "žganci"
    ],
    hard: [
      "baklava", "brancin", "čemaž", "dagnje", "gibanica", "gorgonzola", "hobotnica", "kapre", "karamela", "kaviar",
      "koromač", "kuskus", "losos", "medenjaki", "mineštra", "njoki", "ocvirki", "ohrovt", "omleta", "pršut",
      "ramstek", "ričet", "rožmarin", "skuša", "šafran", "šparglji", "tiramisu", "žolca", "artičoka", "aronija",
      "anis", "aspik", "arašidi", "bazilika", "brusnica", "buhtelj", "bezeg", "bešamel", "bageta", "bograč",
      "blitva", "burek", "cimet", "cikorija", "cmoki", "čili", "čičerika", "čokolada", "črni ribez", "čevapčiči",
      "datelj", "drobtine", "drobnjak", "dunajski zrezek", "džem", "divjačina", "enolončnica", "endivija", "ementalec", "espreso",
      "francoska solata", "figa", "flancati", "granatno jabolko", "grenivka", "gobova juha", "gorčica", "hren", "hamburger", "ingver",
      "inčuni", "idrijski žlikrofi", "indijski orešček", "jetrca", "ješprenj", "jastog", "jajčevec", "jabolčni zavitek", "koriander", "kardamom",
      "kumina", "kutina", "kranjska klobasa", "kremna rezina", "kislo zelje", "krof", "kuhano vino", "leča", "lisičke", "lovor",
      "luštrek", "lignji", "limonada", "lubenica", "muškatni orešček", "majaron", "mocarela", "mandelj", "malinovec", "marcipan",
      "musaka", "narezek", "nešplja", "nadev", "narastek", "oregano", "oliva", "ostriga", "oslič", "obara",
      "orehova potica", "parmezan", "polenta", "potica", "pistacija", "palačinka", "prekmurska gibanica", "praženec", "pesto", "pehtran",
      "peteršilj", "rabarbara", "redkev", "rižota", "rukola", "ravioli", "rakovica", "rostbif", "ribez", "rozine",
      "sarma", "suši", "sezam", "soja", "sirovi štruklji", "smokva", "sladki krompir", "škampi", "školjke", "šmoren",
      "špageti", "štruklji", "šipek", "šampinjon", "špehovka", "tartuf", "tofu", "timijan", "tortelini", "tortilja",
      "tuna", "umešana jajca", "vaflji", "vampi", "vanilijev rogljiček", "vinski kis", "zelena", "zrezek", "zdrob", "zaseka",
      "zelenjavna juha", "žlikrofi", "žajbelj", "želatina", "žabji kraki", "žitarice", "žitna kava"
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
      "gepard", "gorila", "hijena", "igvana", "jazbec", "jastreb", "kanarček", "kameleon", "kenguru", "koala",
      "kobilica", "komar", "krokodil", "lastovka", "lemur", "morski pes", "mravlja", "nosorog", "panda", "pingvin",
      "postrv", "sardela", "sraka", "svizec", "šakal", "štorklja", "tjulenj", "veverica", "vodomec", "zebra",
      "žirafa", "žolna", "kit", "poni", "kokoš", "raca", "oven", "vol", "mula", "opica",
      "prašič", "svinja", "kozel", "srnjak", "košuta", "meduza", "buldog", "doga", "pudelj", "jazbečar",
      "kobila", "žrebec", "jagnje", "tele", "piščanec"
    ],
    hard: [
      "belouška", "človeška ribica", "dihur", "gad", "gekon", "glista", "kačji pastir", "kakadu", "kozorog", "leming",
      "močerad", "netopir", "noj", "pelikan", "podlasica", "sipa", "termit", "uharica", "vrana", "žerjav",
      "alpaka", "anakonda", "albatros", "bivol", "bizon", "bolha", "beli medved", "brancin", "cvrček", "čriček",
      "čuk", "činčila", "detel", "divji prašič", "divji petelin", "divja raca", "dingo", "flamingo", "fretka", "grlica",
      "gosenica", "grizli", "hobotnica", "hrošč", "hermelin", "hudournik", "jaguar", "jegulja", "jeseter", "jastog",
      "jerebica", "jak", "krastača", "kobra", "kormoran", "kalamar", "kljunaš", "kragulj", "kresnica", "kolibri",
      "klop", "kuščar", "kojot", "kos", "los", "lenivec", "lama", "losos", "leopard", "lišček",
      "lubadar", "mrož", "merjasec", "metulj", "modras", "muflon", "morski konjiček", "morska zvezda", "morski ježek", "molj",
      "mravljinčar", "nutrija", "nilski konj", "oslič", "osa", "obad", "orka", "orangutan", "pav", "polh",
      "plamenec", "pirana", "podgana", "puma", "pijavka", "pršica", "pavijan", "pupek", "pikapolonica", "rakun",
      "rosomah", "rjavi medved", "rogač", "sinica", "sokol", "som", "stenica", "stonoga", "slavec", "sršen",
      "slepec", "škorpijon", "ščinkavec", "škorec", "škrjanec", "škržat", "ščuka", "ščurek", "šimpanz", "škamp",
      "tarantela", "tukan", "taščica", "tuna", "terier", "trakulja", "vrabec", "voluhar", "vešča", "zlata ribica",
      "žužek"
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
      "zapestnica", "zobna ščetka", "zvočnik", "žarnica"
    ],
    hard: [
      "daljnogled", "detektor", "diktafon", "drobilnik", "gasilnik", "gramofon", "harmonika", "izvijač", "kalkulator", "kaseta",
      "kompas", "kompresor", "kuhalnik", "mikroskop", "monitor", "odpirač", "pečica", "pladenj", "podstavek", "projektor",
      "radirka", "reflektor", "skalpel", "spenjač", "stativ", "sušilec", "termovka", "tlakomer", "transformator", "trinožnik",
      "usmerjevalnik", "varovalka", "ventilator", "alarm", "akvarij", "antena", "armatura", "agregat", "album", "adapter",
      "avtosedež", "akumulator", "barometer", "blagajna", "bakla", "brusilnik", "boben", "bojler", "brizga", "cedilo",
      "citre", "cilinder", "cepin", "cerada", "cev", "cisterna", "cvetlični lonec", "čoln", "činele", "časopis",
      "čajnik", "črpalka", "črtna koda", "defibrilator", "dleto", "dežni plašč", "dron", "drsalke", "daljinski upravljalnik", "dvigalo",
      "duda", "džezva", "elektromotor", "enciklopedija", "etiketa", "epruveta", "etui", "ekran", "flavta", "frnikola",
      "fotelj", "fagot", "filter", "fascikel", "freza", "gugalnik", "girlanda", "glasbena skrinjica", "gong", "generator",
      "garderobna omara", "gnetilnik", "harfa", "harpuna", "hladilna torba", "hodulja", "igralna konzola", "inhalator", "inkubator", "igralne karte",
      "jadrnica", "jermen", "jopič", "jambor", "jedilni pribor", "jakna", "jadro", "jeklenka", "kljuka", "katapult",
      "klarinet", "krožna žaga", "kuhinjska tehtnica", "klešče", "kalejdoskop", "ksilofon", "kresilo", "kopalni plašč", "ključavnica", "kotalke",
      "lupa", "lestenec", "lopata", "lutka", "likalna deska", "lepilni trak", "lampijon", "lok", "lestev", "lutnja",
      "lijak", "metronom", "merilni trak", "modem", "mikrofon", "motika", "mlinček", "magnet", "motorna žaga", "megafon",
      "manometer", "mikrovalovna pečica", "naglavne slušalke", "nakovalo", "naprstnik", "nihalo", "naočniki", "namizna svetilka", "nalivno pero", "nalivnik",
      "orgle", "orglice", "obesek", "okvir", "ovratnica", "oblič", "osvežilec zraka", "otroški voziček", "opekač", "periskop",
      "pinceta", "podmornica", "pralni stroj", "pipeta", "padalo", "plug", "pomivalni stroj", "ptičja hišica", "preša", "propeler",
      "prenosni računalnik", "radiator", "revolver", "roleta", "ribežen", "ruleta", "ribiška palica", "radio", "rolka", "rikša",
      "razglednica", "stetoskop", "sekstant", "sončna ura", "sekira", "saksofon", "sod", "sidro", "semafor", "svečnik",
      "spalna vreča", "snežne verige", "sintetizator", "solnica", "strelovod", "šestilo", "šivalni stroj", "šilček", "šotor", "šahovnica",
      "šal", "šablona", "škatla", "šivanka", "škropilnica", "ščipalka", "škripec", "teleskop", "termometer", "trobenta",
      "tehtnica", "trampolin", "terarij", "tiskalnik", "tamburin", "turbina", "ukulele", "uhani", "utež", "ustnik",
      "učbenik", "umivalnik", "urnik", "violina", "violončelo", "viličar", "volan", "veriga", "vodna tehtnica", "voziček",
      "vreča", "vrtavka", "viseča mreža", "zavora", "zemljevid", "zavesa", "zobnik", "zvon", "zlatnik", "zaponka",
      "zračna blazina", "zrcalo", "zbiralnik", "žaga", "žebelj", "žara", "žica", "žepni nož", "žimnica", "žepna svetilka",
      "žepna ura", "zibelka"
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
      "ajdovščina", "bovec", "bohinjska bistrica", "beltinci", "borovnica", "cerknica", "cerkno", "čatež ob savi", "dravograd", "divača",
      "dolenjske toplice", "gornja radgona", "grosuplje", "gornji grad", "hrastnik", "ivančna gorica", "jezersko", "kobarid", "kostanjevica na krki", "kidričevo",
      "laško", "litija", "lenart", "logatec", "ljutomer", "metlika", "medvode", "mežica", "mengeš", "mozirje",
      "mojstrana", "moravske toplice", "nazarje", "ormož", "otočec", "prevalje", "pivka", "podčetrtek", "polzela", "prebold",
      "ribnica", "radenci", "rogaška slatina", "rogatec", "ravne na koroškem", "ruše", "radlje ob dravi", "sevnica", "slovenske konjice", "semič",
      "sodražica", "solčava", "strunjan", "stična", "šentjur", "šoštanj", "šempeter pri gorici", "šentilj", "šenčur", "štanjel",
      "trebnje", "trzin", "vipava", "velike lašče", "vojnik", "zagorje ob savi", "zreče", "zidani most", "žiri", "žužemberk",
      "železniki"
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
      "dimnikar", "ekonomist", "električar", "farmacevt", "geodet", "grafik", "inženir", "kemik", "knjižničar", "laborant",
      "lektor", "logoped", "mehanik", "monter", "oblikovalec", "odvetnik", "optik", "pedagog", "prevajalec", "programer",
      "psiholog", "računovodja", "redar", "rudar", "skrbnik", "slaščičar", "snemalec", "svetovalec", "tehnik", "tolmač",
      "urednik", "upravnik", "vulkanizer", "vzgojitelj", "zobotehnik", "železničar"
    ],
    hard: [
      "anesteziolog", "arheolog", "biokemik", "dermatolog", "epidemiolog", "fizioterapevt", "ilustrator", "infektolog", "izvršitelj", "kardiolog",
      "kriminalist", "mikrobiolog", "montažer", "nevrolog", "onkolog", "ortodont", "pediater", "pilot", "projektant", "radiolog",
      "reševalec", "restavrator", "revizor", "scenograf", "statistik", "strojevodja", "urbanist", "urolog", "žerjavist", "živinorejec",
      "astronom", "astronavt", "avtoličar", "antropolog", "avtoprevoznik", "animator", "agronom", "akrobat", "bibliotekar", "baletnik",
      "botanik", "babica", "blagajnik", "brusilec", "borzni posrednik", "barist", "bagerist", "cestar", "čebelar", "čarovnik",
      "čuvaj", "čistilka", "čipkarica", "čolnar", "časnikar", "dramaturg", "dirigent", "dekorater", "družinski zdravnik", "detektiv",
      "dramatik", "davčni svetovalec", "državni tožilec", "etnolog", "ekolog", "elektrotehnik", "elektroinženir", "fizik", "filozof", "fotoreporter",
      "filmski režiser", "finančnik", "geolog", "geograf", "glasbenik", "graver", "ginekolog", "gradbinec", "genetik", "hotelir",
      "harmonikar", "homeopat", "igralec", "inštalater", "inštruktor", "informatik", "inšpektor", "izumitelj", "jezikoslovec", "jamar",
      "jahač", "jedrski fizik", "juvelir", "javni uslužbenec", "koreograf", "kipar", "kirurg", "kartograf", "kamnosek", "kovač",
      "kurator", "klepar", "ključavničar", "kozmetik", "karikaturist", "komponist", "kaskader", "livar", "lončar", "lutkar",
      "logistik", "lekarnar", "lovec", "ladjedelec", "ličar", "meteorolog", "matematik", "mlinar", "mornar", "maser",
      "manekenka", "medicinska sestra", "modni oblikovalec", "notar", "napovedovalec", "nogometni sodnik", "navigator", "nevrokirurg", "ornitolog", "ortoped",
      "oskrbnik", "operni pevec", "operater", "osebni trener", "patolog", "psihiater", "prometnik", "potapljač", "papirničar", "paleontolog",
      "pogrebnik", "parketar", "pisatelj", "pomorščak", "pečar", "režiser", "računalničar", "rejec", "razvijalec", "reporter",
      "raziskovalec", "scenarist", "sociolog", "sedlar", "steklar", "stavbenik", "stevardesa", "skladatelj", "smetar", "socialni delavec",
      "seizmolog", "strojnik", "špediter", "šepetalec", "športni novinar", "šahist", "škof", "tapetnik", "taksist", "terapevt",
      "teolog", "tožilec", "tkalec", "tiskar", "tetovator", "turistični vodnik", "tonski mojster", "urar", "umetnik", "umetnostni zgodovinar",
      "virolog", "vinogradnik", "vratar", "vzdrževalec", "vojak", "varilec", "violinist", "vinar", "zlatar", "zgodovinar",
      "zoolog", "zeliščar", "zborovodja", "zvonar", "založnik", "zdravilec", "zasebni detektiv", "železokrivec", "žagar", "župnik",
      "žongler", "okulist", "paznik"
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
    "Argentina", "Armenija", "Avstralija", "Belorusija", "Bolgarija", "Bosna in Hercegovina", "Brazilija", "Ciper",
    "Čile", "Estonija", "Filipini", "Gruzija", "Indonezija", "Iran", "Izrael", "Japonska", "Južna Afrika",
    "Kolumbija", "Latvija", "Litva", "Luksemburg", "Maroko", "Moldavija", "Nizozemska", "Nova Zelandija",
    "Pakistan", "Portugalska", "Severna Makedonija", "Švica", "Tajska", "Tunizija", "Vietnam",
    "Združene države Amerike", "Združeno kraljestvo"
  ],
  hard: [
    "Afganistan", "Alžirija", "Andora", "Angola", "Antigva in Barbuda", "Azerbajdžan", "Bahami", "Bahrajn",
    "Bangladeš", "Barbados", "Belize", "Benin", "Bocvana", "Bolivija", "Brunej", "Burkina Faso", "Burundi",
    "Butan", "Čad", "Črna gora", "Demokratična republika Kongo", "Dominika", "Dominikanska republika", "Džibuti",
    "Ekvador", "Ekvatorialna Gvineja", "Eritreja", "Esvatini", "Etiopija", "Fidži", "Gabon", "Gambija",
    "Gana", "Grenada", "Gvajana", "Gvatemala", "Gvineja", "Gvineja Bissau", "Haiti", "Honduras", "Irak",
    "Jamajka", "Jemen", "Jordanija", "Južna Koreja", "Južni Sudan", "Kambodža", "Kamerun", "Katar",
    "Kazahstan", "Kenija", "Kirgizistan", "Kiribati", "Komori", "Kosovo", "Kostarika", "Kuba", "Kuvajt",
    "Laos", "Lesoto", "Libanon", "Liberija", "Libija", "Lihtenštajn", "Madagaskar", "Malavi", "Maldivi",
    "Malezija", "Mali", "Malta", "Maršalovi otoki", "Mavretanija", "Mavricij", "Mikronezija", "Mjanmar",
    "Monako", "Mongolija", "Mozambik", "Namibija", "Nauru", "Nepal", "Niger", "Nigerija", "Nikaragva",
    "Oman", "Palau", "Palestina", "Panama", "Papua Nova Gvineja", "Paragvaj", "Peru", "Republika Kongo",
    "Ruanda", "Rusija", "Salomonovi otoki", "Salvador", "Samoa", "San Marino", "Sao Tome in Principe",
    "Savdska Arabija", "Sejšeli", "Senegal", "Severna Koreja", "Sierra Leone", "Singapur", "Sirija",
    "Slonokoščena obala", "Somalija", "Srednjeafriška republika", "Sudan", "Surinam", "Sveta Lucija",
    "Sveti Krištof in Nevis", "Sveti Vincencij in Grenadine", "Šrilanka", "Tadžikistan", "Tanzanija", "Togo",
    "Tonga", "Trinidad in Tobago", "Turkmenistan", "Tuvalu", "Uganda", "Urugvaj", "Uzbekistan", "Vanuatu",
    "Vatikan", "Venezuela", "Vzhodni Timor", "Zambija", "Združeni arabski emirati", "Zelenortski otoki",
    "Zimbabve"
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
