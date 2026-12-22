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
      "ajvar", "avokado", "borovnica", "brokoli", "cvetača", "česen", "čips", "čufti", "dvopek", "golaž",
      "govedina", "hrenovka", "jota", "klobasa", "kumarica", "lešnik", "lazanja", "marmelada", "marelica", "nektarina",
      "omaka", "pašteta", "pečenka", "pomaranča", "prepečenec", "radič", "rezanci", "salama", "sendvič", "skuta",
      "sladoled", "smetana", "špinača", "testenine", "vanilija", "zavitek", "zelenjava", "žganci"
    ],
    hard: [
      "baklava", "brancin", "brodet", "brusketa", "čemaž", "dagnje", "falafel", "focaccia", "frtalja", "fuži",
      "gibanica", "gorgonzola", "hobotnica", "hummus", "jagenjček", "kajmak", "kapre", "karamela", "kaviar",
      "kimči", "koromač", "kuskus", "losos", "matevž", "medenjaki", "mineštra", "mojito", "njoki", "ocvirki",
      "ohrovt", "oljivada", "omleta", "papardele", "pašticada", "piadina", "pitaja", "pršut", "ramstek", "ričet",
      "rožmarin", "sardoni", "skuša", "sufle", "šafran", "šparglji", "tataki", "tempura", "tiramisu", "žolca",
      "artičoka", "aronija", "amarant", "anis", "aspik", "arašidi", "bazilika", "brusnica", "buhtelj", "bezeg",
      "bulgur", "bešamel", "bageta", "bograč", "blitva", "burek", "cimet", "cikorija", "cmoki", "cvrtje",
      "čili", "čičerika", "čokolada", "črni ribez", "črni tartuf", "čevapčiči", "datelj", "drobtine", "drobnjak", "dunajski zrezek",
      "džem", "divjačina", "dimljeni losos", "enolončnica", "ekler", "endivija", "ementalec", "espreso", "francoska solata", "frikase",
      "figa", "flancati", "granatno jabolko", "grenivka", "gvakamole", "gobova juha", "gorčica", "hren", "halva", "hruškovec",
      "hamburger", "ingver", "inčuni", "idrijski žlikrofi", "indijski orešček", "jetrca", "ješprenj", "jastog", "jajčevec", "jabolčni zavitek",
      "jakobove pokrovače", "karpačo", "koriander", "kardamom", "kumina", "kvinoja", "kutina", "kranjska klobasa", "kremna rezina", "kruhovi cmoki",
      "kislo zelje", "krof", "kuhano vino", "leča", "liči", "limeta", "lisičke", "lovor", "luštrek", "lignji",
      "limonada", "lubenica", "muškatni orešček", "majaron", "melancana", "mocarela", "mandelj", "malinovec", "marcipan", "musaka",
      "maskarpone", "mangold", "narezek", "nugat", "nešplja", "nabodala", "nadev", "narastek", "oregano", "oliva",
      "ostriga", "oslič", "orada", "obara", "orehova potica", "paelja", "parmezan", "polenta", "potica", "pistacija",
      "palačinka", "prekmurska gibanica", "praženec", "pesto", "profiterol", "pastinak", "pehtran", "peteršilj", "prekajena postrv", "rabarbara",
      "ratatuj", "redkev", "rižota", "rukola", "ravioli", "rakovica", "rostbif", "ribez", "rozine", "sarma",
      "segedin", "suši", "sezam", "soja", "sardelna pašteta", "sirovi štruklji", "skutni cmoki", "smokva", "sladki krompir", "škampi",
      "školjke", "šmoren", "špageti", "štruklji", "šipek", "šampinjon", "šara", "špehovka", "tabule", "tartuf",
      "tofu", "timijan", "tolminc", "tapioka", "topinambur", "tortelini", "tortilja", "tuna", "umešana jajca", "uštipki",
      "vaflji", "vampi", "vanilijev rogljiček", "vrtna kreša", "vinski kis", "vrzote", "zelena", "zrezek", "zdrob", "zaseka",
      "zlevanka", "zelenjavna juha", "žlikrofi", "žajbelj", "želatina", "žabji kraki", "žitarice", "žitna kava"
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
      "žirafa", "žolna"
    ],
    hard: [
      "belouška", "človeška ribica", "dihur", "divokoza", "gad", "gaur", "gekon", "gibon", "glista", "goral",
      "ibis", "kačji pastir", "kakadu", "kapibara", "kasuar", "kozorog", "leming", "mandril", "mantaraja",
      "močerad", "narval", "netopir", "noj", "okapi", "oposum", "ornitorink", "pasavec", "pegatka",
      "pelikan", "podlasica", "potočnica", "sipa", "smrdokavra", "surikata", "šarenka", "tapir", "termit",
      "uharica", "vidrica", "vombat", "vrana", "zlatovranka", "žerjav", "žličarka", "ždral",
      "alpaka", "anakonda", "albatros", "aksolotl", "agama", "alpski kozliček", "afriški slon", "bivol", "bizon",
      "bolha", "bramor", "beli medved", "brglez", "brancin", "barakuda", "babun", "cipelj", "cvrček", "cesarski pingvin",
      "čriček", "čuk", "čižek", "činčila", "črna vdova", "črna štorklja", "drozg", "detel", "divji prašič", "divji petelin",
      "divja raca", "dingo", "droplja", "dugong", "emu", "enodnevnica", "etiopski volk", "evropska vidra", "flamingo", "fosa",
      "fenek", "fretka", "gavial", "gnu", "grlica", "gosenica", "grizli", "gož", "hobotnica", "hrošč",
      "hermelin", "harpija", "hudournik", "hišna miš", "hribski urh", "impala", "indijski slon", "indijski nosorog", "jaguar", "jegulja",
      "jeseter", "jastog", "jerebica", "jak", "javanski nosorog", "krastača", "kobra", "komodoški varan", "kormoran", "kalamar",
      "kljunaš", "kragulj", "kresnica", "kolibri", "klop", "kuščar", "kraljeva kobra", "kojot", "kos", "kapucinka",
      "kit grbavec", "liska", "los", "lenivec", "lama", "losos", "leopard", "lišček", "lipan", "lubadar",
      "manati", "mrož", "merjasec", "mungo", "marabu", "metulj", "modras", "muflon", "morski konjiček", "morska zvezda",
      "morski ježek", "molj", "mravljinčar", "morska želva", "močvirska sklednica", "nutrija", "nilski konj", "nilski krokodil", "nočni metulj", "navadna čigra",
      "oslič", "osa", "obad", "ocelot", "orka", "orangutan", "orada", "pav", "postovka", "planinski orel",
      "polh", "plamenec", "pirana", "podgana", "puma", "pijavka", "pršica", "pavijan", "pupek", "pozidna kuščarica",
      "pikapolonica", "rdeča panda", "rakun", "rosomah", "rjavi medved", "rovka", "rdečeperka", "rogač", "salamander", "sinica",
      "skat", "sokol", "som", "stenica", "stonoga", "stržek", "slavec", "sršen", "skarabej", "srakoper",
      "snežni leopard", "slepec", "škorpijon", "ščinkavec", "škorec", "škrjanec", "škržat", "ščuka", "ščurek", "šimpanz",
      "šetlandski poni", "škamp", "tasmanski vrag", "tarantela", "triton", "tukan", "taščica", "tuna", "terier", "trakulja",
      "urh", "uhati tjulenj", "uhati netopir", "varan", "vrabec", "voluhar", "vešča", "vodni bivol", "vrtni polž",
      "vodni drsalec", "veveričja opica", "zlata ribica", "zelenec", "zelena rega", "zlata minica", "zlatovčica", "zlati prinašalec", "zlati šakal", "živorodna kuščarica",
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
      "daljnogled", "detektor", "diktafon", "drobilnik", "gasilnik", "gramofon", "harmonika", "izvijač", "kalkulator",
      "kandela", "karabin", "kaseta", "kompas", "kompresor", "konvektor", "kuhalnik", "mikroskop",
      "monitor", "multimeter", "napenjalec", "nitkovnik", "odpirač", "pasomerec", "pečica", "pladenj",
      "podstavek", "projektor", "radirka", "razpršilec", "reflektor", "skalpel", "spenjač", "stativ",
      "stružilo", "sušilec", "termovka", "tlakomer", "transformator", "trinožnik", "usmerjevalnik",
      "varovalka", "ventilator", "zibka", "žepnik", "žiroskop", "žličnik",
      "alarm", "akvarij", "antena", "armatura", "agregat", "album", "adapter", "alkotest", "avtosedež", "akumulator",
      "barometer", "blagajna", "balalajka", "bakla", "brusilnik", "boben", "bojler", "brizga", "cedilo", "citre",
      "cilinder", "cepin", "cerada", "cev", "cisterna", "cvetlični lonec", "čoln", "činele", "časopis", "čajnik",
      "črpalka", "črtna koda", "defibrilator", "dleto", "dežni plašč", "dron", "drsalke", "daljinski upravljalnik", "dvigalo", "duda",
      "džezva", "elektromotor", "enciklopedija", "etiketa", "epruveta", "etui", "ekspander", "ekran", "flavta", "frnikola",
      "fotelj", "fagot", "filter", "fascikel", "freza", "gugalnik", "girlanda", "glasbena skrinjica", "gong", "generator",
      "garderobna omara", "gnetilnik", "harfa", "harpuna", "hladilna torba", "hodulja", "halogenka", "igralna konzola", "inhalator", "indikator",
      "inkubator", "igralne karte", "jadrnica", "jermen", "jopič", "jambor", "jedilni pribor", "jakna", "jadro", "jeklenka",
      "klepsidra", "kljuka", "katapult", "klarinet", "krožna žaga", "kuhinjska tehtnica", "klešče", "kalejdoskop", "ksilofon", "kresilo",
      "kopalni plašč", "ključavnica", "kotalke", "lupa", "laserski kazalnik", "lestenec", "lopata", "lutka", "likalna deska", "lepilni trak",
      "lampijon", "lok", "lestev", "lutnja", "lijak", "metronom", "merilni trak", "modem", "mikrofon", "motika",
      "mlinček", "magnet", "motorna žaga", "megafon", "manometer", "mikrovalovna pečica", "naglavne slušalke", "nakovalo", "naprstnik", "nihalo",
      "naočniki", "namizna svetilka", "nalivno pero", "nalivnik", "osciloskop", "orgle", "orglice", "obesek", "okarina", "okvir",
      "ovratnica", "oblič", "osvežilec zraka", "otroški voziček", "opekač", "periskop", "pinceta", "podmornica", "pralni stroj", "pipeta",
      "padalo", "plug", "pomivalni stroj", "ptičja hišica", "preša", "propeler", "prenosni računalnik", "radiator", "revolver", "roleta",
      "ribežen", "ruleta", "robotski sesalnik", "ribiška palica", "radio", "rolka", "rikša", "razglednica", "stetoskop", "sekstant",
      "sončna ura", "sekira", "saksofon", "sod", "sidro", "semafor", "svečnik", "spalna vreča", "snežne verige", "sintetizator",
      "solnica", "strelovod", "šestilo", "šivalni stroj", "šilček", "šotor", "šahovnica", "šal", "šablona", "škatla",
      "šivanka", "škropilnica", "ščipalka", "škripec", "teleskop", "termometer", "trobenta", "tehtnica", "trampolin", "terarij",
      "tiskalnik", "tamburin", "toplotna črpalka", "taksimeter", "turbina", "ukulele", "uhani", "utež", "ustnik", "učbenik",
      "umivalnik", "urnik", "uglaševalnik", "violina", "violončelo", "vetromer", "viličar", "volan", "veriga", "vodna tehtnica",
      "voziček", "vreča", "vrtavka", "viseča mreža", "zavora", "zemljevid", "zavesa", "zobnik", "zvon", "zlatnik",
      "zaponka", "zračna blazina", "zrcalo", "zbiralnik", "žaga", "žebelj", "žara", "žica", "žepni nož", "žimnica",
      "žepna svetilka", "žepna ura"
    ]
  },
  mesto: {
    easy: [
      "ljubljana", "maribor", "celje", "kranj", "koper", "bled", "piran", "ptuj", "izola", "velenje"
    ],
    medium: [
      "domžale", "kamnik", "novo mesto", "murska sobota", "nova gorica", "trbovlje", "jesenice", "škofja loka",
      "slovenj gradec",
      "postojna", "kranjska gora", "portorož", "krško", "brežice", "tržič", "vrhnika", "slovenska bistrica"
    ],
    hard: [
      "idrija", "sežana", "tolmin", "kočevje", "črnomelj", "lendava", "žalec", "radovljica", "ilirska bistrica",
      "ankaran", "ajdovščina", "bovec", "bohinjska bistrica", "beltinci", "brezovica", "borovnica", "cerknica", "cerkno", "cerklje na gorenjskem",
      "črna na koroškem", "črenšovci", "čatež ob savi", "dravograd", "divača", "dolenjske toplice", "dobrna", "dol pri ljubljani", "dornava", "dobrovo",
      "fala", "fram", "gornja radgona", "grosuplje", "gorišnica", "gornji grad", "grad", "hrastnik", "hodoš", "hrpelje",
      "hoče", "horjul", "ivančna gorica", "izlake", "juršinci", "jezersko", "jurklošter", "kobarid", "kostanjevica na krki",
      "kanal", "kidričevo", "kozje", "komen", "kočevska reka", "laško", "litija", "lenart", "logatec", "lovrenc na pohorju",
      "ljutomer", "luče", "lesce", "metlika", "medvode", "mežica", "mengeš", "mozirje", "moravče", "muta",
      "miren", "mojstrana", "moravske toplice", "mokronog", "mirna peč", "nazarje", "naklo", "ormož", "odranci", "osilnica",
      "oplotnica", "otočec", "prevalje", "pivka", "podčetrtek", "polzela", "puconci", "prebold", "podvelka", "poljčane",
      "ribnica", "radenci", "radeče", "rogaška slatina", "rogatec", "ravne na koroškem", "ruše", "ribnica na pohorju", "radlje ob dravi", "rakek",
      "rateče", "sevnica", "slovenske konjice", "semič", "sodražica", "solčava", "strunjan", "stična", "sečovlje", "šentjur",
      "šoštanj", "šempeter pri gorici", "šmarje pri jelšah", "šmartno pri litiji", "škocjan", "štore", "šentilj", "šenčur", "šentjernej", "štanjel",
      "trebnje", "trzin", "turnišče", "unec", "vipava", "velike lašče", "vojnik", "vitanje", "videm", "vransko",
      "vodice", "vuzenica", "zagorje ob savi", "zreče", "zidani most", "zavrč", "žiri", "žužemberk", "železniki", "žirovnica",
      "žetale"
    ]
  },
  poklic: {
    easy: [
      "brivec", "čistilec", "dostavljavec", "elektrikar", "fotograf", "frizer", "gasilec", "gozdar", "hišnik",
      "kmet", "knjigar", "krojač", "kuhar", "lesar", "mesar", "mizar", "natakar", "novinar", "pek",
      "pekar", "pleskar", "policaj", "poštar", "prodajalec", "receptor", "ribič", "serviser", "slikar", "sobarica",
      "sodnik", "šofer", "šivilja", "tajnik", "tesar", "trener", "trgovec", "učitelj", "uradnik", "varnostnik",
      "varuška", "veterinar", "voznik", "vrtnar", "zdravnik", "zidar", "zobozdravnik", "župan"
    ],
    medium: [
      "analitik", "arhitekt", "avtomehanik", "bančnik", "biolog", "bolničar", "carinik", "cvetličar", "čevljar",
      "diplomat", "dimnikar", "ekonomist", "električar", "farmacevt", "geodet", "grafik", "inženir", "kemik",
      "knjižničar", "laborant", "lektor", "logoped", "mehanik", "monter", "oblikovalec", "odvetnik", "optik",
      "pedagog", "prevajalec", "programer", "psiholog", "računovodja", "redar", "rudar", "skrbnik", "slaščičar",
      "snemalec", "svetovalec", "tehnik", "tolmač", "urednik", "upravnik", "vulkanizer", "vzgojitelj",
      "zobotehnik", "železničar"
    ],
    hard: [
      "anesteziolog", "arheolog", "avdiolog", "biokemik", "dermatolog", "dietetik", "epidemiolog", "farmakolog",
      "fizioterapevt", "geoinformatik", "hidrolog", "ilustrator", "imunolog", "infektolog", "izvršitelj", "kardiolog",
      "konservator", "kriminalist", "leksikograf", "mikrobiolog", "montažer", "nevrolog", "oftalmolog", "onkolog",
      "optometrist", "ortodont", "pediater", "perfuzionist", "pilot", "projektant", "radiolog", "reševalec",
      "restavrator", "revizor", "scenograf", "sodnomedicinar", "statistik", "strojevodja", "surdopedagog",
      "toksikolog", "urbanist", "urolog", "vulkanolog", "žerjavist", "živilotec", "živinorejec",
      "astronom", "astronavt", "avtoličar", "antropolog", "avtoprevoznik", "animator", "aktuar", "agronom", "arborist", "akrobat",
      "alergolog", "bibliotekar", "baletnik", "botanik", "biofizik", "babica", "blagajnik", "brusilec", "borzni posrednik", "barist",
      "bagerist", "cestar", "citrar", "citolog", "čebelar", "čarovnik", "čuvaj", "čistilka", "čipkarica", "čolnar",
      "časnikar", "dramaturg", "dirigent", "dekorater", "družinski zdravnik", "detektiv", "dramatik", "demograf", "davčni svetovalec", "državni tožilec",
      "drogerist", "etnolog", "ekolog", "endokrinolog", "enolog", "entomolog", "elektrotehnik", "elektroinženir", "fizik", "filozof",
      "filolog", "fotoreporter", "forenzik", "filmski režiser", "finančnik", "geolog", "geograf", "glasbenik", "graver", "gastroenterolog",
      "ginekolog", "gerontolog", "gradbinec", "gledališki igralec", "genetik", "hematolog", "hotelir", "herpetolog", "histolog", "harmonikar",
      "homeopat", "harfist", "igralec", "inštalater", "inštruktor", "informatik", "inšpektor", "ihtiolog", "izumitelj", "jezikoslovec",
      "jamar", "jahač", "jeklar", "jedrski fizik", "juvelir", "javni uslužbenec", "jadralec", "koreograf", "kipar", "kirurg",
      "kartograf", "kamnosek", "kovač", "kurator", "klepar", "ključavničar", "kozmetik", "karikaturist", "komponist", "kovinostrugar",
      "kaskader", "lingvist", "livar", "lončar", "lutkar", "logistik", "lekarnar", "lovec", "letalski mehanik", "literarni kritik",
      "ladjedelec", "ličar", "meteorolog", "matematik", "mlinar", "mornar", "maser", "manekenka", "muzikolog", "mikolog",
      "metalurg", "masker", "medicinska sestra", "modni oblikovalec", "notar", "napovedovalec", "načrtovalec", "nefrolog", "nogometni sodnik", "navigator",
      "numizmatik", "nevrokirurg", "ornitolog", "ortoped", "orglar", "orodjar", "oceanograf", "oskrbnik", "operni pevec", "operater",
      "osebni trener", "patolog", "psihiater", "prometnik", "potapljač", "papirničar", "paleontolog", "pogrebnik", "pulmolog", "poklicni gasilec",
      "parketar", "pisatelj", "pomorščak", "pečar", "režiser", "računalničar", "revmatolog", "rentgenolog", "rejec", "razvijalec",
      "reporter", "ribogojec", "radijski napovedovalec", "raziskovalec", "scenarist", "sociolog", "sedlar", "steklar", "stavbenik", "stevardesa",
      "somelje", "skladatelj", "smetar", "socialni delavec", "seizmolog", "strojnik", "speleolog", "stomatolog", "strugar", "špediter",
      "štukater", "šepetalec", "športni novinar", "šahist", "šolski psiholog", "škof", "tapetnik", "taksist", "terapevt", "teolog",
      "tožilec", "tkalec", "tiskar", "travmatolog", "tetovator", "turistični vodnik", "tonski mojster", "urar", "umetnik", "usnjar",
      "umetnostni zgodovinar", "učenjak", "upravljavec", "uglaševalec klavirjev", "virolog", "vinogradnik", "vratar", "vzdrževalec", "vojak", "varilec",
      "violinist", "vinar", "veterinarski tehnik", "vodovodni inštalater", "zlatar", "zgodovinar", "zoolog", "zeliščar", "zaporniški paznik", "zavarovalni zastopnik",
      "zborovodja", "zvonar", "založnik", "zdravilec", "zobni tehnik", "zasebni detektiv", "železokrivec", "žagar", "živinozdravnik", "župnik",
      "žongler"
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
