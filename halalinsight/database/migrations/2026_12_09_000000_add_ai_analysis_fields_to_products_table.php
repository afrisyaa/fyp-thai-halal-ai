<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('products', function (Blueprint $table) {
            $table->text('raw_ocr_text')->nullable();
            $table->text('translated_text')->nullable();
            $table->text('ingredient_text')->nullable();
            $table->json('ingredient_results')->nullable();
            $table->string('ai_status')->nullable();
            $table->string('workflow_status')->default('Submitted');
            $table->json('market_analysis')->nullable();
            $table->text('recommendation')->nullable();
            $table->text('ai_error')->nullable();
        });
    }

    public function down(): void
    {
        Schema::table('products', function (Blueprint $table) {
            $table->dropColumn([
                'raw_ocr_text',
                'translated_text',
                'ingredient_text',
                'ingredient_results',
                'ai_status',
                'workflow_status',
                'market_analysis',
                'recommendation',
                'ai_error',
            ]);
        });
    }
};
