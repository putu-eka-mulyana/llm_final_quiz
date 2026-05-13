INSERT OR IGNORE INTO medicines (
    id, name, category, description, indications, dosage_info, warnings, stock_info, price_info, is_active
) VALUES (
    1,
    'Paracetamol',
    'Analgesik',
    'Obat penurun demam dan pereda nyeri ringan sampai sedang.',
    'Demam, sakit kepala, nyeri otot.',
    'Gunakan sesuai aturan pada kemasan atau anjuran tenaga kesehatan.',
    'Hindari penggunaan berlebihan dan konsultasikan ke dokter bila ada penyakit hati.',
    'Tersedia',
    'Rp8.000 / strip',
    1
);

INSERT OR IGNORE INTO doctors (id, name, specialty, profile, is_active) VALUES
    (1, 'dr. Sinta Rahma', 'Dokter Umum', 'Dokter umum untuk konsultasi keluhan umum pasien.', 1);

INSERT OR IGNORE INTO doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, room, notes, is_active) VALUES
    (1, 1, 'Senin', '09:00', '12:00', 'Ruang 1', 'Datang 15 menit lebih awal.', 1),
    (2, 1, 'Rabu', '13:00', '16:00', 'Ruang 1', 'Datang 15 menit lebih awal.', 1);

INSERT OR IGNORE INTO medicine_faqs (id, medicine_id, question, answer) VALUES
    (1, 1, 'Apakah paracetamol boleh diminum setelah makan?', 'Umumnya boleh diminum sebelum atau sesudah makan sesuai aturan kemasan.'),
    (2, 1, 'Apakah paracetamol bisa untuk demam?', 'Paracetamol digunakan untuk membantu meredakan demam dan nyeri ringan sampai sedang.');


INSERT OR IGNORE INTO clinic_info (id, category, title, content) VALUES
    (1, 'alamat', 'Alamat Klinik', 'Jl. Melati No. 10, Bandung'),
    (2, 'jam_operasional', 'Jam Operasional', 'Senin sampai Sabtu, 08:00 - 20:00'),
    (3, 'pembayaran', 'Metode Pembayaran', 'Tunai, debit, dan QRIS tersedia.'),
    (4, 'kontak', 'Nomor Klinik', '0812-0000-1111');
