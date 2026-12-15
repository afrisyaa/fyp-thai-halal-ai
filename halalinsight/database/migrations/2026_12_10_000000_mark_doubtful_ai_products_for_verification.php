<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\DB;

return new class extends Migration
{
    public function up(): void
    {
        DB::table('products')
            ->where('status', 'Pending')
            ->where('ai_status', 'Doubtful')
            ->where('workflow_status', 'Awaiting Verification')
            ->update(['status' => 'Doubtful']);
    }

    public function down(): void
    {
        DB::table('products')
            ->where('status', 'Doubtful')
            ->where('ai_status', 'Doubtful')
            ->where('workflow_status', 'Awaiting Verification')
            ->update(['status' => 'Pending']);
    }
};
