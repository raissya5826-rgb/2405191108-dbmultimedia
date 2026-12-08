<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Image extends Model
{
    // Kolom yang boleh diisi melalui Image::create() atau $image->update()
    protected $fillable = [
        'name',
        'description',
        'image_path',
        'features',
    ];

    // Kolom "features" disimpan sebagai JSON di database,
    // tetapi otomatis dibaca sebagai array di PHP
    protected function casts(): array
    {
        return [
            'features' => 'array',
        ];
    }
}