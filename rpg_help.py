"""Menu !help."""
import discord

BAGIAN = {
    "dasar": ("🧭 Dasar",
              "`!profil` lihat karakter\n"
              "`!inv` lihat tas\n"
              "`!equip <nama>` pakai senjata/armor dari tas\n"
              "`!top [uang|gem]` papan peringkat (default: level)"),
    "cari": ("⛏️ Cari bahan & XP",
             "`!mine` menambang (kadang 💎)\n"
             "`!fish` memancing\n"
             "`!hunt` berburu\n"
             "`!monster` bunuh monster\n"
             "`!panel` tampilkan tombol ⛏️🎣🏹⚔️ supaya tidak perlu mengetik\n"
             "Hasil `!mine`, `!fish`, `!hunt`, `!monster` juga punya tombol.\n"
             "Semuanya memberi XP. Level naik = HP, mana, ATK naik."),
    "toko": ("🛒 Shop",
             "`!shop` lihat toko (isi berganti tiap 3 jam)\n"
             "`!buy <nomor|nama> [jumlah]` beli\n"
             "`!sell <nama> [jumlah|all]` jual\n"
             "`!sell semua` jual semua bahan\n"
             "💵 didapat dari menjual barang.\n"
             "💎 didapat dari mining (langka) & chest. "
             "Barang 🟠 Legenda dan 🔴 Mitos dibeli pakai 💎.\n"
             "Ada barang langka yang tidak dijual di shop."),
    "enchant": ("✨ Enchant & Gacha",
                "`!enchant <senjata|armor>` naikkan level (pakai 💎, maks +10)\n"
                "`!gacha [10]` tarik gacha pakai 💵 (bisa dapat barang eksklusif)\n"
                "`!open [jumlah]` buka Chest Kayu"),
    "dungeon": ("🏰 Dungeon",
                "`!dungeon` lawan bos sesuai levelmu. Tekan tombol tiap giliran:\n"
                "⚔️ Serang • ✨ Skill (25 mana) • 🧪 Potion HP • 🏃 Kabur\n"
                "⚠️ **Kalau kalah, senjata & armor yang dipakai HILANG.**\n"
                "Beli **Jimat Pelindung** untuk melindunginya sekali.\n"
                "Beli Potion HP di shop untuk bertahan lebih lama."),
    "pet": ("🐾 Pet",
            "`!pet` lihat pet\n"
            "`!pet hatch` tetaskan telur (beli di shop)\n"
            "`!pet feed <makanan> [jumlah|all]` beri makan\n"
            "Makanan dari shop, memancing, dan berburu. "
            "Pet level tinggi menambah ATK & DEF."),
}


def bantuan(kategori=None):
    if kategori and kategori.lower() in BAGIAN:
        judul, isi = BAGIAN[kategori.lower()]
        return discord.Embed(title=judul, description=isi,
                             color=discord.Color.blurple())
    e = discord.Embed(
        title="📖 Bantuan Game RPG",
        description="Ketik `!help <dasar|cari|toko|enchant|dungeon|pet>` untuk detail.",
        color=discord.Color.blurple())
    for judul, isi in BAGIAN.values():
        e.add_field(name=judul, value=isi, inline=False)
    e.set_footer(text="Mulai: !mine → !sell semua → !shop → !monster → !dungeon")
    return e
