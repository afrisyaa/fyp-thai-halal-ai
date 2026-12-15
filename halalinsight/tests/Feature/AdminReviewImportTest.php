<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Schema;
use Tests\TestCase;

class AdminReviewImportTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();

        Schema::create('reviews', function (Blueprint $table): void {
            $table->string('id')->primary();
            $table->string('rating');
            $table->text('review_content');
            $table->string('like_count');
            $table->string('category');
        });
    }

    public function test_admin_can_import_reviews_with_the_displayed_csv_header(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $csv = UploadedFile::fake()->createWithContent(
            'reviews.csv',
            "ID,Rating,Review Content,Like Count,Category\n1,5,\"Tasty, creamy product\",0,Canned Food\n"
        );

        $this->actingAs($admin)
            ->post(route('admin.dataset-reviews.import'), ['dataset' => $csv])
            ->assertRedirect(route('admin.dataset-reviews'))
            ->assertSessionHas('status', 'Successfully replaced the reviews dataset with 1 entries.');

        $this->assertDatabaseHas('reviews', [
            'id' => '1',
            'rating' => '5',
            'review_content' => 'Tasty, creamy product',
            'like_count' => '0',
            'category' => 'Canned Food',
        ]);
    }

    public function test_admin_can_import_windows_1252_review_text(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $csv = UploadedFile::fake()->createWithContent(
            'reviews.csv',
            "ID,Rating,Review Content,Like Count,Category\n1,5,It\x92s tasty,0,Canned Food\n"
        );

        $this->actingAs($admin)
            ->post(route('admin.dataset-reviews.import'), ['dataset' => $csv])
            ->assertRedirect(route('admin.dataset-reviews'))
            ->assertSessionHas('status', 'Successfully replaced the reviews dataset with 1 entries.');

        $this->assertDatabaseHas('reviews', [
            'id' => '1',
            'review_content' => 'It’s tasty',
        ]);
    }
}
