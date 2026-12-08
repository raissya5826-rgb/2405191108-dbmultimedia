<?php

namespace App\Services;

use Exception;
use Illuminate\Support\Facades\Http;

class CbirService
{
    /**
     * Mengirim file gambar ke server Python dan menerima 512 angka fitur.
     */
    public function extractFeatures(string $filePath, string $fileName): array
    {
        $url = config('services.cbir.url') . '/extract';

        // Kirim file dengan nama field "image" (harus sama dengan di app.py)
        $response = Http::timeout(30)
            ->attach('image', file_get_contents($filePath), $fileName)
            ->post($url);

        if ($response->failed()) {
            throw new Exception('Server Python menolak gambar: ' . $response->json('message'));
        }

        $features = $response->json('features');

        if (! is_array($features) || count($features) !== 512) {
            throw new Exception('Jumlah fitur dari Python tidak sama dengan 512.');
        }

        return $features;
    }

    /**
     * Menghitung Cosine Similarity antara dua vektor fitur.
     * Hasil 0 s.d. 1, semakin mendekati 1 semakin mirip.
     */
    public function cosineSimilarity(array $a, array $b): float
    {
        $dotProduct = 0; // A . B
        $normA = 0;      // |A| kuadrat
        $normB = 0;      // |B| kuadrat

        foreach ($a as $i => $nilaiA) {
            $nilaiB = $b[$i] ?? 0;

            $dotProduct += $nilaiA * $nilaiB;
            $normA += $nilaiA * $nilaiA;
            $normB += $nilaiB * $nilaiB;
        }

        if ($normA == 0 || $normB == 0) {
            return 0; // hindari pembagian dengan nol
        }

        return $dotProduct / (sqrt($normA) * sqrt($normB));
    }
}