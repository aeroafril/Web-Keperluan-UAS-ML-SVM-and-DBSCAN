// [nama kolom, judul, pilihan [nilai, teks]] - nilai harus sama dengan dataset
const harga = [['low', 'Rendah'], ['med', 'Sedang'], ['high', 'Tinggi'], ['vhigh', 'Sangat tinggi']];
const spesifikasi = [
    ['buying', 'Harga beli', harga],
    ['maint', 'Biaya perawatan', harga],
    ['doors', 'Jumlah pintu', [['2', '2'], ['3', '3'], ['4', '4'], ['5more', '5+']]],
    ['persons', 'Kapasitas orang', [['2', '2'], ['4', '4'], ['more', 'Lebih dari 4']]],
    ['lug_boot', 'Ukuran bagasi', [['small', 'Kecil'], ['med', 'Sedang'], ['big', 'Besar']]],
    ['safety', 'Keamanan', [['low', 'Rendah'], ['med', 'Sedang'], ['high', 'Tinggi']]],
];

document.getElementById('pilihan').innerHTML = spesifikasi.map(([nama, judul, opsi]) => `
    <fieldset>
        <legend>${judul}</legend>
        <div class="opsi">
        ${opsi.map(([nilai, teks]) => `
            <label><input type="radio" name="${nama}" value="${nilai}" required><span>${teks}</span></label>`).join('')}
        </div>
    </fieldset>`).join('');

document.getElementById('angka').innerHTML =
    ['Fresh', 'Milk', 'Grocery', 'Frozen', 'Detergents_Paper', 'Delicassen'].map(nama => `
        <label>${nama.replace('_', ' & ')}
        <input type="number" name="${nama}" min="0" step="any" required>
        </label>`).join('');

document.querySelectorAll('.tab').forEach(tab => tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => {
        t.setAttribute('aria-pressed', t === tab);
        document.getElementById(t.dataset.tab).hidden = t !== tab;
    });
}));

document.querySelectorAll('form').forEach(form => {
    const output = form.querySelector('output');
    const tombol = form.querySelector('.kirim');
    const bersihkan = () => {
        output.textContent = '';
        output.className = '';
        form.querySelectorAll('.skala li').forEach(li => li.classList.remove('aktif'));
    };

    // hasil lama dihapus kalau input diubah
    form.addEventListener('input', bersihkan);

    form.addEventListener('submit', async e => {
        e.preventDefault();
        bersihkan();
        tombol.disabled = true;
        try {
        const res = await fetch(form.dataset.url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(Object.fromEntries(new FormData(form))),
        });
        const hasil = await res.json();
        if (hasil.status !== 'success') throw new Error(hasil.message);
        output.textContent = hasil.prediction;
        form.querySelector(`[data-kelas="${hasil.kelas}"]`)?.classList.add('aktif');
        } catch (err) {
        output.className = 'error';
        output.textContent = 'Gagal memproses: ' + err.message;
        } finally {
        tombol.disabled = false;
        }
    });
});