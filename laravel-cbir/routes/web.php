<?php

use App\Http\Controllers\ImageController;
use Illuminate\Support\Facades\Route;

// Halaman utama langsung diarahkan ke daftar gambar
Route::get('/', function () {
    return redirect()->route('images.index');
});

// Route khusus WAJIB ditulis SEBELUM Route::resource
Route::get('/images/search', [ImageController::class, 'searchForm'])->name('images.search.form');
Route::post('/images/search', [ImageController::class, 'search'])->name('images.search');
Route::post('/images/reindex', [ImageController::class, 'reindex'])->name('images.reindex');

// Satu baris ini membuat 7 route CRUD sekaligus
Route::resource('images', ImageController::class);