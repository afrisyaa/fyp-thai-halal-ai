<?php

namespace Tests\Feature;

use App\Jobs\AnalyzeProductWithAi;
use App\Models\Product;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Storage;
use Tests\TestCase;

class ProductUploadTest extends TestCase
{
    use RefreshDatabase;

    public function test_distributor_can_upload_a_product_and_ingredient_image(): void
    {
        Storage::fake('public');
        $user = User::factory()->create(['status' => 'distributor']);

        $response = $this->actingAs($user)->post(route('distributor.products.store'), [
            'product_name' => 'Rice Cracker',
            'category' => 'Snack',
            'ingredient_image' => UploadedFile::fake()->createWithContent(
                'ingredients.png',
                base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lS8AAAAASUVORK5CYII=')
            ),
        ]);

        $product = Product::firstOrFail();

        $response->assertRedirect(route('distributor.upload-product'));
        $response->assertSessionHas('status');
        $this->assertSame('Rice Cracker', $product->product_name);
        $this->assertSame('Snack', $product->category);
        $this->assertSame($user->id, $product->user_id);
        $this->assertSame('Pending', $product->status);
        Storage::disk('public')->assertExists($product->ingredient_image);
    }

    public function test_product_upload_rejects_non_image_files(): void
    {
        $user = User::factory()->create(['status' => 'distributor']);

        $response = $this->actingAs($user)->from(route('distributor.upload-product'))
            ->post(route('distributor.products.store'), [
                'product_name' => 'Rice Cracker',
                'category' => 'Snack',
                'ingredient_image' => UploadedFile::fake()->create('ingredients.txt', 10, 'text/plain'),
            ]);

        $response->assertRedirect(route('distributor.upload-product'));
        $response->assertSessionHasErrors('ingredient_image');
        $this->assertDatabaseCount('products', 0);
    }

    public function test_product_upload_rejects_an_unlisted_category(): void
    {
        $user = User::factory()->create(['status' => 'distributor']);

        $response = $this->actingAs($user)->from(route('distributor.upload-product'))
            ->post(route('distributor.products.store'), [
                'product_name' => 'Rice Cracker',
                'category' => 'Other',
                'ingredient_image' => UploadedFile::fake()->createWithContent(
                    'ingredients.png',
                    base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lS8AAAAASUVORK5CYII=')
                ),
            ]);

        $response->assertRedirect(route('distributor.upload-product'));
        $response->assertSessionHasErrors('category');
        $this->assertDatabaseCount('products', 0);
    }

    public function test_ai_classification_marks_doubtful_products_as_doubtful_for_staff_review(): void
    {
        Storage::fake('public');
        Http::fake([
            '*' => Http::response([
                'ai_status' => 'Doubtful',
                'raw_ocr_text' => 'Ingredients',
                'translated_text' => 'Ingredients',
                'ingredient_text' => 'gelatin',
                'ingredient_results' => [['ingredient' => 'gelatin', 'status' => 'Doubtful']],
                'category' => 'Snack',
                'market_analysis' => null,
                'recommendation' => null,
            ]),
        ]);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
        ]);

        (new AnalyzeProductWithAi($product))->handle();

        $product->refresh();
        $this->assertSame('Doubtful', $product->status);
        $this->assertSame('Awaiting Verification', $product->workflow_status);
    }

    public function test_staff_approval_runs_market_analysis_using_the_saved_ai_ingredient_results(): void
    {
        Storage::fake('public');
        Http::fake([
            '*' => Http::response([
                'category' => 'Snack',
                'market_analysis' => [
                    'marketability_score' => 72.5,
                    'marketability_status' => 'Moderate potential',
                ],
                'recommendation' => ['text' => 'Consider a focused market launch.'],
            ]),
        ]);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
            'status' => 'Approved',
            'ai_status' => 'Doubtful',
            'workflow_status' => 'Awaiting Verification',
            'ingredient_text' => 'rice flour, gelatin',
            'ingredient_results' => [
                ['ingredient' => 'rice flour', 'status' => 'Halal'],
                ['ingredient' => 'gelatin', 'status' => 'Doubtful'],
            ],
            'note' => 'Gelatin source verified.',
        ]);

        (new AnalyzeProductWithAi($product, true))->handle();

        Http::assertSent(function ($request) {
            return str_ends_with($request->url(), '/market-analysis')
                && $request['ingredient_text'] === 'rice flour, gelatin'
                && $request['ai_status'] === 'Doubtful'
                && $request['staff_approved'] === true
                && $request['remarks'] === 'Gelatin source verified.'
                && ! array_key_exists('image_path', $request->data());
        });

        $product->refresh();
        $this->assertSame('Approved', $product->status);
        $this->assertSame('Completed', $product->workflow_status);
        $this->assertSame('Doubtful', $product->ai_status);
        $this->assertSame('Snack', $product->category);
        $this->assertSame(72.5, $product->market_analysis['marketability_score']);
        $this->assertSame('Consider a focused market launch.', $product->recommendation);
        $this->assertSame('rice flour, gelatin', $product->ingredient_text);
    }

    public function test_ai_job_marks_an_unsupported_classification_as_failed_instead_of_pending(): void
    {
        Storage::fake('public');
        Http::fake([
            '*' => Http::response(['ai_status' => 'Unknown']),
        ]);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
        ]);

        try {
            (new AnalyzeProductWithAi($product))->handle();
            $this->fail('An unsupported AI classification should fail the job.');
        } catch (\UnexpectedValueException $exception) {
            $this->assertStringContainsString('unsupported classification', $exception->getMessage());
        }

        $product->refresh();
        $this->assertSame('Pending', $product->status);
        $this->assertSame('Failed', $product->workflow_status);
        $this->assertNotEmpty($product->ai_error);
    }

    public function test_final_ai_failure_deletes_the_product_image_and_prompts_for_a_new_upload(): void
    {
        Storage::fake('public');
        $imagePath = 'ingredient-images/rice-cracker.png';
        Storage::disk('public')->put($imagePath, 'image contents');

        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => $imagePath,
        ]);

        (new AnalyzeProductWithAi($product))->failed(new \RuntimeException('AI service unavailable'));

        $this->assertDatabaseMissing('products', ['product_id' => $product->product_id]);
        Storage::disk('public')->assertMissing($imagePath);
        $this->assertDatabaseHas('product_analysis_failures', [
            'user_id' => $distributor->id,
            'product_name' => 'Rice Cracker',
        ]);

        $response = $this->actingAs($distributor)->get(route('distributor.upload-product'));

        $response->assertOk();
        $response->assertSee('AI analysis failed for Rice Cracker. Please upload the product again.');
        $this->assertDatabaseMissing('product_analysis_failures', [
            'user_id' => $distributor->id,
            'product_name' => 'Rice Cracker',
        ]);
    }

    public function test_distributor_dashboard_shows_only_the_current_users_submitted_products(): void
    {
        $user = User::factory()->create(['status' => 'distributor']);
        $otherUser = User::factory()->create(['status' => 'distributor']);

        $user->products()->createMany([
            ['product_name' => 'Product One', 'ingredient_image' => 'one.png', 'created_at' => now()->subMinutes(30)],
            ['product_name' => 'Product Two', 'ingredient_image' => 'two.png', 'created_at' => now()->subMinutes(20)],
            ['product_name' => 'Product Three', 'ingredient_image' => 'three.png', 'created_at' => now()->subMinutes(10)],
        ]);
        $otherUser->products()->create([
            'product_name' => 'Other Product',
            'ingredient_image' => 'other.png',
            'created_at' => now(),
        ]);

        $response = $this->actingAs($user)->get(route('distributor.dashboard'));

        $response->assertOk();
        $response->assertViewHas('totalSubmitted', 3);
        $response->assertViewHas('recentProducts', fn ($products) => $products->pluck('product_name')->all() === ['Product Three', 'Product Two', 'Product One']);
        $response->assertSee('>3</h2>', false);
    }

    public function test_distributor_review_action_opens_the_result_view_for_each_product_status(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor']);
        $products = [
            'pending' => $distributor->products()->create([
                'product_name' => 'Pending Product',
                'ingredient_image' => 'pending.png',
                'status' => 'pending',
            ]),
            'Approved' => $distributor->products()->create([
                'product_name' => 'Approved Product',
                'ingredient_image' => 'approved.png',
                'status' => 'Approved',
            ]),
            'Rejected' => $distributor->products()->create([
                'product_name' => 'Rejected Product',
                'ingredient_image' => 'rejected.png',
                'status' => 'Rejected',
            ]),
        ];
        $expectedViews = [
            'pending' => 'doubtful',
            'Approved' => 'approved',
            'Rejected' => 'rejected',
        ];

        foreach ($products as $status => $product) {
            $response = $this->actingAs($distributor)
                ->get(route('distributor.analysis-history.review', $product));

            $response->assertOk();
            $response->assertViewIs($expectedViews[$status]);
            $response->assertViewHas('product', $product);
        }
    }

    public function test_distributor_can_request_verification_for_a_doubtful_product(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'rice-cracker.png',
            'status' => 'Doubtful',
        ]);

        $response = $this->actingAs($distributor)
            ->post(route('distributor.analysis-history.verify', $product));

        $response->assertRedirect(route('distributor.analysis-history.review', $product));
        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'status' => 'Verifying',
        ]);

        $reviewResponse = $this->get(route('distributor.analysis-history.review', $product));
        $reviewResponse->assertOk();
        $reviewResponse->assertSee('Verification is in progress.');
        $reviewResponse->assertDontSee('Get Verified');
    }

    public function test_distributor_cannot_request_verification_for_a_pending_product(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'rice-cracker.png',
            'status' => 'Pending',
        ]);

        $response = $this->actingAs($distributor)
            ->post(route('distributor.analysis-history.verify', $product));

        $response->assertForbidden();
        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'status' => 'Pending',
        ]);
    }

    public function test_doubtful_product_view_counts_ingredients_by_ai_status(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'rice-cracker.png',
            'status' => 'Doubtful',
            'ingredient_results' => [
                ['ingredient' => 'rice flour', 'status' => 'Halal'],
                ['ingredient' => 'sugar', 'status' => 'Halal'],
                ['ingredient' => 'gelatin', 'status' => 'Doubtful'],
                ['ingredient' => 'pork extract', 'status' => 'Non-Halal'],
            ],
        ]);

        $response = $this->actingAs($distributor)
            ->get(route('distributor.analysis-history.review', $product));

        $response->assertOk();
        $response->assertSeeTextInOrder(['2', 'Halal', '1', 'Doubtful', '1', 'Non-Halal']);
    }

    public function test_approved_product_recommendation_preserves_ai_line_breaks(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'rice-cracker.png',
            'status' => 'Approved',
            'recommendation' => "1. First point.\n2. Second point.",
        ]);

        $response = $this->actingAs($distributor)
            ->get(route('distributor.analysis-history.review', $product));

        $response->assertOk();
        $response->assertSee('white-space: pre-line', false);
        $response->assertSee('1. First point.', false);
        $response->assertSee('2. Second point.', false);
    }

    public function test_staff_verification_queue_shows_only_doubtful_products_from_all_distributors(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create([
            'status' => 'distributor',
            'first_name' => 'Distributor',
            'last_name' => 'Example',
            'company_name' => 'Example Foods',
        ]);
        $distributor->products()->create([
            'product_name' => 'Doubtful Product',
            'ingredient_image' => 'doubtful.png',
            'status' => 'Doubtful',
        ]);
        $distributor->products()->create([
            'product_name' => 'Pending Product',
            'ingredient_image' => 'pending.png',
            'status' => 'Pending',
        ]);
        $distributor->products()->create([
            'product_name' => 'Approved Product',
            'ingredient_image' => 'approved.png',
            'status' => 'Approved',
        ]);

        $response = $this->actingAs($staff)->get(route('staff.verification-queue'));

        $response->assertOk();
        $response->assertSee('Doubtful Product');
        $response->assertDontSee('Pending Product');
        $response->assertSee('Distributor Example');
        $response->assertSee('Example Foods');
        $response->assertDontSee('Approved Product');
    }

    public function test_staff_dashboard_shows_only_products_the_current_user_updated_in_the_last_24_hours(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $otherStaff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create(['status' => 'distributor']);

        $recentProduct = $distributor->products()->create([
            'product_name' => 'Recently Reviewed Product',
            'ingredient_image' => 'recent.png',
            'status' => 'Approved',
            'reviewer_id' => $staff->id,
        ]);
        $recentProduct->timestamps = false;
        $recentProduct->forceFill(['updated_at' => now()->subHours(23)])->save();

        $olderProduct = $distributor->products()->create([
            'product_name' => 'Older Reviewed Product',
            'ingredient_image' => 'older.png',
            'status' => 'Rejected',
            'reviewer_id' => $staff->id,
        ]);
        $olderProduct->timestamps = false;
        $olderProduct->forceFill(['updated_at' => now()->subHours(25)])->save();

        $otherStaffProduct = $distributor->products()->create([
            'product_name' => 'Other Staff Product',
            'ingredient_image' => 'other.png',
            'status' => 'Approved',
            'reviewer_id' => $otherStaff->id,
        ]);

        $response = $this->actingAs($staff)->get(route('staff.dashboard'));

        $response->assertOk();
        $response->assertSee('Recently Reviewed Product');
        $response->assertDontSee('Older Reviewed Product');
        $response->assertDontSee('Other Staff Product');
    }

    public function test_staff_dashboard_caps_weekly_progress_at_50_current_user_updates(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $otherStaff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create(['status' => 'distributor']);

        $distributor->products()->createMany(array_fill(0, 51, [
            'product_name' => 'Weekly Product',
            'ingredient_image' => 'weekly.png',
            'status' => 'Approved',
            'reviewer_id' => $staff->id,
        ]));

        $olderProduct = $distributor->products()->create([
            'product_name' => 'Outside Week Product',
            'ingredient_image' => 'older.png',
            'status' => 'Approved',
            'reviewer_id' => $staff->id,
        ]);
        $olderProduct->timestamps = false;
        $olderProduct->forceFill(['updated_at' => now()->subDays(8)])->save();

        $distributor->products()->create([
            'product_name' => 'Other Staff Weekly Product',
            'ingredient_image' => 'other.png',
            'status' => 'Approved',
            'reviewer_id' => $otherStaff->id,
        ]);

        $response = $this->actingAs($staff)->get(route('staff.dashboard'));

        $response->assertOk();
        $response->assertViewHas('weeklyUpdatedCount', 51);
        $response->assertSee('51 / 50 products updated');
        $response->assertSee('value="50" max="50"', false);
    }

    public function test_staff_can_open_a_doubtful_product_verification_page(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create([
            'status' => 'distributor',
            'first_name' => 'Taylor',
            'last_name' => 'Sender',
            'company_name' => 'Example Foods',
        ]);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
            'status' => 'Doubtful',
        ]);
        $product->forceFill(['created_at' => now()->setDate(2026, 11, 20)])->save();

        $queueResponse = $this->actingAs($staff)->get(route('staff.verification-queue'));
        $queueResponse->assertSee(route('staff.verification-queue.review', $product));

        $response = $this->get(route('staff.verification-queue.review', $product));

        $response->assertOk();
        $response->assertSee('Rice Cracker');
        $response->assertSee('Example Foods');
        $response->assertSee('Taylor Sender');
        $response->assertSee('20/11/2026');
        $response->assertSee('href="' . route('staff.verification-queue') . '"', false);
        $response->assertSee('href="' . route('staff.dashboard') . '"', false);
        $response->assertSee(route('staff.verification-queue.image', $product), false);
        $response->assertSee(route('staff.verification-queue.image.download', $product), false);
        $response->assertSee('action="' . route('staff.verification-queue.review.update', $product) . '"', false);
        $response->assertSee('name="status" value="Approved"', false);
        $response->assertSee('name="status" value="Rejected"', false);
    }

    public function test_staff_cannot_verify_a_pending_product(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Still Processing',
            'ingredient_image' => 'processing.png',
            'status' => 'Pending',
        ]);

        $page = $this->actingAs($staff)
            ->get(route('staff.verification-queue.review', $product));
        $page->assertOk();
        $page->assertDontSee('action="' . route('staff.verification-queue.review.update', $product) . '"', false);

        $response = $this->post(route('staff.verification-queue.review.update', $product), [
            'status' => 'Approved',
        ]);

        $response->assertForbidden();
        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'status' => 'Pending',
            'reviewer_id' => null,
        ]);
    }

    public function test_staff_can_approve_a_product(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
            'status' => 'Doubtful',
        ]);

        $response = $this->actingAs($staff)->post(route('staff.verification-queue.review.update', $product), [
            'status' => 'Approved',
            'comment' => 'Ingredients verified.',
        ]);

        $response->assertRedirect(route('staff.verification-queue'));
        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'status' => 'Approved',
            'note' => 'Ingredients verified.',
            'reviewer_id' => $staff->id,
        ]);
        $this->assertDatabaseHas('users', [
            'id' => $staff->id,
            'approved_products' => 1,
            'rejected_products' => 0,
        ]);
        $this->assertDatabaseHas('users', [
            'id' => $distributor->id,
            'approved_products' => 0,
            'rejected_products' => 0,
        ]);
    }

    public function test_staff_can_reject_a_product(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
            'status' => 'Doubtful',
        ]);

        $response = $this->actingAs($staff)->post(route('staff.verification-queue.review.update', $product), [
            'status' => 'Rejected',
            'comment' => 'Ingredient details are unclear.',
        ]);

        $response->assertRedirect(route('staff.verification-queue'));
        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'status' => 'Rejected',
            'note' => 'Ingredient details are unclear.',
            'reviewer_id' => $staff->id,
        ]);
        $this->assertDatabaseHas('users', [
            'id' => $staff->id,
            'approved_products' => 0,
            'rejected_products' => 1,
        ]);
        $this->assertDatabaseHas('users', [
            'id' => $distributor->id,
            'approved_products' => 0,
            'rejected_products' => 0,
        ]);
    }

    public function test_staff_review_history_shows_products_reviewed_by_the_current_user(): void
    {
        $staff = User::factory()->create(['status' => 'staff']);
        $otherStaff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create(['status' => 'distributor']);

        $reviewedProduct = $distributor->products()->create([
            'product_name' => 'Reviewed Product',
            'ingredient_image' => 'reviewed.png',
            'reviewer_id' => $staff->id,
        ]);
        $otherReviewedProduct = $distributor->products()->create([
            'product_name' => 'Other Reviewed Product',
            'ingredient_image' => 'other-reviewed.png',
            'reviewer_id' => $otherStaff->id,
        ]);

        $response = $this->actingAs($staff)->get(route('staff.reviewed-products'));

        $response->assertOk();
        $response->assertViewHas('reviewed', function ($products) use ($reviewedProduct) {
            return $products->modelKeys() === [$reviewedProduct->getKey()]
                && $products->first()->relationLoaded('user');
        });
        $response->assertSee('Reviewed Product');
        $response->assertDontSee('Other Reviewed Product');
    }

    public function test_staff_can_view_and_download_a_products_ingredient_image(): void
    {
        Storage::fake('public');
        $staff = User::factory()->create(['status' => 'staff']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $imagePath = 'ingredient-images/ingredients.png';
        $imageContents = base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lS8AAAAASUVORK5CYII=');
        Storage::disk('public')->put($imagePath, $imageContents);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => $imagePath,
        ]);

        $imageResponse = $this->actingAs($staff)
            ->get(route('staff.verification-queue.image', $product));

        $imageResponse->assertOk();
        $imageResponse->assertHeader('content-type', 'image/png');
        $this->assertSame($imageContents, $imageResponse->streamedContent());

        $downloadResponse = $this->get(route('staff.verification-queue.image.download', $product));

        $downloadResponse->assertOk();
        $downloadResponse->assertHeader('content-disposition', 'attachment; filename=ingredients.png');
        $this->assertSame($imageContents, $downloadResponse->streamedContent());
    }

    public function test_distributors_cannot_open_a_product_verification_page(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
        ]);

        $response = $this->actingAs($distributor)
            ->get(route('staff.verification-queue.review', $product));

        $response->assertForbidden();
    }
}
