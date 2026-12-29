const MODEL = [
  { id: 'deberta', nama: 'DeBERTa-v3', metode: 'Zero-shot' },
  { id: 'distilbert', nama: 'DistilBERT', metode: 'Zero-shot' },
  { id: 'finbert', nama: 'FinBERT', metode: 'Finetuned' },
  { id: 'bert', nama: 'BERT', metode: 'Finetuned' },
];

async function panggil(isi) {
  const r = await fetch(window.API_URL || 'api.php', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(isi) });
  const d = await r.json().catch(() => ({ error: 'Server tidak merespons dengan benar.' }));
  if (!r.ok) throw new Error(d.error);
  return d;
}

const KATEGORI = ['Bank account and transfer', 'Credit card', 'Credit reporting', 'Debt collection and management',
  'Mortgage', 'Payday and personal loan', 'Prepaid card', 'Student loan', 'Vehicle loan or lease'];

Vue.createApp({
  data: () => ({
    teks: '', baru: '', tambahan: [], sibuk: false, halaman: 'klasifikasi', modeBaru: false, giliran: 0,
    model: MODEL, kategori: KATEGORI,
    hasil: null, dikirim: null, dipilih: null, cache: {}, galatJelas: '',
    contoh: [
      { nama: 'Utang bukan milik saya', teks: 'A collection agency keeps calling about a debt I never owed and it now appears on my credit report, dropping my score by 80 points.' },
      { nama: 'Biaya overdraft rekening', teks: 'The bank charged me three overdraft fees in one day on my checking account even though my deposit had already cleared.' },
      { nama: 'Kartu kredit dibobol', teks: 'Someone made purchases on my credit card that I did not authorize and the card company refuses to remove the charges.' },
    ],
  }),
  computed: {
    selesai() { return Object.keys(this.hasil || {}).length; },
    tampilHasil() { return !!this.hasil && !this.sibuk; },
    judul() {
      if (this.sibuk) return 'Membaca keluhan';
      if (this.hasil) return this.utama ? this.utama.label : 'Tidak ada hasil';
      return this.modeBaru ? 'Uji kategori baru' : 'Keluhan ini masuk kategori apa?';
    },
    subjudul() {
      if (this.sibuk) return `${this.selesai} dari 4 model selesai. Hasil muncul setelah semuanya selesai.`;
      if (this.hasil) return this.ringkasan;
      return this.modeBaru ? 'Tambahkan kategori yang belum ada, lalu lihat apakah model memilihnya.'
        : 'Tulis keluhan, lalu bandingkan jawaban empat model beserta alasannya.';
    },
    kelompok() {
      return [['Zero-shot', 'Zero-shot, tanpa data keluhan'], ['Finetuned', 'Finetuned, dilatih data keluhan']]
        .map(([metode, judul]) => ({ metode, judul, model: MODEL.filter(m => m.metode === metode) }));
    },
    // label terbanyak; bila seri, ikut FinBERT
    utama() {
      // model finetuned tidak mengenal kategori tambahan, jadi tidak ikut suara bila kedua zero-shot sepakat memilihnya
      const [a, b] = [this.hasil.deberta, this.hasil.distilbert];
      if (a?.label === b?.label && this.dikirim.tambahan.includes(a?.label)) return a;
      const ada = ['finbert', 'deberta', 'distilbert', 'bert'].map(id => this.hasil[id]).filter(h => h?.label);
      const suara = l => ada.filter(h => h.label === l).length;
      return ada.reduce((a, b) => (suara(b.label) > suara(a.label) ? b : a), ada[0]);
    },
    kategoriBaru() { return !!this.utama && this.dikirim.tambahan.includes(this.utama.label); },
    ringkasan() {
      if (!this.utama) return 'Semua model gagal. Lihat keterangan di tabel.';
      const ada = MODEL.filter(m => this.hasil[m.id]?.label && !this.takBerlaku(m.id));
      const sepakat = ada.filter(m => this.hasil[m.id].label === this.utama.label).length;
      if (this.kategoriBaru) return `Kategori baru. ${sepakat} dari ${ada.length} model zero-shot memilihnya, FinBERT dan BERT tidak dilatih dengan kategori ini.`;
      if (ada.length === 1) return `Hanya ${ada[0].nama} yang tersedia saat ini.`;
      const beda = ada.filter(m => this.hasil[m.id].label !== this.utama.label)
        .map(m => ` ${m.nama} memilih ${this.hasil[m.id].label}.`).join('');
      return `${sepakat} dari ${ada.length} model sepakat.` + beda;
    },
    penjelasan() { return this.cache[this.dipilih]; },
  },
  methods: {
    bisaDipilih(id) { return !!this.hasil?.[id]?.label && !this.takBerlaku(id); },
    angka: n => n.toFixed(2).replace('.', ','),
    tingkat: s => (s >= 0.66 ? 't3' : s >= 0.33 ? 't2' : s >= 0.15 ? 't1' : ''),
    bukaBaru() { this.batal(); this.halaman = 'klasifikasi'; this.modeBaru = true; },
    tutupBaru() { this.modeBaru = false; this.tambahan = []; this.baru = ''; },
    batal() { this.giliran++; this.sibuk = false; this.hasil = null; this.dipilih = null; this.galatJelas = ''; },
    ujiLain() { this.batal(); this.teks = ''; },
    takBerlaku(id) { return MODEL.find(m => m.id === id).metode === 'Finetuned' && !this.sibuk && this.kategoriBaru; },
    tambah() {
      const k = this.baru.trim();
      if (k && !KATEGORI.includes(k) && !this.tambahan.includes(k) && this.tambahan.length < 10) this.tambahan.push(k);
      this.baru = '';
    },
    async klasifikasi() {
      this.sibuk = true;
      this.hasil = {};
      this.cache = {};
      this.dipilih = null;
      this.galatJelas = '';
      this.dikirim = { text: this.teks, tambahan: [...this.tambahan] };
      const giliran = ++this.giliran; // hasil dari klasifikasi yang dibatalkan diabaikan
      // berurutan, FinBERT dulu karena paling cepat
      for (const id of ['finbert', 'bert', 'distilbert', 'deberta']) {
        let h;
        try {
          h = await panggil({ aksi: 'prediksi', model: id, ...this.dikirim });
        } catch (e) {
          h = { error: e.message };
        }
        if (giliran !== this.giliran) return;
        this.hasil[id] = h;
      }
      this.sibuk = false;
      const awal = ['deberta', 'finbert', 'distilbert', 'bert'].find(id => this.hasil[id].label && !this.takBerlaku(id));
      if (awal) this.pilih(awal);
    },
    async pilih(id) {
      this.dipilih = id;
      this.galatJelas = '';
      if (this.cache[id]) return;
      const cache = this.cache; // diganti saat klasifikasi ulang
      try {
        const d = await panggil({ aksi: 'jelaskan', model: id, text: this.dikirim.text, label: this.hasil[id].label });
        cache[id] = d.kata;
      } catch (e) {
        if (this.dipilih === id) this.galatJelas = e.message;
      }
    },
  },
}).mount('#app');
