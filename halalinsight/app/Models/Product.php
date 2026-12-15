<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class Product extends Model
{
    protected $primaryKey = 'product_id';

    protected $fillable = [
        'product_name',
        'category',
        'ingredient_image',
        'status',
        'note',
        'reviewer_id',
        'raw_ocr_text',
        'translated_text',
        'ingredient_text',
        'ingredient_results',
        'ai_status',
        'workflow_status',
        'market_analysis',
        'recommendation',
        'ai_error',
    ];

    protected function casts(): array
    {
        return [
            'ingredient_results' => 'array',
            'market_analysis' => 'array',
        ];
    }

    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
