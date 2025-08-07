// script.js

// 1. Ambil semua elemen HTML yang kita butuhkan
const analyzeBtn = document.getElementById('analyze-btn');
const textInput = document.getElementById('text-input');
const resultsContainer = document.getElementById('results-container');
const loader = document.getElementById('loader');

// 2. Tambahkan event listener ke tombol
analyzeBtn.addEventListener('click', async () => {
    const text = textInput.value;

    // Validasi sederhana: jangan kirim jika input kosong
    if (text.trim() === '') {
        alert('Tolong masukkan teks yang ingin dianalisis.');
        return;
    }

    // 3. Tampilkan loader dan bersihkan hasil sebelumnya
    loader.classList.remove('hidden');
    resultsContainer.innerHTML = '';
    
    try {
        // 4. Kirim data ke backend menggunakan Fetch API
        const response = await fetch('http://localhost:5000/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text_to_analyze: text
            })
        });

        const data = await response.json();

        // 5. Panggil fungsi untuk menampilkan hasil
        displayResults(data);

    } catch (error) {
        console.error('Error:', error);
        resultsContainer.innerHTML = `<p style="color: red;">Terjadi kesalahan saat menghubungi server. Pastikan server backend Anda sedang berjalan.</p>`;
    } finally {
        // 6. Selalu sembunyikan loader setelah selesai
        loader.classList.add('hidden');
    }
});

// Fungsi untuk membuat dan menampilkan kartu hasil
function displayResults(data) {
    if (data.error) {
        resultsContainer.innerHTML = `<p style="color: red;">Error dari AI: ${data.error}</p><p>Raw Output: ${data.raw_output || ''}</p>`;
        return;
    }
    
    // Fungsi format yang sedikit lebih cerdas
    const formatText = (text) => {
        if (!text) return 'Tidak ada data.';
        // Ubah tanda hubung di awal baris menjadi list item HTML
        // dan ubah newline menjadi tag <br>
        return text
            .split('\n')
            .map(line => line.trim().startsWith('-') ? `<li>${line.substring(1).trim()}</li>` : line)
            .join('')
            .replace(/\n/g, '<br>')
            .replace(/<li>/g, '<br>• ') // Tampilan alternatif untuk list
            .replace(/<\/li>/g, '');
    };

    resultsContainer.innerHTML = `
        <div class="card">
            <h3>Ringkasan Netral</h3>
            <p>${formatText(data.summary)}</p>
        </div>
        <div class="card">
            <h3>Analisis Nada Bahasa</h3>
            <p>${formatText(data.tone_analysis)}</p>
        </div>
        <div class="card">
            <h3>Identifikasi Kata Kunci Pemicu</h3>
            <p>${formatText(data.trigger_words)}</p>
        </div>
        <div class="card">
            <h3>Evaluasi Sumber Informasi</h3>
            <p>${formatText(data.source_evaluation)}</p>
        </div>
        <div class="card">
            <h3>Rekomendasi Langkah Kritis</h3>
            <p>${formatText(data.recommendations)}</p>
        </div>
    `;
}