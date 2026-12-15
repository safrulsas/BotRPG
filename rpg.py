
import json
import os
import random
import time

import discord

from rpg_help import bantuan

PREFIX = "!"
RPG_CHANNEL_IDS = []  # ID CHANNEL tertentu (int)
ADMIN_IDS = []        # isi ID Discord-mu (int) supaya jadi admin, contoh: [123456789012345678]
FILE_DATA = "rpg_data.json"
CASH, GEM = "💵", "💎"

# ============================================================ DATA GAME
RARITY = ["common", "uncommon", "rare", "epic", "legendary", "mythic"]
EMOJI = {"common": "⚪", "uncommon": "🟢", "rare": "🔵",
         "epic": "🟣", "legendary": "🟠", "mythic": "🔴"}
HARGA = {"common": 100, "uncommon": 600, "rare": 2500, "epic": 9000,
         "legendary": 60, "mythic": 160}          # legend & mythic pakai 💎
JUAL = {"common": 40, "uncommon": 240, "rare": 1000, "epic": 3600,
        "legendary": 12000, "mythic": 40000}

# id, nama, tipe, rarity, stat (ATK/DEF), dijual di shop?
GEAR = [
    ("pedang_kayu", "Pedang Kayu", "senjata", "common", 6, True),
    ("belati_berkarat", "Belati Berkarat", "senjata", "common", 8, True),
    ("pedang_besi", "Pedang Besi", "senjata", "uncommon", 14, True),
    ("kapak_perang", "Kapak Perang", "senjata", "uncommon", 16, True),
    ("pedang_baja", "Pedang Baja", "senjata", "rare", 26, True),
    ("tombak_perak", "Tombak Perak", "senjata", "rare", 29, True),
    ("pedang_api", "Pedang Api", "senjata", "epic", 44, True),
    ("kapak_guntur", "Kapak Guntur", "senjata", "epic", 48, True),
    ("pedang_cahaya", "Pedang Cahaya", "senjata", "legendary", 68, True),
    ("sabit_bayangan", "Sabit Bayangan", "senjata", "legendary", 72, True),
    ("excalibur_naga", "Excalibur Naga", "senjata", "mythic", 110, True),
    ("baju_kain", "Baju Kain", "armor", "common", 3, True),
    ("rompi_kulit", "Rompi Kulit", "armor", "common", 5, True),
    ("zirah_besi", "Zirah Besi", "armor", "uncommon", 9, True),
    ("jubah_penyihir", "Jubah Penyihir", "armor", "uncommon", 10, True),
    ("zirah_baja", "Zirah Baja", "armor", "rare", 17, True),
    ("jubah_perak", "Jubah Perak", "armor", "rare", 19, True),
    ("zirah_naga_muda", "Zirah Naga Muda", "armor", "epic", 29, True),
    ("jubah_petir", "Jubah Petir", "armor", "epic", 32, True),
    ("zirah_cahaya", "Zirah Cahaya", "armor", "legendary", 46, True),
    ("baju_bayangan", "Baju Bayangan", "armor", "legendary", 50, True),
    ("zirah_dewa_naga", "Zirah Dewa Naga", "armor", "mythic", 75, True),
    # eksklusif: TIDAK dijual di shop (gacha & drop bos)
    ("palu_titan", "Palu Titan", "senjata", "epic", 52, False),
    ("pedang_pembelah_langit", "Pedang Pembelah Langit", "senjata", "legendary", 80, False),
    ("tongkat_dunia_lain", "Tongkat Dunia Lain", "senjata", "mythic", 125, False),
    ("zirah_penjaga_abadi", "Zirah Penjaga Abadi", "armor", "legendary", 54, False),
    ("zirah_dimensi", "Zirah Dimensi", "armor", "mythic", 85, False),
]

ITEMS = {}
for _id, _nama, _tipe, _r, _stat, _shop in GEAR:
    ITEMS[_id] = dict(nama=_nama, tipe=_tipe, r=_r, stat=_stat, shop=_shop,
                      harga=HARGA[_r], gem=_r in ("legendary", "mythic"),
                      jual=JUAL[_r])


def barang(id, nama, tipe, r, jual, **extra):
    ITEMS[id] = dict(nama=nama, tipe=tipe, r=r, jual=jual, shop=False,
                     gem=False, **extra)


# bahan (dijual jadi 💵)
barang("batu", "Batu", "bahan", "common", 6)
barang("bijih_besi", "Bijih Besi", "bahan", "common", 18)
barang("bijih_perak", "Bijih Perak", "bahan", "uncommon", 50)
barang("bijih_emas", "Bijih Emas", "bahan", "rare", 130)
barang("kristal", "Kristal Murni", "bahan", "epic", 320)
barang("taring_goblin", "Taring Goblin", "bahan", "common", 14)
barang("kulit_hewan", "Kulit Hewan", "bahan", "common", 24)
barang("kulit_orc", "Kulit Orc", "bahan", "uncommon", 60)
barang("inti_golem", "Inti Golem", "bahan", "rare", 160)
barang("sisik_naga", "Sisik Naga", "bahan", "epic", 420)
# makanan: dijual atau diberikan ke pet (xp = XP pet)
barang("ikan_teri", "Ikan Teri", "makanan", "common", 8, xp=5)
barang("ikan_koi", "Ikan Koi", "makanan", "uncommon", 55, xp=12)
barang("ikan_emas", "Ikan Emas Legendaris", "makanan", "epic", 420, xp=40)
barang("daging_kelinci", "Daging Kelinci", "makanan", "common", 14, xp=6)
barang("daging_rusa", "Daging Rusa", "makanan", "uncommon", 40, xp=11)
barang("daging_naga", "Daging Naga Kecil", "makanan", "epic", 360, xp=38)
barang("makanan_pet", "Makanan Pet", "makanan", "common", 20, xp=10)
# lain-lain
barang("potion_hp", "Potion HP", "potion", "common", 40)
barang("jimat", "Jimat Pelindung", "jimat", "rare", 500)
barang("telur_pet", "Telur Pet", "telur", "uncommon", 200)
barang("telur_langka", "Telur Langka", "telur", "epic", 2500)  # hanya gacha
barang("chest_kayu", "Chest Kayu", "chest", "common", 100)
for _id, _harga in (("makanan_pet", 60), ("potion_hp", 150), ("jimat", 2000),
                    ("telur_pet", 800)):
    ITEMS[_id].update(shop=True, harga=_harga)

SHOP_TETAP = ["pedang_kayu", "baju_kain", "potion_hp", "makanan_pet",
              "telur_pet", "jimat"]
SHOP_GANTI_DETIK = 3 * 3600  # isi shop berganti tiap 3 jam
SHOP_BOBOT = {"common": 36, "uncommon": 30, "rare": 20, "epic": 9,
              "legendary": 4, "mythic": 1}
GACHA_HARGA = 500
GACHA_BOBOT = {"common": 52, "uncommon": 28, "rare": 12, "epic": 6,
               "legendary": 1.7, "mythic": 0.3}

# peluang drop aktivitas: (item, bobot)
TABEL = {
    "mine": [("batu", 45), ("bijih_besi", 28), ("bijih_perak", 15),
             ("bijih_emas", 7), ("kristal", 1.5), ("chest_kayu", 3.5)],
    "fish": [("ikan_teri", 55), ("ikan_koi", 28), ("ikan_emas", 3),
             ("chest_kayu", 5)],
    "hunt": [("daging_kelinci", 40), ("kulit_hewan", 28), ("daging_rusa", 20),
             ("daging_naga", 3), ("chest_kayu", 4)],
}
MINE_GEM = 0.04  # 4% dapat 💎 saat mining (langka)
DROP_MONSTER = [["taring_goblin", "kulit_hewan", "batu"],            # lv < 15
                ["bijih_perak", "kulit_orc", "bijih_besi"],          # lv < 30
                ["inti_golem", "kristal", "sisik_naga"]]             # lv 30+
NAMA_MONSTER = ["Slime", "Goblin", "Serigala", "Orc", "Troll", "Golem",
                "Wyvern", "Iblis", "Ksatria Kegelapan", "Naga Muda"]
COOLDOWN = {"mine": 45, "fish": 40, "hunt": 50, "monster": 60,
            "dungeon": 300, "gacha": 3}

# bos dungeon: (level minimal, nama, emoji, hp, atk, def, xp, drop langka)
BOSS = [
    (1, "Raja Goblin", "👺", 254, 22, 5, 80, "palu_titan"),
    (5, "Troll Gua", "🧌", 465, 36, 9, 200, "palu_titan"),
    (10, "Ratu Laba-laba", "🕷️", 800, 54, 15, 450, "palu_titan"),
    (15, "Ksatria Mayat", "💀", 1212, 82, 24, 800, "zirah_penjaga_abadi"),
    (20, "Golem Batu Kuno", "🗿", 1510, 112, 30, 1300, "zirah_penjaga_abadi"),
    (25, "Penyihir Kegelapan", "🧙", 1870, 137, 37, 2000, "pedang_pembelah_langit"),
    (30, "Wyvern Petir", "🐉", 2256, 166, 45, 3000, "pedang_pembelah_langit"),
    (35, "Raja Iblis Api", "😈", 2791, 194, 56, 4200, "zirah_dimensi"),
    (40, "Hydra Abadi", "🐍", 3337, 222, 66, 5800, "zirah_dimensi"),
    (45, "Naga Void", "🌌", 4004, 255, 80, 8000, "tongkat_dunia_lain"),
]

# pet: nama, rarity, bonus ATK & DEF per level pet
PET = {
    "kucing": ("Kucing", "common", 0.6, 0.4),
    "anjing": ("Anjing", "common", 0.8, 0.3),
    "burung_hantu": ("Burung Hantu", "uncommon", 1.0, 0.6),
    "rubah": ("Rubah Ekor Sembilan", "rare", 1.6, 0.9),
    "serigala": ("Serigala Perak", "epic", 2.4, 1.3),
    "phoenix": ("Phoenix", "legendary", 3.4, 2.0),
    "naga_mini": ("Naga Mini", "mythic", 4.6, 3.0),
}
TELUR = {"telur_pet": {"kucing": 35, "anjing": 35, "burung_hantu": 20,
                       "rubah": 8, "serigala": 1.8, "phoenix": 0.2},
         "telur_langka": {"rubah": 40, "serigala": 35, "phoenix": 17,
                          "naga_mini": 8}}
PET_MAX = 20
LEVEL_MAX = 50

# ============================================================ DATA PEMAIN
data = {}
sedang_dungeon = set()  # id pemain yang sedang bertarung di dungeon


def muat():
    global data
    try:
        with open(FILE_DATA, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}


def simpan():
    with open(FILE_DATA + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(FILE_DATA + ".tmp", FILE_DATA)  # ganti sekaligus, aman


def ambil(uid):
    """Ambil data pemain (dibuat otomatis kalau belum ada)."""
    uid = str(uid)
    if uid not in data:
        data[uid] = {
            "level": 1, "xp": 0, "cash": 0, "gems": 0,
            "items": {},                                       # {id: jumlah}
            "equip": {"senjata": "pedang_kayu", "armor": "baju_kain"},
            "ench": {},                                        # {id: level}
            "pet": None,                                       # {jenis, level, xp}
            "cd": {},
        }
    return data[uid]


muat()


# ============================================================ FUNGSI BANTU
def nama(id):
    return f"{EMOJI[ITEMS[id]['r']]} {ITEMS[id]['nama']}"


def ada(p, id):
    return p["items"].get(id, 0)


def tambah(p, id, n=1):
    p["items"][id] = ada(p, id) + n


def kurang(p, id, n=1):
    if ada(p, id) < n:
        return False
    p["items"][id] -= n
    if p["items"][id] <= 0:
        del p["items"][id]
    return True


def daftar(drops):
    return ", ".join(f"{n}x {nama(i)}" for i, n in drops.items()) or "-"


def bar(sekarang, maks, panjang=10):
    isi = round(panjang * min(max(sekarang, 0), maks) / maks)
    return "▰" * isi + "▱" * (panjang - isi)


def embed(judul, teks="", warna=None):
    return discord.Embed(title=judul, description=teks,
                         color=warna or discord.Color.blurple())


def cari(query, kandidat):
    """Cari id item dari nama. Return (id, pesan_error)."""
    q = query.lower().replace("_", " ").strip()
    cocok = [i for i in kandidat
             if q == i.replace("_", " ") or q == ITEMS[i]["nama"].lower()]
    cocok = cocok or [i for i in kandidat
                      if q in i.replace("_", " ") or q in ITEMS[i]["nama"].lower()]
    if len(cocok) == 1:
        return cocok[0], None
    if not cocok:
        return None, f"Item **{query}** tidak ditemukan."
    return None, "Namanya kurang spesifik: " + ", ".join(
        ITEMS[i]["nama"] for i in cocok[:5])


def pisah_jumlah(args):
    """['ikan', 'teri', '3'] -> ('ikan teri', 3). Kata 'all' -> -1."""
    if len(args) > 1 and args[-1].isdigit():
        return " ".join(args[:-1]), max(1, min(int(args[-1]), 999))
    if len(args) > 1 and args[-1].lower() in ("all", "semua"):
        return " ".join(args[:-1]), -1
    return " ".join(args), 1


def xp_butuh(level):
    return int(25 * level ** 1.5)


def tambah_xp(p, xp):
    """Tambah XP, return teks kalau naik level."""
    teks = []
    if p["level"] >= LEVEL_MAX:
        return teks
    p["xp"] += xp
    while p["level"] < LEVEL_MAX and p["xp"] >= xp_butuh(p["level"]):
        p["xp"] -= xp_butuh(p["level"])
        p["level"] += 1
        teks.append(f"🎉 Naik ke **level {p['level']}**!")
    return teks


def cooldown(p, jenis):
    """Return sisa detik cooldown (0 = boleh jalan, sekaligus mulai cooldown)."""
    sisa = int(p["cd"].get(jenis, 0) - time.time())
    if sisa > 0:
        return sisa
    p["cd"][jenis] = time.time() + COOLDOWN[jenis]
    return 0


def bonus_pet(p):
    pet = p["pet"]
    if not pet:
        return 0, 0
    _, _, a, d = PET[pet["jenis"]]
    return int(pet["level"] * a), int(pet["level"] * d)


def stat(p):
    lv = p["level"]
    atk, df = 5 + 2 * lv, lv // 3
    for slot in ("senjata", "armor"):
        id = p["equip"].get(slot)
        if id:
            nilai = int(ITEMS[id]["stat"] * (1 + 0.08 * p["ench"].get(id, 0)))
            if slot == "senjata":
                atk += nilai
            else:
                df += nilai
    pa, pd = bonus_pet(p)
    return dict(atk=atk + pa, df=df + pd, hp=100 + 18 * (lv - 1),
                mana=30 + 4 * (lv - 1))


def damage(atk, df, kali=1.0):
    return max(1, int(atk * random.uniform(0.85, 1.15) * kali) - int(df * 0.6))


def pilih(tabel):
    return random.choices([t[0] for t in tabel], [t[1] for t in tabel])[0]


def isi_shop():
    """Isi shop sekarang. Berganti tiap 3 jam, sama untuk semua orang."""
    periode = int(time.time() // SHOP_GANTI_DETIK)
    rng = random.Random(periode)
    pool = {r: [i for i, it in ITEMS.items() if it["r"] == r and it["shop"]
                and it["tipe"] in ("senjata", "armor")
                and i not in SHOP_TETAP] for r in RARITY}
    ganti = []
    while len(ganti) < 6:
        r = rng.choices(RARITY, [SHOP_BOBOT[x] for x in RARITY])[0]
        if pool[r]:
            item = rng.choice(pool[r])
            if item not in ganti:
                ganti.append(item)
    ganti.sort(key=lambda i: RARITY.index(ITEMS[i]["r"]))
    sisa = SHOP_GANTI_DETIK - int(time.time() % SHOP_GANTI_DETIK)
    return SHOP_TETAP + ganti, sisa


# ============================================================ PERINTAH
def cmd_profil(msg, p, args):
    st = stat(p)
    xp = (f"{p['xp']}/{xp_butuh(p['level'])}" if p["level"] < LEVEL_MAX
          else "MAX")
    e = embed(f"📜 Profil {msg.author.display_name}", warna=discord.Color.gold())
    e.add_field(name=f"Level {p['level']}",
                value=f"{bar(p['xp'], xp_butuh(p['level']))} XP {xp}",
                inline=False)
    e.add_field(name="Stat", value=(f"❤️ HP {st['hp']}\n🔷 Mana {st['mana']}\n"
                                    f"⚔️ ATK {st['atk']}\n🛡️ DEF {st['df']}"))
    e.add_field(name="Dompet", value=f"{CASH} {p['cash']:,}\n{GEM} {p['gems']:,}")
    pakai = []
    for slot in ("senjata", "armor"):
        id = p["equip"].get(slot)
        plus = f" +{p['ench'][id]}" if id and p["ench"].get(id) else ""
        pakai.append(f"{slot.title()}: {nama(id) + plus if id else '*kosong*'}")
    e.add_field(name="Perlengkapan", value="\n".join(pakai), inline=False)
    if p["pet"]:
        n, r, _, _ = PET[p["pet"]["jenis"]]
        e.add_field(name="Pet", value=f"{EMOJI[r]} {n} (lv {p['pet']['level']})")
    boss = bos_level(p["level"])
    e.add_field(name="Bos dungeon", value=f"{boss[2]} {boss[1]}")
    return e


def cmd_inv(msg, p, args):
    e = embed(f"🎒 Tas {msg.author.display_name}", warna=discord.Color.gold())
    kelompok = {"senjata": "Senjata", "armor": "Armor", "bahan": "Bahan",
                "makanan": "Makanan", "potion": "Potion", "chest": "Chest",
                "telur": "Telur", "jimat": "Jimat"}
    for tipe, judul in kelompok.items():
        baris = [f"{n}x {nama(i)}" for i, n in p["items"].items()
                 if ITEMS[i]["tipe"] == tipe]
        if baris:
            e.add_field(name=judul, value="\n".join(baris)[:1000])
    if not p["items"]:
        e.description = "Tasmu kosong. Coba `!mine`, `!fish`, atau `!hunt`."
    e.set_footer(text=f"{CASH} {p['cash']:,}   {GEM} {p['gems']:,}")
    return e


def cmd_shop(msg, p, args):
    isi, sisa = isi_shop()
    baris = []
    for n, id in enumerate(isi, 1):
        it = ITEMS[id]
        harga = f"{it['harga']:,}{GEM if it['gem'] else CASH}"
        info = {"senjata": f"ATK {it.get('stat')}", "armor": f"DEF {it.get('stat')}",
                "potion": "pulihkan HP di dungeon", "jimat": "cegah gear hilang",
                "telur": "jadi pet", "makanan": "makanan pet"}[it["tipe"]]
        baris.append(f"**{n}.** {nama(id)} • {info} • {harga}")
    e = embed("🛒 Shop", "\n".join(baris), discord.Color.green())
    e.set_footer(text=f"Berganti dalam {sisa // 3600}j {sisa % 3600 // 60}m • "
                      "beli: !buy <nomor> [jumlah]")
    return e


def cmd_buy(msg, p, args):
    if not args:
        return "Pakai: `!buy <nomor|nama> [jumlah]`"
    isi, _ = isi_shop()
    if args[0].isdigit():
        no = int(args[0])
        if not 1 <= no <= len(isi):
            return f"Nomor shop 1-{len(isi)}."
        id = isi[no - 1]
        n = int(args[1]) if len(args) > 1 and args[1].isdigit() else 1
    else:
        query, n = pisah_jumlah(args)
        id, err = cari(query, isi)
        if err:
            return err
    n = max(1, min(n, 99))
    it = ITEMS[id]
    total = it["harga"] * n
    dompet = "gems" if it["gem"] else "cash"
    if p[dompet] < total:
        return f"Saldo kurang. Butuh {total:,}{GEM if it['gem'] else CASH}."
    p[dompet] -= total
    tambah(p, id, n)
    return f"✅ Membeli {n}x {nama(id)} seharga {total:,}{GEM if it['gem'] else CASH}."


def cmd_sell(msg, p, args):
    if not args:
        return "Pakai: `!sell <nama> [jumlah|all]` atau `!sell semua` (semua bahan)."
    if args[0].lower() in ("semua", "all") and len(args) == 1:
        terjual = {i: n for i, n in p["items"].items()
                   if ITEMS[i]["tipe"] == "bahan"}
        if not terjual:
            return "Kamu tidak punya bahan."
        total = sum(ITEMS[i]["jual"] * n for i, n in terjual.items())
        for i, n in terjual.items():
            kurang(p, i, n)
        p["cash"] += total
        return embed("💰 Jual semua bahan",
                     f"{daftar(terjual)}\nTotal **{total:,}**{CASH}",
                     discord.Color.green())
    query, n = pisah_jumlah(args)
    id, err = cari(query, list(p["items"]))
    if err:
        return err
    n = ada(p, id) if n == -1 else n
    if not kurang(p, id, n):
        return f"Kamu hanya punya {ada(p, id)}x itu."
    total = ITEMS[id]["jual"] * n
    p["cash"] += total
    return f"💰 Terjual {n}x {nama(id)} seharga **{total:,}**{CASH}."


def cmd_equip(msg, p, args):
    if not args:
        return "Pakai: `!equip <nama senjata/armor di tas>`"
    punya = [i for i in p["items"] if ITEMS[i]["tipe"] in ("senjata", "armor")]
    id, err = cari(" ".join(args), punya)
    if err:
        return err
    slot = ITEMS[id]["tipe"]
    lama = p["equip"].get(slot)
    kurang(p, id)
    if lama:
        tambah(p, lama)  # yang lama kembali ke tas
    p["equip"][slot] = id
    return f"✅ Kamu memakai {nama(id)}."


def cmd_enchant(msg, p, args):
    slot = {"senjata": "senjata", "weapon": "senjata", "armor": "armor",
            "baju": "armor"}.get(args[0].lower()) if args else None
    if not slot:
        return f"Pakai: `!enchant senjata` atau `!enchant armor` (pakai {GEM})."
    id = p["equip"].get(slot)
    if not id:
        return "Slot itu kosong."
    lv = p["ench"].get(id, 0)
    if lv >= 10:
        return "Sudah enchant maksimal (+10)."
    biaya = 2 * (lv + 1)
    if p["gems"] < biaya:
        return f"Butuh {biaya}{GEM} untuk naik ke +{lv + 1}."
    p["gems"] -= biaya
    peluang = 1.0 if lv < 3 else 0.8 if lv < 6 else 0.6 if lv < 8 else 0.4
    if random.random() < peluang:
        p["ench"][id] = lv + 1
        return f"✨ Berhasil! {nama(id)} jadi **+{lv + 1}** (-{biaya}{GEM}, +8% stat)."
    return f"💥 Gagal. {biaya}{GEM} hangus, item tidak rusak."


def aktivitas(jenis, judul):
    def jalan(msg, p, args):
        sisa = cooldown(p, jenis)
        if sisa:
            return f"⏳ Tunggu {sisa} detik lagi."
        drops = {}
        for _ in range(1 if jenis == "fish" else random.choice([1, 1, 2])):
            id = pilih(TABEL[jenis])
            drops[id] = drops.get(id, 0) + 1
        for id, n in drops.items():
            tambah(p, id, n)
        baris = [daftar(drops)]
        if jenis == "mine" and random.random() < MINE_GEM:
            p["gems"] += 1
            baris.append(f"✨ Kamu menemukan **1**{GEM}!")
        xp = (8 if jenis == "hunt" else 6) + 2 * p["level"]
        baris.append(f"+{xp} XP")
        baris += tambah_xp(p, xp)
        return embed(judul, "\n".join(baris), discord.Color.teal())
    return jalan


def cmd_monster(msg, p, args):
    sisa = cooldown(p, "monster")
    if sisa:
        return f"⏳ Tunggu {sisa} detik lagi."
    lv = p["level"]
    mon = random.choice(NAMA_MONSTER[:min(len(NAMA_MONSTER), lv // 5 + 2)])
    tier = 0 if lv < 15 else 1 if lv < 30 else 2
    drops = {}
    for _ in range(random.choice([1, 1, 2])):
        id = random.choice(DROP_MONSTER[tier])
        drops[id] = drops.get(id, 0) + 1
    if random.random() < 0.06:
        drops["chest_kayu"] = 1
    for id, n in drops.items():
        tambah(p, id, n)
    xp = 10 + 3 * lv
    baris = [f"Kamu mengalahkan **{mon}**!", f"Drop: {daftar(drops)}", f"+{xp} XP"]
    baris += tambah_xp(p, xp)
    return embed("⚔️ Monster", "\n".join(baris), discord.Color.green())


def cmd_gacha(msg, p, args):
    n = 10 if args and args[0] == "10" else 1
    biaya = GACHA_HARGA * n - (GACHA_HARGA // 2 if n == 10 else 0)
    if p["cash"] < biaya:
        return f"Uang kurang. Butuh {biaya:,}{CASH}."
    if cooldown(p, "gacha"):
        return "⏳ Tunggu sebentar."
    p["cash"] -= biaya
    pool = {r: [i for i, it in ITEMS.items() if it["r"] == r and (
        it["tipe"] in ("senjata", "armor") or i in ("potion_hp", "jimat",
        "telur_pet", "telur_langka", "makanan_pet"))] for r in RARITY}
    hasil = []
    for _ in range(n):
        r = random.choices(RARITY, [GACHA_BOBOT[x] for x in RARITY])[0]
        id = random.choice(pool[r])
        tambah(p, id)
        hasil.append(("✨ " if RARITY.index(r) >= 3 else "") + nama(id))
    return embed(f"🎰 Gacha x{n}", "\n".join(hasil) + f"\n\n-{biaya:,}{CASH}",
                 discord.Color.purple())


def cmd_open(msg, p, args):
    n = ada(p, "chest_kayu")
    if not n:
        return "Kamu tidak punya Chest Kayu."
    n = min(n, int(args[0])) if args and args[0].isdigit() else 1
    isi, gems = {}, 0
    for _ in range(n):
        kurang(p, "chest_kayu")
        for _ in range(random.randint(2, 3)):
            id = random.choice(["batu", "bijih_besi", "bijih_perak", "potion_hp",
                                "makanan_pet", "ikan_koi", "kulit_hewan"])
            isi[id] = isi.get(id, 0) + random.randint(1, 3)
        if random.random() < 0.2:                # 20% ada 💎
            gems += random.randint(1, 3)
    for id, jml in isi.items():
        tambah(p, id, jml)
    p["gems"] += gems
    teks = daftar(isi) + (f"\n✨ **{gems}**{GEM}!" if gems else "")
    return embed(f"🎁 Membuka {n} chest", teks, discord.Color.gold())


def cmd_pet(msg, p, args):
    sub = args[0].lower() if args else ""
    if sub == "hatch":
        if p["pet"]:
            return "Kamu sudah punya pet."
        telur = "telur_langka" if ada(p, "telur_langka") else "telur_pet"
        if not kurang(p, telur):
            return "Kamu tidak punya telur. Beli **Telur Pet** di `!shop`."
        tabel = TELUR[telur]
        jenis = random.choices(list(tabel), list(tabel.values()))[0]
        p["pet"] = {"jenis": jenis, "level": 1, "xp": 0}
        n, r, _, _ = PET[jenis]
        return f"🥚 Telur menetas! Kamu mendapat {EMOJI[r]} **{n}**."
    if not p["pet"]:
        return "Kamu belum punya pet. Beli Telur Pet di `!shop`, lalu `!pet hatch`."
    pet = p["pet"]
    if sub == "feed":
        makanan = [i for i in p["items"] if ITEMS[i]["tipe"] == "makanan"]
        query, n = pisah_jumlah(args[1:])
        if not args[1:]:
            return "Pakai: `!pet feed <makanan> [jumlah|all]`"
        id, err = cari(query, makanan)
        if err:
            return err
        n = ada(p, id) if n == -1 else n
        if pet["level"] >= PET_MAX:
            return "Pet-mu sudah level maksimal."
        if not kurang(p, id, n):
            return "Jumlah makanan tidak cukup."
        pet["xp"] += ITEMS[id]["xp"] * n
        naik = 0
        while pet["level"] < PET_MAX and pet["xp"] >= 20 * pet["level"]:
            pet["xp"] -= 20 * pet["level"]
            pet["level"] += 1
            naik += 1
        teks = f"🍖 Pet makan {n}x {nama(id)}."
        return teks + (f"\n🎉 Naik ke **level {pet['level']}**!" if naik else "")
    n, r, _, _ = PET[pet["jenis"]]
    pa, pd = bonus_pet(p)
    e = embed(f"🐾 {EMOJI[r]} {n}", warna=discord.Color.orange())
    e.add_field(name=f"Level {pet['level']}",
                value=f"{bar(pet['xp'], 20 * pet['level'])}\n"
                      f"{pet['xp']}/{20 * pet['level']} XP")
    e.add_field(name="Bonus", value=f"⚔️ ATK +{pa}\n🛡️ DEF +{pd}")
    e.set_footer(text="Beri makan: !pet feed <makanan>")
    return e


# ============================================================ DUNGEON
def bos_level(level):
    boss = BOSS[0]
    for b in BOSS:
        if level >= b[0]:
            boss = b
    return boss


def hadiah_menang(p, boss, info):
    """Beri hadiah setelah mengalahkan bos. Return embed."""
    _, bn, emoji, _, _, _, b_xp, langka = boss
    drops = {}
    if random.random() < 0.7:
        drops["chest_kayu"] = 1
    if random.random() < 0.2:
        drops["potion_hp"] = 1
    if random.random() < 0.08:
        drops[langka] = 1                          # barang eksklusif!
    for id, n in drops.items():
        tambah(p, id, n)
    gems = random.randint(0, 1 + p["level"] // 12)
    p["gems"] += gems
    baris = [f"Kamu mengalahkan {emoji} **{bn}**!", info, f"+{b_xp} XP",
             f"Drop: {daftar(drops)}"]
    if gems:
        baris.append(f"✨ +{gems}{GEM}")
    if langka in drops:
        baris.append("🌟 **DROP LANGKA!**")
    baris += tambah_xp(p, b_xp)
    return embed("🏆 Dungeon selesai", "\n".join(baris), discord.Color.green())


def hukuman_kalah(p, boss, info):
    """Kalah: senjata & armor yang dipakai hilang (kecuali ada jimat)."""
    if kurang(p, "jimat"):
        akhir = "Kamu tewas, tapi **Jimat Pelindung** menyelamatkan perlengkapanmu."
    else:
        hilang = [nama(i) for i in p["equip"].values() if i]
        for id in p["equip"].values():
            p["ench"].pop(id, None)
        p["equip"] = {"senjata": None, "armor": None}
        akhir = ("Perlengkapan yang hilang:\n- " + "\n- ".join(hilang)
                 if hilang else "Untung tidak ada perlengkapan yang hilang.")
    return embed(f"💀 Kalah dari {boss[1]}", f"{info}\n\n{akhir}",
                 discord.Color.red())


class Dungeon(discord.ui.View):
    """Pertarungan bos bergiliran. Pemain menekan tombol di tiap giliran."""

    def __init__(self, uid, p, boss):
        super().__init__(timeout=180)
        self.uid, self.p, self.boss = uid, p, boss
        self.st = stat(p)
        self.hp, self.mana, self.bos_hp = self.st["hp"], self.st["mana"], boss[3]
        self.giliran = 0
        self.log = []
        self.status = "jalan"          # jalan / menang / kalah / kabur
        self.pesan = None
        self.segarkan()

    def segarkan(self):
        """Perbarui tombol: skill mati kalau mana kurang, potion tampil jumlahnya."""
        self.skill.disabled = self.mana < 25
        self.potion.label = f"Potion x{ada(self.p, 'potion_hp')}"
        self.potion.disabled = ada(self.p, "potion_hp") == 0

    def info(self):
        st = self.st
        return (f"❤️ {bar(self.hp, st['hp'])} {max(self.hp, 0)}/{st['hp']}\n"
                f"🔷 {bar(self.mana, st['mana'])} {self.mana}/{st['mana']}")

    def tampil(self):
        _, bn, emoji, b_hp, _, _, _, _ = self.boss
        e = embed(f"{emoji} {bn}", warna=discord.Color.dark_red())
        e.add_field(name="Bos", value=(f"{bar(self.bos_hp, b_hp)}\n"
                                       f"❤️ {max(self.bos_hp, 0)}/{b_hp}"),
                    inline=False)
        e.add_field(name="Kamu", value=self.info(), inline=False)
        if self.log:
            e.add_field(name=f"Giliran {self.giliran}",
                        value="\n".join(self.log), inline=False)
        e.set_footer(text="Skill: 25 mana, damage x2.2 • bos mengamuk tiap 4 giliran")
        return e

    def giliran_pemain(self, jenis):
        """Jalankan aksi pemain lalu balasan bos. Return pesan error / None."""
        _, bn, _, _, b_atk, b_df, _, _ = self.boss
        self.log = []
        if jenis == "kabur":
            self.status = "kabur"
            return None
        if jenis == "serang":
            dmg = damage(self.st["atk"], b_df)
            self.bos_hp -= dmg
            self.log.append(f"⚔️ Kamu menyerang: **{dmg}** damage.")
        elif jenis == "skill":
            if self.mana < 25:
                return "Mana kurang (butuh 25)."
            self.mana -= 25
            dmg = damage(self.st["atk"], b_df, 2.2)
            self.bos_hp -= dmg
            self.log.append(f"✨ Skill! **{dmg}** damage.")
        elif jenis == "potion":
            if not kurang(self.p, "potion_hp"):
                return "Kamu tidak punya Potion HP."
            self.hp = min(self.st["hp"], self.hp + self.st["hp"] // 2)
            self.log.append("🧪 Kamu minum Potion HP (+50% HP).")

        if self.bos_hp <= 0:
            self.status = "menang"
            return None
        self.giliran += 1
        amuk = self.giliran % 4 == 0
        dmg = damage(b_atk, self.st["df"], 1.7 if amuk else 1.0)
        self.hp -= dmg
        self.log.append(f"{'💥 Bos mengamuk' if amuk else '🩸 Bos menyerang'}: "
                        f"kamu kena **{dmg}**.")
        self.mana = min(self.st["mana"], self.mana + 6)   # regen mana
        if self.hp <= 0:
            self.hp = 0
            self.status = "kalah"
        return None

    def akhiri(self):
        """Terapkan hasil akhir. Return embed hasil."""
        sedang_dungeon.discard(self.uid)
        info = f"{self.info()}\n{self.giliran} giliran"
        if self.status == "menang":
            hasil = hadiah_menang(self.p, self.boss, info)
        elif self.status == "kalah":
            hasil = hukuman_kalah(self.p, self.boss, info)
        else:
            hasil = embed("🏃 Kabur", "Kamu keluar dari dungeon tanpa kehilangan apa pun.")
        simpan()
        return hasil

    async def aksi(self, inter, jenis):
        if inter.user.id != self.uid:
            await inter.response.send_message("Ini bukan dungeon-mu.", ephemeral=True)
            return
        err = self.giliran_pemain(jenis)
        if err:
            await inter.response.send_message(err, ephemeral=True)
            return
        if self.status != "jalan":
            hasil = self.akhiri()
            self.stop()
            await inter.response.edit_message(embeds=[self.tampil(), hasil], view=None)
            return
        simpan()
        self.segarkan()
        await inter.response.edit_message(embed=self.tampil(), view=self)

    @discord.ui.button(label="Serang", emoji="⚔️", style=discord.ButtonStyle.danger)
    async def serang(self, inter, tombol):
        await self.aksi(inter, "serang")

    @discord.ui.button(label="Skill", emoji="✨", style=discord.ButtonStyle.primary)
    async def skill(self, inter, tombol):
        await self.aksi(inter, "skill")

    @discord.ui.button(label="Potion", emoji="🧪", style=discord.ButtonStyle.success)
    async def potion(self, inter, tombol):
        await self.aksi(inter, "potion")

    @discord.ui.button(label="Kabur", emoji="🏃", style=discord.ButtonStyle.secondary)
    async def kabur(self, inter, tombol):
        await self.aksi(inter, "kabur")

    async def on_timeout(self):
        """3 menit tidak ada aksi = dianggap kabur."""
        if self.status != "jalan":
            return
        self.status = "kabur"
        hasil = self.akhiri()
        if self.pesan:
            try:
                await self.pesan.edit(embeds=[hasil], view=None)
            except discord.HTTPException:
                pass


async def cmd_dungeon(msg, p, args):
    sisa = cooldown(p, "dungeon")
    if sisa:
        return f"⏳ Dungeon baru bisa dimasuki lagi {sisa // 60}m {sisa % 60}d lagi."
    boss = bos_level(p["level"])
    view = Dungeon(msg.author.id, p, boss)
    e = view.tampil()
    e.description = (f"Rekomendasi: level {boss[0] + 1}+ dengan perlengkapan setara.\n"
                     "⚠️ **Kalau kalah, senjata & armor yang dipakai hilang** "
                     "(kecuali punya Jimat Pelindung).")
    sedang_dungeon.add(msg.author.id)
    try:
        view.pesan = await msg.reply(embed=e, view=view, mention_author=False)
    except Exception:
        sedang_dungeon.discard(msg.author.id)
        raise
    return None  # pesan sudah dikirim


def cmd_top(msg, p, args):
    """Papan peringkat: !top (level), !top uang, !top gem."""
    jenis = args[0].lower() if args else "level"
    if jenis in ("uang", "cash"):
        kunci, judul = (lambda d: d["cash"]), f"Uang {CASH}"
        nilai = lambda d: f"{d['cash']:,}{CASH}"
    elif jenis in ("gem", "gems"):
        kunci, judul = (lambda d: d["gems"]), f"Gem {GEM}"
        nilai = lambda d: f"{d['gems']:,}{GEM}"
    else:
        kunci, judul = (lambda d: (d["level"], d["xp"])), "Level"
        nilai = lambda d: f"level {d['level']}"
    urut = sorted(data.items(), key=lambda kv: kunci(kv[1]), reverse=True)[:10]
    medali = ["🥇", "🥈", "🥉"]
    baris = []
    for n, (uid, d) in enumerate(urut, 1):
        member = msg.guild.get_member(int(uid))
        pemain = member.display_name if member else f"<@{uid}>"
        baris.append(f"{medali[n - 1] if n <= 3 else f'**{n}.**'} {pemain} • {nilai(d)}")
    e = embed(f"🏆 Peringkat {judul}", "\n".join(baris) or "Belum ada pemain.",
              discord.Color.gold())
    e.set_footer(text="!top  •  !top uang  •  !top gem")
    return e


def cmd_help(msg, p, args):
    return bantuan(args[0] if args else None)


# ============================================================ ADMIN
def target_admin(msg, args):
    """Ambil target (orang yang di-mention) dan sisa argumen tanpa mention."""
    if not msg.mentions:
        return None, args
    return msg.mentions[0], [a for a in args if not a.startswith("<@")]


def cmd_give(msg, p, args):
    target, sisa = target_admin(msg, args)
    kunci = {"cash": "cash", "uang": "cash", "gem": "gems",
             "gems": "gems"}.get(sisa[0].lower()) if sisa else None
    if not target or not kunci or len(sisa) < 2 or not sisa[1].isdigit():
        return "Pakai: `!give @user <cash|gem> <jumlah>`"
    n = int(sisa[1])
    ambil(target.id)[kunci] += n
    simbol = CASH if kunci == "cash" else GEM
    return f"✅ {target.mention} menerima {n:,}{simbol}."


def cmd_giveitem(msg, p, args):
    target, sisa = target_admin(msg, args)
    if not target or not sisa:
        return "Pakai: `!giveitem @user <nama item> [jumlah]`"
    query, n = pisah_jumlah(sisa)
    id, err = cari(query, list(ITEMS))
    if err:
        return err
    n = max(1, n)
    tambah(ambil(target.id), id, n)
    return f"✅ {target.mention} menerima {n}x {nama(id)}."


def cmd_setlevel(msg, p, args):
    target, sisa = target_admin(msg, args)
    if not target or not sisa or not sisa[0].isdigit():
        return f"Pakai: `!setlevel @user <1-{LEVEL_MAX}>`"
    t = ambil(target.id)
    t["level"], t["xp"] = max(1, min(int(sisa[0]), LEVEL_MAX)), 0
    return f"✅ Level {target.mention} sekarang **{t['level']}**."


def cmd_reset(msg, p, args):
    target, _ = target_admin(msg, args)
    if not target:
        return "Pakai: `!reset @user` (menghapus semua data RPG-nya)."
    data.pop(str(target.id), None)
    return f"🗑️ Data RPG {target.mention} direset."


def cmd_admin(msg, p, args):
    return embed("🛠️ Perintah admin", (
        "`!give @user <cash|gem> <jumlah>`\n"
        "`!giveitem @user <nama item> [jumlah]`\n"
        "`!setlevel @user <level>`\n"
        "`!reset @user`"), discord.Color.dark_gold())


# ============================================================ TOMBOL AKTIVITAS
class AksiView(discord.ui.View):
    """Tombol Mine / Fish / Hunt / Monster, jadi tidak perlu mengetik `!`."""

    def __init__(self, uid):
        super().__init__(timeout=180)
        self.uid = uid
        self.pesan = None

    async def jalan(self, inter, perintah):
        if inter.user.id != self.uid:
            await inter.response.send_message(
                "Ini bukan tombolmu. Ketik `!panel` untuk punyamu.", ephemeral=True)
            return
        if self.uid in sedang_dungeon:
            await inter.response.send_message(
                "⚔️ Kamu sedang bertarung di dungeon!", ephemeral=True)
            return
        hasil = PERINTAH[perintah](None, ambil(self.uid), [])
        simpan()
        if isinstance(hasil, discord.Embed):
            await inter.response.edit_message(embed=hasil, view=self)
        else:  # masih cooldown: pesannya hanya terlihat olehmu
            await inter.response.send_message(hasil, ephemeral=True)

    @discord.ui.button(label="Mine", emoji="⛏️", style=discord.ButtonStyle.primary)
    async def tombol_mine(self, inter, tombol):
        await self.jalan(inter, "mine")

    @discord.ui.button(label="Fish", emoji="🎣", style=discord.ButtonStyle.primary)
    async def tombol_fish(self, inter, tombol):
        await self.jalan(inter, "fish")

    @discord.ui.button(label="Hunt", emoji="🏹", style=discord.ButtonStyle.success)
    async def tombol_hunt(self, inter, tombol):
        await self.jalan(inter, "hunt")

    @discord.ui.button(label="Monster", emoji="⚔️", style=discord.ButtonStyle.danger)
    async def tombol_monster(self, inter, tombol):
        await self.jalan(inter, "monster")

    async def on_timeout(self):
        """Lepas tombol kalau 3 menit tidak dipakai."""
        if self.pesan:
            try:
                await self.pesan.edit(view=None)
            except discord.HTTPException:
                pass


def cmd_panel(msg, p, args):
    return embed("🎮 Panel aktivitas",
                 "Tekan tombol di bawah untuk menambang, memancing, berburu, "
                 "atau melawan monster. Tiap aktivitas punya jeda sendiri.",
                 discord.Color.teal())


# ============================================================ ROUTER
PERINTAH = {
    "profil": cmd_profil, "p": cmd_profil, "inv": cmd_inv, "i": cmd_inv,
    "shop": cmd_shop, "toko": cmd_shop, "buy": cmd_buy, "beli": cmd_buy,
    "sell": cmd_sell, "jual": cmd_sell, "equip": cmd_equip,
    "enchant": cmd_enchant, "enc": cmd_enchant,
    "mine": aktivitas("mine", "⛏️ Menambang"),
    "fish": aktivitas("fish", "🎣 Memancing"),
    "hunt": aktivitas("hunt", "🏹 Berburu"),
    "monster": cmd_monster, "mob": cmd_monster,
    "dungeon": cmd_dungeon, "dg": cmd_dungeon,
    "gacha": cmd_gacha, "open": cmd_open, "pet": cmd_pet,
    "top": cmd_top, "lb": cmd_top, "help": cmd_help, "panel": cmd_panel,
}
# perintah yang hasilnya diberi tombol aktivitas
AKSI_CMD = {"mine", "fish", "hunt", "monster", "mob", "panel"}
# perintah yang boleh dipakai saat sedang bertarung di dungeon
ADMIN_PERINTAH = {"give": cmd_give, "giveitem": cmd_giveitem,
                  "setlevel": cmd_setlevel, "reset": cmd_reset,
                  "admin": cmd_admin}
BOLEH_SAAT_DUNGEON = {"help", "profil", "p", "inv", "i", "shop", "toko", "top", "lb"}


async def proses_rpg(message):
    """Return True kalau pesan adalah perintah RPG (sudah ditangani)."""
    if message.author.bot or message.guild is None:
        return False
    if not message.content.startswith(PREFIX):
        return False
    bagian = message.content[len(PREFIX):].split()
    if not bagian or (bagian[0].lower() not in PERINTAH
                      and bagian[0].lower() not in ADMIN_PERINTAH):
        return False
    if RPG_CHANNEL_IDS and message.channel.id not in RPG_CHANNEL_IDS:
        return False

    nama_cmd = bagian[0].lower()
    if nama_cmd in ADMIN_PERINTAH and message.author.id not in ADMIN_IDS:
        await message.reply("⛔ Perintah ini khusus admin.", mention_author=False)
        return True
    if message.author.id in sedang_dungeon and nama_cmd not in BOLEH_SAAT_DUNGEON:
        await message.reply("⚔️ Kamu sedang bertarung di dungeon!",
                            mention_author=False)
        return True

    fungsi = PERINTAH.get(nama_cmd) or ADMIN_PERINTAH[nama_cmd]
    hasil = fungsi(message, ambil(message.author.id), bagian[1:])
    if hasattr(hasil, "__await__"):      # cmd_dungeon bersifat async
        hasil = await hasil
    simpan()
    kw = {"mention_author": False}
    view = None
    if nama_cmd in AKSI_CMD:
        view = AksiView(message.author.id)
        kw["view"] = view
    if isinstance(hasil, discord.Embed):
        terkirim = await message.reply(embed=hasil, **kw)
    elif hasil:
        terkirim = await message.reply(hasil, **kw)
    else:
        terkirim = None
    if view and terkirim:
        view.pesan = terkirim
    return True
