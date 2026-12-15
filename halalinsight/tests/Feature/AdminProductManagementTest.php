<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Storage;
use Tests\TestCase;

class AdminProductManagementTest extends TestCase
{
    use RefreshDatabase;

    public function test_admin_can_save_a_verifying_product_status(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Rice Cracker',
            'category' => 'Snack',
            'ingredient_image' => 'ingredient-images/rice-cracker.png',
            'status' => 'Verifying',
        ]);

        $response = $this->actingAs($admin)
            ->patch(route('admin.database-product.edit.update', $product), [
                'product_name' => 'Rice Cracker',
                'category' => 'Snack',
                'status' => 'Verifying',
                'note' => null,
            ]);

        $response->assertRedirect(route('admin.database-product'));
        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'status' => 'Verifying',
        ]);
    }

    public function test_admin_can_edit_product_details(): void
    {
        Storage::fake('public');
        $admin = User::factory()->create(['status' => 'admin']);
        $distributor = User::factory()->create([
            'status' => 'distributor',
            'first_name' => 'Amina',
            'last_name' => 'Rahman',
        ]);
        $reviewer = User::factory()->create(['status' => 'staff']);
        $imagePath = 'ingredient-images/old.png';
        Storage::disk('public')->put($imagePath, 'old image contents');
        $imageContents = base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lS8AAAAASUVORK5CYII=');
        $product = $distributor->products()->create([
            'product_name' => 'Old Product',
            'category' => 'Bread',
            'ingredient_image' => $imagePath,
            'status' => 'Approved',
            'note' => 'Original note',
            'reviewer_id' => $reviewer->id,
        ]);

        $this->actingAs($admin)
            ->get(route('admin.database-product.edit', $product))
            ->assertOk()
            ->assertSee('Edit Product')
            ->assertSee('value="Old Product"', false)
            ->assertSee('Current ingredient image:')
            ->assertSee('Old Product ingredient image')
            ->assertSee(route('admin.database-product.image', [
                'product' => $product,
                'v' => sha1($imagePath),
            ]), false)
            ->assertSee('Approved');

        $this->actingAs($admin)
            ->patch(route('admin.database-product.edit.update', $product), [
                'product_name' => 'Updated Product',
                'category' => 'Snack',
                'status' => 'Rejected',
                'note' => 'Updated note',
                'ingredient_image' => UploadedFile::fake()->createWithContent('updated.png', $imageContents),
            ])
            ->assertRedirect(route('admin.database-product'))
            ->assertSessionHas('status', 'Product updated successfully.');

        $product->refresh();
        $this->assertSame('Updated Product', $product->product_name);
        $this->assertSame('Snack', $product->category);
        $this->assertSame('Rejected', $product->status);
        $this->assertSame('Updated note', $product->note);
        $this->assertNotSame($imagePath, $product->ingredient_image);
        Storage::disk('public')->assertMissing($imagePath);
        Storage::disk('public')->assertExists($product->ingredient_image);

        $imageUrl = route('admin.database-product.image', [
            'product' => $product,
            'v' => sha1($product->ingredient_image),
        ]);
        $this->assertNotSame(
            route('admin.database-product.image', ['product' => $product, 'v' => sha1($imagePath)]),
            $imageUrl
        );
        $imageResponse = $this->actingAs($admin)->get($imageUrl);
        $imageResponse->assertOk();
        $this->assertStringContainsString('no-store', $imageResponse->headers->get('Cache-Control'));
        $this->assertStringContainsString('private', $imageResponse->headers->get('Cache-Control'));
        $this->assertSame($imageContents, $imageResponse->streamedContent());

        $this->assertSame($distributor->id, $product->user_id);
        $this->assertSame($reviewer->id, $product->reviewer_id);
    }

    public function test_non_admin_cannot_edit_product(): void
    {
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Product',
            'ingredient_image' => 'ingredient-images/product.png',
        ]);

        $this->actingAs($distributor)
            ->get(route('admin.database-product.edit', $product))
            ->assertForbidden();

        $this->actingAs($distributor)
            ->get(route('admin.database-product.image', $product))
            ->assertForbidden();

        $this->actingAs($distributor)
            ->patch(route('admin.database-product.edit.update', $product), [
                'product_name' => 'Changed',
                'category' => 'Snack',
            ])
            ->assertForbidden();

        $this->actingAs($distributor)
            ->delete(route('admin.database-product.edit.delete', $product))
            ->assertForbidden();

        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'product_name' => 'Product',
        ]);
    }

    public function test_admin_can_delete_a_product_and_its_ingredient_image(): void
    {
        Storage::fake('public');
        $admin = User::factory()->create(['status' => 'admin']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $imagePath = 'ingredient-images/product.png';
        Storage::disk('public')->put($imagePath, 'image contents');
        $product = $distributor->products()->create([
            'product_name' => 'Product',
            'ingredient_image' => $imagePath,
        ]);

        $this->actingAs($admin)
            ->get(route('admin.database-product.edit', $product))
            ->assertOk()
            ->assertSee(route('admin.database-product.edit.delete', $product), false)
            ->assertSee('Delete Product');

        $this->delete(route('admin.database-product.edit.delete', $product))
            ->assertRedirect(route('admin.database-product'))
            ->assertSessionHas('status', 'Product deleted successfully.');

        $this->assertDatabaseMissing('products', ['product_id' => $product->product_id]);
        Storage::disk('public')->assertMissing($imagePath);
    }

    public function test_admin_can_view_a_products_ingredient_image_from_product_pages(): void
    {
        Storage::fake('public');
        $admin = User::factory()->create(['status' => 'admin']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $imagePath = 'ingredient-images/product.png';
        $imageContents = base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lS8AAAAASUVORK5CYII=');
        Storage::disk('public')->put($imagePath, $imageContents);
        $product = $distributor->products()->create([
            'product_name' => 'Product',
            'ingredient_image' => $imagePath,
        ]);
        $imageUrl = route('admin.database-product.image', [
            'product' => $product,
            'v' => sha1($imagePath),
        ]);

        $this->actingAs($admin)
            ->get(route('admin.database-product'))
            ->assertOk()
            ->assertSee('Product ingredient image')
            ->assertSee($imageUrl, false);

        $this->get(route('admin.database-product.edit', $product))
            ->assertOk()
            ->assertSee('Product ingredient image')
            ->assertSee($imageUrl, false);

        $imageResponse = $this->get($imageUrl);
        $imageResponse->assertOk();
        $imageResponse->assertHeader('content-type', 'image/png');
        $this->assertSame($imageContents, $imageResponse->streamedContent());
    }

    public function test_product_edit_rejects_an_invalid_category(): void
    {
        $admin = User::factory()->create(['status' => 'admin']);
        $distributor = User::factory()->create(['status' => 'distributor']);
        $product = $distributor->products()->create([
            'product_name' => 'Product',
            'ingredient_image' => 'ingredient-images/product.png',
        ]);

        $this->actingAs($admin)
            ->from(route('admin.database-product.edit', $product))
            ->patch(route('admin.database-product.edit.update', $product), [
                'product_name' => 'Changed',
                'category' => 'Not a category',
            ])
            ->assertRedirect(route('admin.database-product.edit', $product))
            ->assertSessionHasErrors('category');

        $this->assertDatabaseHas('products', [
            'product_id' => $product->product_id,
            'product_name' => 'Product',
        ]);
    }
}
